"""Run the real Wagtail preview from a sanitized local fixture on loopback."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import secrets
import shutil
import sys
from tempfile import TemporaryDirectory


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--accepted", required=True, type=Path, help="Accepted V4 worktree and review evidence")
    parser.add_argument("--port", type=int, default=9041)
    parser.add_argument("--baseline", action="store_true", help="Run from the accepted checkout")
    parser.add_argument("--legacy", action="store_true", help="Verify rollback with the legacy renderer")
    parser.add_argument("--artwork", action="store_true", help="Enable current private editorial placements")
    parser.add_argument("--derma-dew", action="store_true", help="Use Derma Dew in this local review only")
    parser.add_argument("--staff-review", action="store_true", help="Enable private staff review bar, feedback drawer, admin lock, and comms interception")
    parser.add_argument("--basic-auth-user", default="", help="Optional HTTP Basic Auth username for private review")
    parser.add_argument("--basic-auth-password", default="", help="Optional HTTP Basic Auth password for private review")
    parser.add_argument("--allowed-host", action="append", default=[], help="Additional allowed hostname (e.g. Tailscale MagicDNS host)")
    parser.add_argument("--manifest-evidence", type=Path, help="Record this preview's static manifest and flags")
    args = parser.parse_args()
    checkout = Path.cwd()
    sys.path.insert(0, str(checkout))
    accepted = args.accepted.resolve()
    initial = accepted / "audit-artifacts/release-consolidation-2026-11-18"
    artifact = accepted / "audit-artifacts/release-path-2026-11-19/final"
    os.environ.update(
        DJANGO_SETTINGS_MODULE="tools.studio_v4_consolidated_review_settings",
        DATABASE_URL="sqlite:///:memory:",
        SECRET_KEY=secrets.token_hex(32),
        PUBLIC_SITE_URL="",
    )
    from django.conf import settings
    from django.core.files.storage import storages
    from django.core.management import execute_from_command_line

    with TemporaryDirectory(prefix="aastha-v4-premium-") as directory:
        scratch = Path(directory)
        shutil.copyfile(initial / "private-preview.sqlite3", scratch / "review.sqlite3")
        shutil.copytree(artifact / "media", scratch / "media")
        shutil.copytree(artifact / "staticfiles", scratch / "staticfiles")
        settings.DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": scratch / "review.sqlite3"}}
        settings.MEDIA_ROOT = scratch / "media"
        settings.STATIC_ROOT = scratch / "staticfiles"
        settings.ALLOWED_HOSTS = ["127.0.0.1", "localhost", *args.allowed_host]
        settings.PUBLIC_SITE_URL = settings.PUBLIC_SITE_HOST = ""
        settings.CANONICAL_REDIRECT_HOSTS = []
        settings.STUDIO_V4_PREMIUM_REVIEW = not args.baseline and not args.legacy
        settings.STUDIO_V4_RELEASE = not args.legacy
        settings.STUDIO_V4_CINEMATIC_REVIEW = args.artwork and not args.legacy
        settings.STUDIO_V4_HOLD_CLINICAL_RESULTS = True
        settings.STUDIO_V4_MEDICAL_ART_REVIEW = False
        settings.STUDIO_V4_DERMA_DEW = args.derma_dew
        settings.AASTHA_ALLOW_UNREVIEWED_EDUCATION = bool(args.derma_dew) and not args.staff_review
        settings.AASTHA_ENABLE_RECEPTION_CAPTURE = False
        settings.AASTHA_STAFF_REVIEW_MODE = bool(args.staff_review)
        settings.AASTHA_STAFF_REVIEW_FEEDBACK = bool(args.staff_review)
        settings.AASTHA_STAFF_REVIEW_LOCK_ADMIN = bool(args.staff_review)
        settings.AASTHA_STAFF_REVIEW_INTERCEPT_COMMS = bool(args.staff_review)
        if args.basic_auth_user and args.basic_auth_password:
            settings.STAGING_BASIC_AUTH_USER = args.basic_auth_user
            settings.STAGING_BASIC_AUTH_PASSWORD = args.basic_auth_password
            if "home.middleware.StagingAccessRestrictionMiddleware" not in settings.MIDDLEWARE:
                settings.MIDDLEWARE.insert(1, "home.middleware.StagingAccessRestrictionMiddleware")
        elif args.staff_review:
            if "home.middleware.StagingAccessRestrictionMiddleware" not in settings.MIDDLEWARE:
                settings.MIDDLEWARE.insert(1, "home.middleware.StagingAccessRestrictionMiddleware")
        settings.EMAIL_BACKEND = "django.core.mail.backends.dummy.EmailBackend"
        import django
        from django.core.management import call_command
        django.setup()
        call_command("migrate", "--noinput", verbosity=0)
        for key in ("CINEMATIC_ASSET", "VISUAL_PILOT", "PAGE_ARTWORK", "CYSTIC_ARTWORK", "ERUPTIONS_ARTWORK"):
            name = f"STUDIO_V4_{key}_ROOT"
            current = getattr(settings, name)
            setattr(settings, name, accepted / current.relative_to(checkout))

        storage = storages["staticfiles"]

        def install(source, name):
            target = settings.STATIC_ROOT / name
            target.parent.mkdir(parents=True, exist_ok=True)
            content = source.read_bytes()
            if not content:
                parser.error(f"Refusing to serve an empty preview asset: {name}")
            target.write_bytes(content)
            hashed = storage.hashed_name(name)
            hashed_target = settings.STATIC_ROOT / hashed
            hashed_target.write_bytes(content)
            if source.suffix in {".css", ".js"}:
                compressed = gzip.compress(content, mtime=0)
                for file in (target, hashed_target):
                    file.with_name(file.name + ".gz").write_bytes(compressed)
            storage.hashed_files[storage.hash_key(name)] = hashed

        if not args.baseline:
            static = checkout / "home/static"
            if not (static / "ui/studio-v4-premium.js").is_file():
                parser.error("Build frontend assets with npm --prefix frontend run build first.")
            for item in sorted((static / "ui").rglob("*")):
                if item.is_file():
                    install(item, item.relative_to(static).as_posix())
            for name in ("css/studio-v4-premium.css", "css/studio-v4-design.css", "css/studio-v4-reading-room.css", "css/studio-v4-experience.css", "css/studio-v4-editorial.css", "css/studio-v4-finish.css", "css/staff-review-tools.css", "js/appointment-form-controller.js", "js/staff-review-tools.js", "js/analytics-events.js", "images/aastha-brand/clinic-logo-54.webp", "images/aastha-brand/clinic-logo-108.webp"):
                install(static / name, name)
            # The copied release artifact has older CSS. Each preview builds
            # into its own scratch space so concurrent starts cannot observe
            # a partially rewritten bundle in the worktree.
            from tools.build_studio_v4_renditions import build_release_styles
            preview_css = scratch / "generated-css"
            build_release_styles(preview_css)
            for item in sorted(preview_css.glob("studio-v4-*-bundle.css")):
                install(item, f"css/{item.name}")
        if args.derma_dew:
            for image in ("dew.webp", "guide.webp"):
                name = f"images/studio-v4-avatar/{image}"
                install(checkout / "tools/studio_v4_character_static" / name, name)
        storage.save_manifest()
        if args.manifest_evidence:
            manifest = settings.STATIC_ROOT / storage.manifest_name
            args.manifest_evidence.write_text(json.dumps({
                "port": args.port,
                "release": settings.STUDIO_V4_RELEASE,
                "premium": settings.STUDIO_V4_PREMIUM_REVIEW,
                "artwork": settings.STUDIO_V4_CINEMATIC_REVIEW,
                "dermaDew": settings.STUDIO_V4_DERMA_DEW,
                "manifestSha256": hashlib.sha256(manifest.read_bytes()).hexdigest(),
                "assets": storage.hashed_files,
            }, indent=2), encoding="utf-8")
        execute_from_command_line([
            "manage.py", "runserver", f"127.0.0.1:{args.port}", "--noreload", "--nostatic",
        ])


if __name__ == "__main__":
    run()
