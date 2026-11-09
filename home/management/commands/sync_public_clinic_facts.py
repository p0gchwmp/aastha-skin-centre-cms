from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from wagtail.models import Site

from home.models import ClinicLocation, SiteSettings


# Update only exact, known legacy values. This intentionally does not overwrite
# values that an editor has changed in Wagtail. Both newline and inline-dot
# variants are included because the historic importer and static config used
# different formatting for the same public facts.
LEGACY_HOUR_REPLACEMENTS = {
    "karan-nagar": {
        "reception_hours": {
            "Mon–Sat 10:00 AM–8:00 PM\nSun 10:00 AM–3:00 PM": "10:00 AM–8:00 PM",
            "Mon–Sat 10:00 AM–8:00 PM · Sun 10:00 AM–3:00 PM": "10:00 AM–8:00 PM",
            "Daily 10:00 AM–8:00 PM": "10:00 AM–8:00 PM",
        },
        "doctor_hours": {
            value: "Monday–Saturday: 11:00 AM–4:00 PM\nSunday: 11:00 AM–3:00 PM"
            for value in (
                "11:00 AM–3:00 PM", "Daily 11:00 AM–3:00 PM",
                "Mon–Sat 11:00 AM–4:00 PM\nSun 11:00 AM–3:00 PM",
                "Mon–Sat 11:00 AM–4:00 PM · Sun 11:00 AM–3:00 PM",
            )
        },
        "procedure_hours": {
            "Mon–Sat 11:00 AM–8:00 PM\nSun 11:00 AM–3:00 PM": "Mon–Sat 11:00 AM–8:00 PM",
            "Mon–Sat 11:00 AM–8:00 PM · Sun 11:00 AM–3:00 PM": "Mon–Sat 11:00 AM–8:00 PM",
        },
    },
    "paloura": {
        "reception_hours": {
            "Mon–Sat 10:00 AM–8:00 PM\nSun 10:00 AM–2:00 PM": "10:00 AM–8:00 PM",
            "Mon–Sat 10:00 AM–8:00 PM · Sun 10:00 AM–2:00 PM": "10:00 AM–8:00 PM",
            "Daily 10:00 AM–8:00 PM": "10:00 AM–8:00 PM",
        },
        "doctor_hours": {
            value: "Monday–Saturday: 6:00 PM–8:00 PM\nSunday: 10:30 AM–12:00 PM"
            for value in (
                "6:00 PM–8:00 PM", "Daily 6:00 PM–8:00 PM",
                "Mon–Sat 6:00 PM–8:00 PM\nSun 10:30 AM–12:00 PM",
                "Mon–Sat 6:00 PM–8:00 PM · Sun 10:30 AM–12:00 PM",
            )
        },
        "procedure_hours": {
            "Mon–Sat 10:00 AM–8:00 PM\nSun 10:30 AM–12:00 PM": "Mon–Sat 10:00 AM–8:00 PM",
            "Mon–Sat 10:00 AM–8:00 PM · Sun 10:30 AM–12:00 PM": "Mon–Sat 10:00 AM–8:00 PM",
        },
    },
}


class Command(BaseCommand):
    help = (
        "Replace only known stale public clinic-hour values while preserving "
        "any values that editors have changed."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--publish-studio-v4-policy",
            action="store_true",
            help="Apply the owner-approved fee and follow-up to the default site's Studio V4 settings.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        updated = 0

        for slug, fields in LEGACY_HOUR_REPLACEMENTS.items():
            for field_name, replacements in fields.items():
                for old_value, new_value in replacements.items():
                    count = ClinicLocation.objects.filter(
                        slug=slug,
                        **{field_name: old_value},
                    ).update(**{field_name: new_value})
                    if count:
                        updated += count
                        self.stdout.write(
                            f"Updated {slug}.{field_name}: {old_value!r} -> {new_value!r}"
                        )

        if updated:
            self.stdout.write(
                self.style.SUCCESS(f"Updated {updated} known stale clinic-hour value(s).")
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    "No known stale clinic-hour values found; editor-managed values were left unchanged."
                )
            )

        if options["publish_studio_v4_policy"]:
            site = Site.objects.filter(is_default_site=True).first()
            if site is None:
                raise CommandError("No default Wagtail site exists.")
            policy = SiteSettings.for_site(site)
            policy.consultation_fee = Decimal("500.00")
            policy.currency_symbol = "₹"
            policy.follow_up_days = 10
            policy.follow_up_included = True
            policy.studio_publish_consultation_policy = True
            policy.save(update_fields=[
                "consultation_fee", "currency_symbol", "follow_up_days",
                "follow_up_included", "studio_publish_consultation_policy",
            ])
            self.stdout.write(self.style.SUCCESS("Published the approved Studio V4 consultation policy in Site Settings."))
