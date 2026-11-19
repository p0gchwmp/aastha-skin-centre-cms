"""Explicit PostgreSQL release operations. Never called by the artifact build."""

import base64
import gzip
from hashlib import sha256
import json
import os
from pathlib import Path

from django.apps import apps
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management import BaseCommand, CommandError, call_command
from django.db import connection, transaction
from django.db.migrations.executor import MigrationExecutor
from wagtail.models import Page, Revision, Site

from home.models import ExactPageLayout, HomePage


class Command(BaseCommand):
    help = "Inspect, migrate, verify or initialize an explicitly identified PostgreSQL target."

    def add_arguments(self, parser):
        parser.add_argument("action", choices=["plan", "apply", "verify", "initialize"])
        parser.add_argument("--environment", required=True)
        parser.add_argument("--target", required=True, help="Configured host:port/database.")
        parser.add_argument("--confirm")
        parser.add_argument("--plan-sha")
        parser.add_argument("--backup-record", type=Path)
        parser.add_argument("--fresh-database", action="store_true")

    def identify(self, options):
        db = connection.settings_dict
        if connection.vendor != "postgresql" or not db["HOST"] or not db["NAME"]:
            raise CommandError("An explicitly configured PostgreSQL target is required.")
        target = f'{db["HOST"]}:{db["PORT"] or 5432}/{db["NAME"]}'
        environment = options["environment"]
        if environment != os.environ.get("AASTHA_RELEASE_ENVIRONMENT") or options["target"] != target:
            raise CommandError("Environment and configured database identity must match the operator inputs.")
        if environment == "local" and db["HOST"] not in {"127.0.0.1", "::1"}:
            raise CommandError("Local operations require a literal loopback PostgreSQL address.")
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_database(), current_schema(), inet_server_port()")
            name, schema, port = cursor.fetchone()
        if name != db["NAME"] or schema != "public" or not port:
            raise CommandError("Connected database or schema does not match the supported target.")
        return target

    def migration_plan(self, target, environment):
        executor = MigrationExecutor(connection)
        executor.loader.check_consistent_history(connection)
        plan = executor.migration_plan(executor.loader.graph.leaf_nodes())
        entries = [
            [migration.app_label, migration.name, "backward" if backward else "forward"]
            for migration, backward in plan
        ]
        summary = {"environment": environment, "target": target, "plan": entries}
        summary["planSha256"] = sha256(json.dumps(summary, sort_keys=True).encode()).hexdigest()
        self.stdout.write(json.dumps(summary, indent=2))
        return summary

    def require_backup(self, options, target):
        if options["fresh_database"]:
            if options["backup_record"] or connection.introspection.table_names():
                raise CommandError("Fresh-database mode is limited to a schema with zero tables.")
            return
        try:
            record = json.loads(options["backup_record"].read_text(encoding="utf-8"))
        except (AttributeError, OSError, ValueError) as error:
            raise CommandError("A readable paired-backup and restore-evidence record is required.") from error
        if (
            not isinstance(record, dict)
            or record.get("target") != target
            or record.get("environment") != options["environment"]
            or record.get("writesQuiesced") is not True
            or not all(isinstance(record.get(key), str) and record[key].strip()
                       for key in ("databaseBackup", "mediaBackup", "restoreEvidence", "capturedAt"))
        ):
            raise CommandError("Backup evidence must identify this target, a quiesced capture and a paired restore.")

    def initialize_fresh(self):
        pages = list(Page.objects.order_by("depth").values_list("title", "slug", "depth"))
        user_content = [
            model for model in apps.get_app_config("home").get_models()
            if not issubclass(model, Page) and model is not ExactPageLayout
        ]
        if (
            pages != [("Root", "root", 1), ("Home", "home", 2)] or Site.objects.count() != 1
            or Revision.objects.exists()
            or get_user_model().objects.exists()
            or apps.get_model("wagtailimages.Image").objects.exists()
            or apps.get_model("wagtaildocs.Document").objects.exists()
            or any(model.objects.exists() for model in user_content)
            or (Path(settings.MEDIA_ROOT).exists() and any(Path(settings.MEDIA_ROOT).iterdir()))
        ):
            raise CommandError("CMS initialization requires the untouched Wagtail seed and empty media.")
        home = HomePage.objects.first()
        if (
            home is None or home.seo_title or home.search_description
            or not Site.objects.filter(hostname="localhost", port=80, root_page=home, is_default_site=True).exists()
            or any(
                field.get_prep_value(field.value_from_object(home)) != field.get_prep_value(field.get_default())
                for field in HomePage._meta.local_fields if not field.primary_key
            )
        ):
            raise CommandError("Editorial changes to the seed homepage or site prevent initialization.")
        # Migration 0005 seeds the source snapshots before a clinic has any pages.
        bundle = Path(settings.BASE_DIR) / "seed_data/exact-pages.json.gz.b64"
        seed = json.loads(gzip.decompress(base64.b64decode(bundle.read_bytes())))["pages"]
        actual = {
            entry.path: entry.source_hash for entry in ExactPageLayout.objects.all()
            if entry.enabled and sha256(entry.html.encode("utf-8")).hexdigest() == entry.source_hash
            and not (entry.editable_text or entry.editable_images or entry.editable_links)
        }
        if actual != {path: entry["sha256"] for path, entry in seed.items()} or len(actual) != ExactPageLayout.objects.count():
            raise CommandError("Editorial changes to the seed snapshots prevent initialization.")
        call_command("initialize_cms", guarded_release=True, stdout=self.stdout)

    def handle(self, *args, **options):
        target = self.identify(options)
        action = options["action"]
        environment = options["environment"]
        if action in {"plan", "verify"}:
            plan = self.migration_plan(target, environment)
            if action == "verify" and plan["plan"]:
                raise CommandError("Database has pending migrations.")
            return
        if options["confirm"] != f"{action}:{environment}:{target}":
            raise CommandError("Explicit action, environment and target confirmation is required.")
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_try_advisory_lock(248560401)")
            locked = cursor.fetchone()[0]
        if not locked:
            raise CommandError("Another guarded release operation is using this database.")
        try:
            plan = self.migration_plan(target, environment)
            if action == "initialize":
                if plan["plan"]:
                    raise CommandError("Verify database migrations before initialization.")
                with transaction.atomic():
                    self.initialize_fresh()
            else:
                if options["plan_sha"] != plan["planSha256"]:
                    raise CommandError("Apply requires the SHA from the current reviewed migration plan.")
                if any(entry[2] == "backward" for entry in plan["plan"]):
                    raise CommandError("This workflow does not execute backward migrations.")
                if plan["plan"]:
                    self.require_backup(options, target)
                    call_command("migrate", interactive=False, stdout=self.stdout)
                if self.migration_plan(target, environment)["plan"]:
                    raise CommandError("Migrations remain pending after apply.")
        finally:
            with connection.cursor() as cursor:
                cursor.execute("SELECT pg_advisory_unlock(248560401)")
