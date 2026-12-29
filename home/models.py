"""Content models for the Aastha no-code website editor."""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
import hashlib
import secrets

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import models
from django.utils import timezone
from modelcluster.fields import ParentalManyToManyField
from wagtail.admin.panels import (
    FieldPanel,
    FieldRowPanel,
    HelpPanel,
    MultiFieldPanel,
    PublishingPanel,
)
from wagtail.contrib.settings.models import BaseSiteSetting, register_setting
from wagtail.fields import RichTextField, StreamField
from wagtail.images import get_image_model_string
from wagtail.models import DraftStateMixin, LockableMixin, Page, RevisionMixin
from wagtail.search import index
from wagtail.snippets.models import register_snippet

from .blocks import LinkBlock, PageAdditionStreamBlock, PageBodyStreamBlock
from .local_search import is_held_public_area_page


REVIEW_CHOICES = [
    ("draft", "Draft"),
    ("editorial", "Editorial review"),
    ("medical", "Medical review required"),
    ("approved", "Medically approved"),
    ("update_due", "Review update due"),
]

LAYOUT_MODE_CHOICES = [
    (
        "hybrid",
        "Exact design + editor additions (recommended)",
    ),
    (
        "builder",
        "Full visual page builder",
    ),
    (
        "exact",
        "Exact design only — hide editor additions",
    ),
]


@register_snippet
class ContentCategory(index.Indexed, models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    colour = models.CharField(
        max_length=7,
        default="#7b1e3a",
        help_text="Hex colour used for labels, for example #7b1e3a.",
    )

    panels = [
        FieldPanel("name"),
        FieldPanel("slug"),
        FieldPanel("description"),
        FieldPanel("colour"),
    ]

    search_fields = [
        index.SearchField("name"),
        index.SearchField("description"),
    ]

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Content categories"

    def __str__(self):
        return self.name


@register_snippet
class Doctor(
    DraftStateMixin,
    LockableMixin,
    RevisionMixin,
    index.Indexed,
    models.Model,
):
    name = models.CharField(max_length=160)
    slug = models.SlugField(max_length=160, unique=True)
    qualifications = models.CharField(max_length=240, blank=True)
    role = models.CharField(max_length=180, blank=True)
    registration_details = models.CharField(max_length=240, blank=True)
    photo = models.ForeignKey(
        get_image_model_string(),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    short_bio = models.TextField(blank=True)
    biography = RichTextField(blank=True)
    areas_of_interest = RichTextField(blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    booking_label = models.CharField(
        max_length=100,
        default="Book a consultation",
    )
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)
    create_public_page = models.BooleanField(
        default=True,
        help_text=(
            "When this published record has no linked Doctor page, create one "
            "automatically as a draft."
        ),
    )
    publish_public_page_automatically = models.BooleanField(
        default=False,
        help_text=(
            "Publish the generated Doctor page immediately. Leave disabled to "
            "review and publish the page manually."
        ),
    )

    panels = [
        MultiFieldPanel(
            [
                FieldPanel("name"),
                FieldPanel("slug"),
                FieldPanel("qualifications"),
                FieldPanel("role"),
                FieldPanel("registration_details"),
            ],
            heading="Identity and credentials",
        ),
        FieldPanel("photo"),
        FieldPanel("short_bio"),
        FieldPanel("biography"),
        FieldPanel("areas_of_interest"),
        MultiFieldPanel(
            [
                FieldPanel("email"),
                FieldPanel("phone"),
                FieldPanel("booking_label"),
            ],
            heading="Contact and booking",
        ),
        MultiFieldPanel(
            [
                FieldPanel("create_public_page"),
                FieldPanel("publish_public_page_automatically"),
            ],
            heading="Website page automation",
            help_text=(
                "Automatic doctor lists update from active published records. "
                "These options additionally create and maintain a dedicated page."
            ),
        ),
        FieldRowPanel([FieldPanel("is_active"), FieldPanel("sort_order")]),
        PublishingPanel(),
    ]

    search_fields = [
        index.SearchField("name"),
        index.SearchField("qualifications"),
        index.SearchField("role"),
        index.SearchField("short_bio"),
    ]

    class Meta:
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name


@register_snippet
class ClinicLocation(
    DraftStateMixin,
    LockableMixin,
    RevisionMixin,
    index.Indexed,
    models.Model,
):
    name = models.CharField(max_length=160)
    slug = models.SlugField(max_length=160, unique=True)
    address = models.TextField()
    locality = models.CharField(max_length=160, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    landline = models.CharField(max_length=30, blank=True)
    mobile = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    google_maps_url = models.URLField(blank=True)
    map_embed_url = models.URLField(blank=True)
    reception_hours = models.TextField(blank=True)
    doctor_hours = models.TextField(blank=True)
    procedure_hours = models.TextField(blank=True)
    directions = RichTextField(blank=True)
    hero_image = models.ForeignKey(
        get_image_model_string(),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    is_primary = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)
    create_public_page = models.BooleanField(
        default=True,
        help_text=(
            "When this published record has no linked Clinic page, create one "
            "automatically as a draft."
        ),
    )
    publish_public_page_automatically = models.BooleanField(
        default=False,
        help_text=(
            "Publish the generated Clinic page immediately. Leave disabled to "
            "review and publish the page manually."
        ),
    )

    panels = [
        MultiFieldPanel(
            [
                FieldPanel("name"),
                FieldPanel("slug"),
                FieldPanel("address"),
                FieldRowPanel(
                    [FieldPanel("locality"), FieldPanel("postal_code")]
                ),
            ],
            heading="Location",
        ),
        MultiFieldPanel(
            [
                FieldPanel("landline"),
                FieldPanel("mobile"),
                FieldPanel("email"),
                FieldPanel("google_maps_url"),
                FieldPanel("map_embed_url"),
            ],
            heading="Contact and maps",
        ),
        MultiFieldPanel(
            [
                FieldPanel("reception_hours"),
                FieldPanel("doctor_hours"),
                FieldPanel("procedure_hours"),
            ],
            heading="Hours",
        ),
        FieldPanel("directions"),
        FieldPanel("hero_image"),
        MultiFieldPanel(
            [
                FieldPanel("create_public_page"),
                FieldPanel("publish_public_page_automatically"),
            ],
            heading="Website page automation",
            help_text=(
                "Automatic clinic lists update from active published records. "
                "These options additionally create and maintain a dedicated page."
            ),
        ),
        FieldRowPanel(
            [
                FieldPanel("is_primary"),
                FieldPanel("is_active"),
                FieldPanel("sort_order"),
            ]
        ),
        PublishingPanel(),
    ]

    search_fields = [
        index.SearchField("name"),
        index.SearchField("address"),
        index.SearchField("locality"),
    ]

    class Meta:
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name


@register_snippet
class ReusableSection(
    DraftStateMixin,
    LockableMixin,
    RevisionMixin,
    index.Indexed,
    models.Model,
):
    name = models.CharField(max_length=160, unique=True)
    description = models.CharField(max_length=300, blank=True)
    body = StreamField(
        PageBodyStreamBlock(),
        blank=True,
        use_json_field=True,
    )
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    panels = [
        FieldPanel("name"),
        FieldPanel("description"),
        HelpPanel(
            content=(
                "<p>Reusable sections can be inserted on many pages. Editing "
                "and publishing this record updates every page that uses it.</p>"
            )
        ),
        FieldPanel("body"),
        FieldPanel("is_active"),
        PublishingPanel(),
    ]

    search_fields = [
        index.SearchField("name"),
        index.SearchField("description"),
    ]

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


@register_setting(icon="cog")
class SiteSettings(BaseSiteSetting):
    clinic_name = models.CharField(
        max_length=180,
        default="Aastha Skin & Dermato-Cosmetic Centre",
    )
    short_name = models.CharField(
        max_length=100,
        default="Aastha Skin Centre",
    )
    tagline = models.CharField(
        max_length=180,
        default="Dermatologist-led skin, hair and laser care in Jammu",
    )
    logo = models.ForeignKey(
        get_image_model_string(),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    favicon = models.ForeignKey(
        get_image_model_string(),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    default_social_image = models.ForeignKey(
        get_image_model_string(),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )

    studio_publish_consultation_policy = models.BooleanField(
        "Show approved consultation policy in Studio V4",
        default=False,
        help_text="Enable after approving the fee, currency and included follow-up terms. Otherwise Studio V4 directs visitors to reception.",
    )
    consultation_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("500.00"),
    )
    currency_symbol = models.CharField(max_length=5, default="₹")
    follow_up_days = models.PositiveIntegerField(default=10)
    follow_up_included = models.BooleanField(default=True)
    fee_note = models.CharField(
        max_length=300,
        default=(
            "One follow-up consultation for the same concern is included "
            "within the stated period. Medicines, tests and procedures are separate."
        ),
    )

    primary_mobile = models.CharField(max_length=30, default="7006613362")
    secondary_mobile = models.CharField(max_length=30, default="9796676541")
    whatsapp_mobile = models.CharField(max_length=30, default="7006613362")
    email = models.EmailField(default="aasthaskinsurgs@gmail.com")
    appointment_confirmation_text = models.TextField(
        default=(
            "Submitting the form requests an appointment. It is confirmed "
            "only after the clinic contacts you."
        )
    )
    emergency_note = models.TextField(
        default="Clinic phone numbers are not emergency-service numbers."
    )

    instagram_url = models.URLField(blank=True)
    youtube_url = models.URLField(blank=True)
    facebook_url = models.URLField(blank=True)

    header_navigation = StreamField(
        [("link", LinkBlock())],
        blank=True,
        use_json_field=True,
    )
    footer_navigation = StreamField(
        [("link", LinkBlock())],
        blank=True,
        use_json_field=True,
    )
    footer_text = RichTextField(blank=True)
    global_banner_text = models.CharField(max_length=240, blank=True)
    global_banner_link = models.URLField(blank=True)
    show_global_banner = models.BooleanField(default=False)

    medical_disclaimer = models.TextField(
        default=(
            "Results may vary from person to person. This content is for "
            "informational purposes only and does not substitute a consultation "
            "with a qualified medical professional."
        )
    )
    default_meta_description = models.CharField(
        max_length=160,
        default=(
            "Dermatologist-led skin, hair, laser and cosmetic care at Aastha "
            "Skin Centre in Jammu."
        ),
    )
    analytics_id = models.CharField(max_length=80, blank=True)
    search_console_verification = models.CharField(max_length=180, blank=True)

    panels = [
        MultiFieldPanel(
            [
                FieldPanel("clinic_name"),
                FieldPanel("short_name"),
                FieldPanel("tagline"),
                FieldPanel("logo"),
                FieldPanel("favicon"),
                FieldPanel("default_social_image"),
            ],
            heading="Brand",
        ),
        MultiFieldPanel(
            [
                FieldPanel("studio_publish_consultation_policy"),
                FieldRowPanel(
                    [
                        FieldPanel("consultation_fee"),
                        FieldPanel("currency_symbol"),
                        FieldPanel("follow_up_days"),
                    ]
                ),
                FieldPanel("follow_up_included"),
                FieldPanel("fee_note"),
            ],
            heading="Global fees and policy",
        ),
        MultiFieldPanel(
            [
                FieldPanel("primary_mobile"),
                FieldPanel("secondary_mobile"),
                FieldPanel("whatsapp_mobile"),
                FieldPanel("email"),
                FieldPanel("appointment_confirmation_text"),
                FieldPanel("emergency_note"),
            ],
            heading="Contact and appointments",
        ),
        MultiFieldPanel(
            [
                FieldPanel("instagram_url"),
                FieldPanel("youtube_url"),
                FieldPanel("facebook_url"),
            ],
            heading="Social media",
        ),
        MultiFieldPanel(
            [
                FieldPanel("header_navigation"),
                FieldPanel("footer_navigation"),
                FieldPanel("footer_text"),
                FieldPanel("show_global_banner"),
                FieldPanel("global_banner_text"),
                FieldPanel("global_banner_link"),
            ],
            heading="Navigation, footer and announcement",
        ),
        MultiFieldPanel(
            [
                FieldPanel("medical_disclaimer"),
                FieldPanel("default_meta_description"),
                FieldPanel("analytics_id"),
                FieldPanel("search_console_verification"),
            ],
            heading="Compliance, SEO and analytics",
        ),
    ]

    def smart_tokens(self) -> dict[str, str]:
        fee = f"{self.currency_symbol}{self.consultation_fee:,.0f}"
        whatsapp = re_digits(self.whatsapp_mobile)
        return {
            "clinic_name": self.clinic_name,
            "clinic_short_name": self.short_name,
            "consultation_fee": fee,
            "follow_up_days": str(self.follow_up_days),
            "primary_phone": self.primary_mobile,
            "primary_phone_digits": self.primary_phone_digits,
            "secondary_phone": self.secondary_mobile,
            "secondary_phone_digits": self.secondary_phone_digits,
            "whatsapp_phone": self.whatsapp_mobile,
            "whatsapp_phone_digits": whatsapp,
            "whatsapp_url": f"https://wa.me/91{whatsapp[-10:]}",
            "email": self.email,
        }

    @property
    def primary_phone_digits(self) -> str:
        return re_digits(self.primary_mobile)

    @property
    def secondary_phone_digits(self) -> str:
        return re_digits(self.secondary_mobile)

    @property
    def whatsapp_url(self) -> str:
        digits = re_digits(self.whatsapp_mobile)
        return f"https://wa.me/91{digits[-10:]}"


def re_digits(value: str) -> str:
    return "".join(character for character in value if character.isdigit())


@register_snippet
class ExactPageLayout(models.Model):
    """Verified static-page markup used by the public parity renderer."""

    path = models.CharField(
        max_length=255,
        unique=True,
        help_text="Public path including leading and trailing slash.",
    )
    html = models.TextField(
        help_text=(
            "Trusted complete <main> element. Only administrators should edit "
            "this HTML."
        )
    )
    enabled = models.BooleanField(
        default=True,
        help_text=(
            "When disabled, the route uses its ordinary Wagtail page-builder "
            "layout."
        ),
    )
    source_hash = models.CharField(max_length=64, blank=True, editable=False)
    updated_at = models.DateTimeField(auto_now=True)

    panels = [
        FieldPanel("path"),
        FieldPanel("enabled"),
        FieldPanel("html"),
    ]

    class Meta:
        ordering = ["path"]
        verbose_name = "Exact page layout"
        verbose_name_plural = "Exact page layouts"

    def __str__(self):
        return self.path


class BaseFlexiblePage(Page):
    layout_mode = models.CharField(
        max_length=20,
        choices=LAYOUT_MODE_CHOICES,
        default="hybrid",
        help_text=(
            "Hybrid keeps the verified design and inserts sections from the "
            "Exact-design additions field. Builder replaces the exact design "
            "with the Full page builder."
        ),
    )
    eyebrow = models.CharField(max_length=120, blank=True)
    introduction = models.TextField(blank=True)
    hero_image = models.ForeignKey(
        get_image_model_string(),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    hero_video_url = models.URLField(blank=True)
    hero_media_position = models.CharField(
        max_length=20,
        choices=[
            ("right", "Right"),
            ("left", "Left"),
            ("background", "Background"),
            ("none", "None"),
        ],
        default="right",
    )
    layout_additions = StreamField(
        PageAdditionStreamBlock(),
        blank=True,
        use_json_field=True,
        help_text=(
            "Sections added here appear inside the current exact design. "
            "Each section has its own Placement, spacing and responsive layout."
        ),
    )
    body = StreamField(
        PageBodyStreamBlock(),
        blank=True,
        use_json_field=True,
        help_text=(
            "Complete replacement layout used when Rendering mode is Full "
            "visual page builder."
        ),
    )
    categories = ParentalManyToManyField(
        ContentCategory,
        blank=True,
        related_name="+",
    )
    show_consultation_sidebar = models.BooleanField(default=True)
    show_clinic_choices = models.BooleanField(default=True)
    show_medical_disclaimer = models.BooleanField(default=True)
    review_status = models.CharField(
        max_length=20,
        choices=REVIEW_CHOICES,
        default="medical",
    )
    clinical_author = models.ForeignKey(
        Doctor,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text="Optional clinical author if distinct from the medical reviewer.",
    )
    reviewed_by = models.ForeignKey(
        Doctor,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    medical_review_date = models.DateField(null=True, blank=True)
    next_review_date = models.DateField(null=True, blank=True)
    supporting_references = models.TextField(
        blank=True,
        help_text="Optional verified clinical guidelines or medical references (one per line).",
    )
    canonical_url_override = models.URLField(blank=True)
    social_image = models.ForeignKey(
        get_image_model_string(),
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    noindex = models.BooleanField(
        default=False,
        help_text="Hide this page from search engines while keeping it accessible.",
    )
    hide_from_internal_search = models.BooleanField(default=False)

    content_panels = Page.content_panels + [
        MultiFieldPanel(
            [FieldPanel("layout_mode")],
            heading="Rendering mode",
            help_text=(
                "Recommended: keep Exact design + editor additions. Switch to "
                "Full visual page builder only when replacing the complete page."
            ),
        ),
        MultiFieldPanel(
            [
                FieldPanel("eyebrow"),
                FieldPanel("introduction"),
                FieldPanel("hero_image"),
                FieldPanel("hero_video_url"),
                FieldPanel("hero_media_position"),
            ],
            heading="Page introduction and builder hero",
            classname="collapsible collapsed",
        ),
        HelpPanel(
            content=(
                "<div class='aastha-editor-guide'>"
                "<p><strong>Adding to the current design:</strong> use "
                "<em>Exact-design additions</em>. Add a section, open its "
                "<em>Placement, spacing and responsive layout</em>, then choose "
                "After hero, article end, page end, or before/after an existing "
                "section anchor.</p>"
                "<p><strong>Replacing the page:</strong> choose Full visual page "
                "builder and edit the complete builder below. Preview before "
                "publishing; revisions allow rollback.</p>"
                "</div>"
            )
        ),
        MultiFieldPanel(
            [FieldPanel("layout_additions")],
            heading="Exact-design additions",
            help_text=(
                "This field is empty on existing pages, so nothing changes "
                "until you add a section. Drag sections to control their order "
                "within the same placement."
            ),
        ),
        MultiFieldPanel(
            [FieldPanel("body")],
            heading="Full page builder",
            help_text=(
                "Used only in Full visual page builder mode, or as a safe "
                "fallback when no exact layout exists."
            ),
            classname="collapsible collapsed",
        ),
        MultiFieldPanel(
            [
                FieldPanel("categories"),
                FieldPanel("show_consultation_sidebar"),
                FieldPanel("show_clinic_choices"),
                FieldPanel("show_medical_disclaimer"),
            ],
            heading="Page relationships and shared sections",
            classname="collapsible collapsed",
        ),
        MultiFieldPanel(
            [
                FieldPanel("review_status"),
                FieldRowPanel(
                    [
                        FieldPanel("clinical_author"),
                        FieldPanel("reviewed_by"),
                    ]
                ),
                FieldRowPanel(
                    [
                        FieldPanel("medical_review_date"),
                        FieldPanel("next_review_date"),
                    ]
                ),
                FieldPanel("supporting_references"),
            ],
            heading="Medical review & clinical E-E-A-T",
            classname="collapsible collapsed",
        ),
    ]

    promote_panels = Page.promote_panels + [
        FieldPanel("canonical_url_override"),
        FieldPanel("social_image"),
        FieldPanel("noindex"),
        FieldPanel("hide_from_internal_search"),
    ]

    search_fields = Page.search_fields + [
        index.SearchField("introduction"),
        index.SearchField("layout_additions"),
        index.SearchField("body"),
        index.FilterField("layout_mode"),
        index.FilterField("review_status"),
        index.FilterField("hide_from_internal_search"),
    ]

    class Meta:
        abstract = True

    def get_template(self, request, *args, **kwargs):
        from .complete_preview import page_enabled
        if page_enabled(request, self):
            from .complete_preview import studio_enabled, studio_v3_enabled, studio_v4_renderer_enabled
            if studio_v4_renderer_enabled(request):
                return "home/studio_v4/page.html"
            if studio_v3_enabled(request):
                return "home/studio_v3/page.html"
            if studio_enabled(request):
                return "home/studio/page.html"
            return "home/complete/page.html"
        return super().get_template(request, *args, **kwargs)

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        context["clinic_locations"] = ClinicLocation.objects.filter(
            is_active=True,
            live=True,
        )
        context["active_doctors"] = Doctor.objects.filter(
            is_active=True,
            live=True,
        )
        from .complete_preview import page_enabled
        if page_enabled(request, self):
            from .complete_content import page_context
            context.update(page_context(self, request))
        return context

    def get_sitemap_urls(self, request=None):
        if self.noindex or (
            getattr(settings, "HOLD_PUBLIC_AREA_ROUTES", False)
            and is_held_public_area_page(self, request)
        ):
            return []
        return super().get_sitemap_urls(request=request)


class HomePage(BaseFlexiblePage):
    template = "home/home_page.html"
    max_count = 1
    parent_page_types = ["wagtailcore.Page"]
    subpage_types = [
        "home.ContentIndexPage",
        "home.StandardPage",
        "home.DoctorPage",
        "home.ClinicPage",
    ]


class ContentIndexPage(BaseFlexiblePage):
    template = "home/content_index_page.html"
    index_kind = models.CharField(
        max_length=20,
        choices=[
            ("conditions", "Conditions"),
            ("treatments", "Treatments"),
            ("blog", "Blog"),
            ("doctors", "Doctors"),
            ("clinics", "Clinics"),
            ("general", "General"),
        ],
        default="general",
    )
    cards_per_page = models.PositiveSmallIntegerField(default=12)
    listing_order = models.CharField(
        max_length=20,
        choices=[
            ("manual", "Manual drag-and-drop order"),
            ("newest", "Newest first"),
            ("alphabetical", "Alphabetical"),
        ],
        default="manual",
    )

    content_panels = BaseFlexiblePage.content_panels + [
        MultiFieldPanel(
            [
                FieldPanel("index_kind"),
                FieldPanel("cards_per_page"),
                FieldPanel("listing_order"),
            ],
            heading="Directory behaviour",
        )
    ]

    parent_page_types = ["home.HomePage", "home.StandardPage"]
    subpage_types = [
        "home.ConditionPage",
        "home.TreatmentPage",
        "home.BlogPage",
        "home.DoctorPage",
        "home.ClinicPage",
        "home.StandardPage",
    ]

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        entries = self.get_children().live().public()
        if self.listing_order == "newest":
            entries = entries.order_by("-first_published_at", "title")
        elif self.listing_order == "alphabetical":
            entries = entries.order_by("title")
        else:
            entries = entries.order_by("path")
        context["has_published_entries"] = entries.exists()
        context["entries"] = Paginator(
            entries.specific(),
            self.cards_per_page,
        ).get_page(request.GET.get("page"))
        return context


class ConditionPage(BaseFlexiblePage):
    template = "home/flexible_page.html"
    parent_page_types = ["home.ContentIndexPage"]
    subpage_types: list[str] = []


class TreatmentPage(BaseFlexiblePage):
    template = "home/flexible_page.html"
    parent_page_types = ["home.ContentIndexPage"]
    subpage_types: list[str] = []


class StandardPage(BaseFlexiblePage):
    template = "home/flexible_page.html"
    parent_page_types = [
        "home.HomePage",
        "home.ContentIndexPage",
        "home.StandardPage",
    ]
    subpage_types = [
        "home.StandardPage",
        "home.ContentIndexPage",
    ]

    def get_context(self, request, *args, **kwargs):
        context = super().get_context(request, *args, **kwargs)
        parent = self.get_parent().specific
        if getattr(parent, "slug", "") != "areas":
            return context

        from home.local_search import (
            AREA_BY_SLUG,
            PRIORITY_TREATMENT_SLUGS,
            related_area_slugs,
        )
        from seo_support.models import ClinicSEOProfile

        area = AREA_BY_SLUG.get(self.slug)
        if area is None:
            return context

        treatment_rows = list(
            TreatmentPage.objects.live()
            .public()
            .filter(slug__in=PRIORITY_TREATMENT_SLUGS)
        )
        treatment_by_slug = {item.slug: item for item in treatment_rows}
        context["local_search_treatments"] = [
            treatment_by_slug[slug]
            for slug in PRIORITY_TREATMENT_SLUGS
            if slug in treatment_by_slug
        ]

        related_slugs = related_area_slugs(self.slug)
        related_rows = list(
            StandardPage.objects.live()
            .public()
            .child_of(parent)
            .filter(slug__in=related_slugs)
        )
        related_by_slug = {item.slug: item for item in related_rows}
        context["local_search_related_areas"] = [
            related_by_slug[slug]
            for slug in related_slugs
            if slug in related_by_slug
        ]

        verified_service_areas = {
            item.casefold()
            for profile in ClinicSEOProfile.objects.filter(
                facts_verified_on__isnull=False
            )
            for item in profile.service_areas
        }
        context["local_search_area"] = area
        context["local_search_area_verified"] = (
            area["name"].casefold() in verified_service_areas
        )
        return context


class BlogPage(BaseFlexiblePage):
    template = "home/blog_page.html"
    published_date = models.DateField(default=timezone.localdate)
    author = models.ForeignKey(
        Doctor,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="blog_posts",
    )
    reading_time_minutes = models.PositiveSmallIntegerField(default=5)
    featured = models.BooleanField(default=False)

    content_panels = BaseFlexiblePage.content_panels + [
        MultiFieldPanel(
            [
                FieldPanel("published_date"),
                FieldPanel("author"),
                FieldPanel("reading_time_minutes"),
                FieldPanel("featured"),
            ],
            heading="Article details",
        )
    ]

    search_fields = BaseFlexiblePage.search_fields + [
        index.FilterField("published_date"),
        index.FilterField("featured"),
    ]

    parent_page_types = ["home.ContentIndexPage"]
    subpage_types: list[str] = []


class DoctorPage(BaseFlexiblePage):
    template = "home/doctor_page.html"
    doctor = models.ForeignKey(
        Doctor,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="pages",
    )
    auto_sync_from_record = models.BooleanField(
        default=True,
        help_text=(
            "Keep page title, slug, introduction and hero image synchronised "
            "with the linked Doctor record. Disable before customising those fields."
        ),
    )

    content_panels = BaseFlexiblePage.content_panels + [
        MultiFieldPanel(
            [FieldPanel("doctor"), FieldPanel("auto_sync_from_record")],
            heading="Doctor record connection",
        ),
    ]

    parent_page_types = ["home.HomePage", "home.ContentIndexPage"]
    subpage_types: list[str] = []


class ClinicPage(BaseFlexiblePage):
    template = "home/clinic_page.html"
    clinic = models.ForeignKey(
        ClinicLocation,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="pages",
    )
    auto_sync_from_record = models.BooleanField(
        default=True,
        help_text=(
            "Keep page title, slug, introduction and hero image synchronised "
            "with the linked Clinic record. Disable before customising those fields."
        ),
    )

    content_panels = BaseFlexiblePage.content_panels + [
        MultiFieldPanel(
            [FieldPanel("clinic"), FieldPanel("auto_sync_from_record")],
            heading="Clinic record connection",
        ),
    ]

    parent_page_types = ["home.HomePage", "home.ContentIndexPage"]
    subpage_types: list[str] = []


KNOWLEDGE_CATEGORY_CHOICES = [
    ("clinic_policy", "Clinic & consultation policy"),
    ("treatment_faq", "Treatment or procedure FAQ"),
    ("concern_synonym", "Patient-language synonym & guide mapping"),
    ("preparation_guide", "Consultation preparation & checklist"),
    ("approved_response", "Approved clinic response"),
]

FAQ_CATEGORY_CHOICES = [
    ("general", "General clinic questions"),
    ("consultation", "Consultation, fees & follow-up"),
    ("treatments", "Treatments & procedures"),
    ("clinics", "Jammu branches & timings"),
    ("preparation", "Before your visit"),
]


@register_snippet
class DermaDewKnowledgeEntry(
    DraftStateMixin,
    LockableMixin,
    RevisionMixin,
    index.Indexed,
    models.Model,
):
    """Authoritative clinic knowledge managed in Wagtail that feeds Derma Dew automatically."""

    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=180, unique=True)
    category = models.CharField(
        max_length=32,
        choices=KNOWLEDGE_CATEGORY_CHOICES,
        default="approved_response",
    )
    synonyms_csv = models.TextField(
        blank=True,
        help_text=(
            "Comma-separated patient search phrases, Hindi/Hinglish terms, or "
            "alternate spellings that should trigger this approved knowledge entry."
        ),
    )
    approved_answer = models.TextField(
        help_text=(
            "Clinically or administratively approved factual answer. Keep clear, "
            "concise (under 900 characters), and free of individualized diagnosis."
        )
    )
    source_citation = models.CharField(
        max_length=220,
        blank=True,
        help_text="Authoritative source reference (for example: Aastha Consultation Policy or published guide title).",
    )
    linked_page = models.ForeignKey(
        Page,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
        help_text="Optional verified website page cited alongside this entry.",
    )
    review_status = models.CharField(
        max_length=20,
        choices=REVIEW_CHOICES,
        default="draft",
    )
    reviewed_by = models.ForeignKey(
        Doctor,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    panels = [
        MultiFieldPanel(
            [
                FieldPanel("title"),
                FieldPanel("slug"),
                FieldPanel("category"),
            ],
            heading="Knowledge entry identity",
        ),
        FieldPanel("synonyms_csv"),
        FieldPanel("approved_answer"),
        MultiFieldPanel(
            [
                FieldPanel("source_citation"),
                FieldPanel("linked_page"),
            ],
            heading="Source citation & verified link",
        ),
        MultiFieldPanel(
            [
                FieldPanel("review_status"),
                FieldPanel("reviewed_by"),
                FieldRowPanel([FieldPanel("is_active"), FieldPanel("sort_order")]),
            ],
            heading="Approval & publication controls",
        ),
        PublishingPanel(),
    ]

    search_fields = [
        index.SearchField("title"),
        index.SearchField("synonyms_csv"),
        index.SearchField("approved_answer"),
        index.SearchField("source_citation"),
    ]

    class Meta:
        ordering = ["sort_order", "title"]
        verbose_name = "Derma Dew knowledge entry"
        verbose_name_plural = "Derma Dew knowledge entries"

    def clean(self):
        super().clean()
        answer = (self.approved_answer or "").strip()
        if not answer:
            raise ValidationError({"approved_answer": "Provide an approved factual answer."})
        if len(answer) > 1200:
            raise ValidationError(
                {"approved_answer": "Keep approved assistant answers concise (1,200 characters or fewer)."}
            )
        if self.review_status == "approved" and not (self.source_citation or "").strip() and not self.linked_page_id:
            raise ValidationError(
                {"source_citation": "Approved knowledge entries require a source citation or linked verified page."}
            )

    def synonym_list(self) -> list[str]:
        return [item.strip() for item in (self.synonyms_csv or "").split(",") if item.strip()]

    def __str__(self):
        return self.title


@register_snippet
class ClinicFAQ(
    DraftStateMixin,
    LockableMixin,
    RevisionMixin,
    index.Indexed,
    models.Model,
):
    """Structured clinic FAQ snippet with draft/publish workflow feeding both site and Derma Dew."""

    question = models.CharField(max_length=240)
    answer = models.TextField()
    category = models.CharField(
        max_length=24,
        choices=FAQ_CATEGORY_CHOICES,
        default="general",
    )
    linked_page = models.ForeignKey(
        Page,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    review_status = models.CharField(
        max_length=20,
        choices=REVIEW_CHOICES,
        default="approved",
    )
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    panels = [
        FieldPanel("question"),
        FieldPanel("answer"),
        FieldRowPanel([FieldPanel("category"), FieldPanel("review_status")]),
        FieldPanel("linked_page"),
        FieldRowPanel([FieldPanel("is_active"), FieldPanel("sort_order")]),
        PublishingPanel(),
    ]

    search_fields = [
        index.SearchField("question"),
        index.SearchField("answer"),
    ]

    class Meta:
        ordering = ["sort_order", "question"]
        verbose_name = "Clinic FAQ"
        verbose_name_plural = "Clinic FAQs"

    def clean(self):
        super().clean()
        if len((self.question or "").strip()) < 6:
            raise ValidationError({"question": "Enter a clear full question (at least 6 characters)."})
        if len((self.answer or "").strip()) < 10:
            raise ValidationError({"answer": "Enter a clear, helpful answer."})

    def __str__(self):
        return self.question


APPOINTMENT_STATUS_CHOICES = [
    ("pending", "Pending review"),
    ("reviewed", "Reviewed by reception"),
    ("confirmed", "Confirmed by staff"),
    ("rescheduled", "Rescheduled"),
    ("cancelled", "Cancelled"),
    ("completed", "Completed"),
]

APPOINTMENT_BRANCH_CHOICES = [
    ("karan-nagar", "Karan Nagar / Amphalla"),
    ("paloura", "Paloura Chowk"),
    ("no-preference", "No preference"),
]

APPOINTMENT_SOURCE_CHOICES = [
    ("website_form", "Website consultation form"),
    ("derma_dew", "Derma Dew concierge"),
    ("reception_manual", "Reception desk entry"),
]

WHATSAPP_HANDOFF_CHOICES = [
    ("not_opened", "Not opened"),
    ("prepared_by_patient", "Prepared on patient device (not confirmed)"),
]


def _default_retention_expiry():
    return timezone.now() + timedelta(days=90)


def generate_appointment_reference() -> str:
    stamp = timezone.localdate().strftime("%Y%m%d")
    token = secrets.token_hex(3).upper()
    return f"AST-{stamp}-{token}"


def compute_appointment_fingerprint(branch_slug: str, mobile: str, preferred_date, preferred_time: str) -> str:
    clean_mobile = re_digits(mobile)[-10:]
    date_part = preferred_date.isoformat() if hasattr(preferred_date, "isoformat") else str(preferred_date or "")
    raw = f"{branch_slug.strip().lower()}|{clean_mobile}|{date_part}|{str(preferred_time or '').strip().lower()}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


class AppointmentRequest(models.Model):
    """Private administrative appointment request record (NOT an EMR).

    Live public capture stays strictly gated behind settings.AASTHA_ENABLE_RECEPTION_CAPTURE
    (default False) until explicit privacy and operational sign-off.
    """

    reference_code = models.CharField(
        max_length=24,
        unique=True,
        default=generate_appointment_reference,
        db_index=True,
    )
    status = models.CharField(
        max_length=20,
        choices=APPOINTMENT_STATUS_CHOICES,
        default="pending",
        db_index=True,
    )
    branch_slug = models.CharField(
        max_length=24,
        choices=APPOINTMENT_BRANCH_CHOICES,
        default="no-preference",
        db_index=True,
    )
    preferred_date = models.DateField(null=True, blank=True, db_index=True)
    preferred_time = models.CharField(max_length=60, blank=True, default="Any available time")
    doctor = models.ForeignKey(
        Doctor,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="appointment_requests",
    )
    requester_name = models.CharField(max_length=120)
    requester_mobile = models.CharField(max_length=15)
    concern_category = models.CharField(max_length=100, blank=True)
    source = models.CharField(
        max_length=24,
        choices=APPOINTMENT_SOURCE_CHOICES,
        default="website_form",
    )
    whatsapp_handoff_status = models.CharField(
        max_length=24,
        choices=WHATSAPP_HANDOFF_CHOICES,
        default="not_opened",
    )
    consent_recorded = models.BooleanField(default=False)
    consent_timestamp = models.DateTimeField(null=True, blank=True)
    dedupe_fingerprint = models.CharField(max_length=64, blank=True, db_index=True)
    idempotency_key = models.CharField(
        max_length=80,
        blank=True,
        null=True,
        unique=True,
        db_index=True,
        help_text="Client/server idempotency token preventing duplicate inserts on refresh, retry, or concurrency.",
    )
    active_dedupe_key = models.CharField(
        max_length=80,
        blank=True,
        null=True,
        unique=True,
        db_index=True,
        help_text="DB-level unique guard for active requests sharing the same contact/branch/date/time on a given day.",
    )
    staff_notes = models.TextField(
        blank=True,
        help_text="Restricted reception notes. Never shown publicly.",
    )
    retention_expires_at = models.DateTimeField(default=_default_retention_expiry, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        permissions = [
            ("confirm_appointmentrequest", "Can confirm, reschedule or cancel appointment requests"),
            ("purge_appointmentrequest", "Can purge expired appointment requests"),
        ]

    def save(self, *args, **kwargs):
        self.requester_mobile = re_digits(self.requester_mobile)[-10:]
        if not self.dedupe_fingerprint:
            self.dedupe_fingerprint = compute_appointment_fingerprint(
                self.branch_slug, self.requester_mobile, self.preferred_date, self.preferred_time
            )
        if self.status in {"pending", "reviewed", "confirmed", "rescheduled"}:
            day_stamp = (self.created_at.date() if self.created_at else timezone.localdate()).isoformat()
            if not self.active_dedupe_key:
                self.active_dedupe_key = f"{self.dedupe_fingerprint[:60]}:{day_stamp}"
        else:
            self.active_dedupe_key = None
        if self.idempotency_key == "":
            self.idempotency_key = None
        if self.consent_recorded and not self.consent_timestamp:
            self.consent_timestamp = timezone.now()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.reference_code} ({self.get_status_display()})"


class AppointmentAuditEvent(models.Model):
    """Immutable audit trail for reception dashboard status changes and notes."""

    appointment_request = models.ForeignKey(
        AppointmentRequest,
        on_delete=models.CASCADE,
        related_name="audit_events",
    )
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    actor_username = models.CharField(max_length=150, blank=True)
    action = models.CharField(max_length=40)
    from_status = models.CharField(max_length=20, blank=True)
    to_status = models.CharField(max_length=20, blank=True)
    note = models.CharField(max_length=300, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.appointment_request.reference_code}: {self.action}"


CLINICAL_HANDOFF_STATUS_CHOICES = [
    ("prepared_draft", "Prepared draft (on device only)"),
    ("submitted_request", "Submitted request"),
    ("received_request", "Received request (awaiting physician review)"),
    ("doctor_reviewed", "Doctor reviewed"),
]


class DoctorClinicalHandoff(models.Model):
    """Restricted patient-approved clinical summary & optional separately-consented physician note.

    Privacy & Data-Minimization Contract:
    - Stored separately from AppointmentRequest logistics so reception staff NEVER view
      clinical symptom narratives or sensitive medical disclosures (e.g. HIV/immune status).
    - Requires explicit patient approval for general consultation summary and SEPARATE
      explicit informed consent before recording any sensitive clinical note.
    - Access strictly gated by `home.view_doctor_clinical_handoff` / `home.review_doctor_clinical_handoff`
      (or superuser). Regular receptionists receive 403 Forbidden.
    """

    appointment_request = models.OneToOneField(
        AppointmentRequest,
        on_delete=models.CASCADE,
        related_name="doctor_handoff",
    )
    primary_reason = models.CharField(max_length=200, blank=True)
    symptoms_and_duration = models.TextField(blank=True)
    prior_treatments = models.TextField(blank=True)
    questions_for_doctor = models.TextField(blank=True)
    patient_summary_approved = models.BooleanField(default=False)
    has_sensitive_disclosure = models.BooleanField(default=False, db_index=True)
    sensitive_clinical_note = models.TextField(
        blank=True,
        help_text="Restricted doctor-only note. NEVER shown to reception staff or logged in audit trails.",
    )
    sensitive_consent_recorded = models.BooleanField(default=False)
    sensitive_consent_timestamp = models.DateTimeField(null=True, blank=True)
    delivery_status = models.CharField(
        max_length=24,
        choices=CLINICAL_HANDOFF_STATUS_CHOICES,
        default="received_request",
        db_index=True,
    )
    doctor_reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="reviewed_clinical_handoffs",
    )
    doctor_reviewed_at = models.DateTimeField(null=True, blank=True)
    doctor_review_note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        permissions = [
            ("view_doctor_clinical_handoff", "Can view restricted doctor clinical handoffs"),
            ("review_doctor_clinical_handoff", "Can mark restricted doctor clinical handoffs as doctor-reviewed"),
        ]

    def save(self, *args, **kwargs):
        if self.sensitive_clinical_note and not self.sensitive_consent_recorded:
            raise ValueError("Separate informed consent is required before saving a sensitive clinical note.")
        if self.sensitive_consent_recorded and not self.sensitive_consent_timestamp:
            self.sensitive_consent_timestamp = timezone.now()
        self.has_sensitive_disclosure = bool(self.sensitive_clinical_note.strip())
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Doctor handoff for {self.appointment_request.reference_code} ({self.get_delivery_status_display()})"


AGGREGATE_METRIC_KEYS = [
    ("page_view", "Page view"),
    ("guide_opened", "Treatment or concern guide opened"),
    ("clinic_interest", "Clinic branch interest"),
    ("dew_assistant_opened", "Derma Dew opened"),
    ("dew_response_success", "Derma Dew response succeeded"),
    ("dew_unanswered_query", "Derma Dew unanswered / fallback query"),
    ("dew_consultation_interest", "Consultation interest"),
    ("dew_appointment_draft_started", "Appointment draft started"),
    ("dew_appointment_draft_completed", "Appointment draft completed"),
    ("dew_whatsapp_handoff_initiated", "WhatsApp handoff initiated (not confirmed)"),
    ("dew_clinic_contact_clicked", "Clinic contact clicked"),
    ("device_desktop", "Desktop session"),
    ("device_mobile", "Mobile session"),
]


class DailyAggregateMetric(models.Model):
    """Strictly zero-PII daily aggregate counters for privacy-conscious admin insights."""

    metric_date = models.DateField(default=timezone.localdate, db_index=True)
    metric_key = models.CharField(max_length=48, choices=AGGREGATE_METRIC_KEYS, db_index=True)
    dimension = models.CharField(max_length=48, default="all", db_index=True)
    count = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [("metric_date", "metric_key", "dimension")]
        ordering = ["-metric_date", "metric_key"]

    def __str__(self):
        return f"{self.metric_date} {self.metric_key}[{self.dimension}]={self.count}"


LOCALITY_BRANCH_CHOICES = [
    ("paloura", "Paloura Chowk"),
    ("karan-nagar", "Karan Nagar / Amphalla"),
    ("both", "Offer both Jammu branches (let patient choose by timing/route)"),
]

REGIONAL_LANGUAGE_CHOICES = [
    ("dogri", "Dogri (डोगरी)"),
    ("kashmiri", "Kashmiri (کٲشُر)"),
    ("hindi", "Hindi (हिन्दी)"),
    ("hinglish", "Hinglish"),
    ("english", "Indian English"),
]

REGIONAL_INTENT_CHOICES = [
    ("acne", "Acne, pimples & scars"),
    ("pigmentation", "Pigmentation, melasma & dark spots"),
    ("hair-fall", "Hair fall, thinning & scalp"),
    ("itching-allergy", "Itching, allergy & inflammatory rashes"),
    ("fungal-infection", "Fungal & skin infections"),
    ("laser-hair", "Laser hair reduction & procedures"),
    ("paediatric", "Children's dermatology"),
    ("moles-warts", "Moles, warts, tags & nails"),
    ("scars", "Scars, keloids & resurfacing"),
    ("clinic-directions", "Clinic locations & directions"),
    ("appointment-booking", "Appointment request & timings"),
    ("fees-policy", "Consultation fees & follow-up"),
    ("urgent-safety", "Urgent / non-dermatology safety escalation"),
    ("general", "General conversational expression"),
]


@register_snippet
class JammuLocalityRecommendation(
    DraftStateMixin,
    LockableMixin,
    RevisionMixin,
    index.Indexed,
    models.Model,
):
    """CMS-managed Jammu neighbourhood & landmark mapping to Aastha branches."""

    name = models.CharField(
        max_length=140,
        help_text="Verified neighbourhood or landmark name (e.g. Roop Nagar / Rupnagar).",
    )
    slug = models.SlugField(max_length=140, unique=True)
    recommended_branch = models.CharField(
        max_length=24,
        choices=LOCALITY_BRANCH_CHOICES,
        default="both",
    )
    aliases_csv = models.TextField(
        blank=True,
        help_text=(
            "Comma-separated alternate spellings, nearby landmarks, Hindi, Hinglish, "
            "Dogri (Devanagari/Roman), and Kashmiri (Perso-Arabic/Roman) variants."
        ),
    )
    guidance_note = models.TextField(
        blank=True,
        help_text=(
            "Factual guidance note for visitors from this area. Do NOT invent distances, "
            "travel times, or traffic estimates."
        ),
    )
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    panels = [
        MultiFieldPanel(
            [
                FieldPanel("name"),
                FieldPanel("slug"),
                FieldPanel("recommended_branch"),
            ],
            heading="Locality & recommended Aastha branch",
        ),
        FieldPanel("aliases_csv"),
        FieldPanel("guidance_note"),
        FieldRowPanel([FieldPanel("is_active"), FieldPanel("sort_order")]),
        PublishingPanel(),
    ]

    search_fields = [
        index.SearchField("name"),
        index.SearchField("aliases_csv"),
        index.SearchField("guidance_note"),
    ]

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name = "Jammu locality recommendation"
        verbose_name_plural = "Jammu locality recommendations"

    def alias_list(self) -> list[str]:
        return [item.strip() for item in (self.aliases_csv or "").split(",") if item.strip()]

    def __str__(self):
        return f"{self.name} → {self.get_recommended_branch_display()}"


@register_snippet
class RegionalLanguageTerm(
    DraftStateMixin,
    LockableMixin,
    RevisionMixin,
    index.Indexed,
    models.Model,
):
    """CMS-managed regional terminology & patient expressions (Dogri, Kashmiri, Hindi, Hinglish)."""

    language = models.CharField(max_length=20, choices=REGIONAL_LANGUAGE_CHOICES, default="dogri")
    term = models.CharField(max_length=160, help_text="Primary expression (native script or Roman).")
    aliases_csv = models.TextField(
        blank=True,
        help_text="Comma-separated script, transliteration, and colloquial spelling variants.",
    )
    canonical_intent = models.CharField(max_length=32, choices=REGIONAL_INTENT_CHOICES, default="general")
    english_meaning = models.CharField(max_length=220)
    regional_response_hint = models.TextField(
        blank=True,
        help_text="Optional native-speaker reviewed regional wording hint for Derma Dew.",
    )
    linked_page = models.ForeignKey(
        Page,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    review_status = models.CharField(max_length=20, choices=REVIEW_CHOICES, default="draft")
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    panels = [
        MultiFieldPanel(
            [
                FieldRowPanel([FieldPanel("language"), FieldPanel("canonical_intent")]),
                FieldPanel("term"),
                FieldPanel("aliases_csv"),
                FieldPanel("english_meaning"),
            ],
            heading="Regional term & patient meaning",
        ),
        FieldPanel("regional_response_hint"),
        FieldPanel("linked_page"),
        FieldRowPanel([FieldPanel("review_status"), FieldPanel("is_active"), FieldPanel("sort_order")]),
        PublishingPanel(),
    ]

    search_fields = [
        index.SearchField("term"),
        index.SearchField("aliases_csv"),
        index.SearchField("english_meaning"),
    ]

    class Meta:
        ordering = ["language", "sort_order", "term"]
        verbose_name = "Regional language term"
        verbose_name_plural = "Regional language terms"

    def alias_list(self) -> list[str]:
        return [item.strip() for item in (self.aliases_csv or "").split(",") if item.strip()]

    def __str__(self):
        return f"[{self.get_language_display()}] {self.term} ({self.canonical_intent})"


class SearchConsoleSnapshot(models.Model):
    """Strictly zero-PII manual Search Console CSV/aggregate snapshot for Website Insights.

    Stores only search-engine aggregate metrics (never patient names, phones,
    booking details, or chat transcripts). Never populated with fabricated numbers.
    """

    source_label = models.CharField(
        max_length=160,
        help_text="Descriptive label, e.g. 'GSC Web Export (2026-09-20 to 2026-12-19)'.",
    )
    window_start = models.DateField(null=True, blank=True)
    window_end = models.DateField(null=True, blank=True)
    total_impressions = models.PositiveIntegerField(default=0)
    total_clicks = models.PositiveIntegerField(default=0)
    avg_ctr_pct = models.FloatField(default=0.0)
    avg_position = models.FloatField(default=0.0)
    mobile_impressions = models.PositiveIntegerField(default=0)
    desktop_impressions = models.PositiveIntegerField(default=0)
    top_queries_json = models.JSONField(default=list, blank=True)
    top_pages_json = models.JSONField(default=list, blank=True)
    imported_by = models.CharField(max_length=120, blank=True)
    imported_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-imported_at"]
        verbose_name = "Search Console snapshot"
        verbose_name_plural = "Search Console snapshots"

    def __str__(self):
        return f"{self.source_label} ({self.total_clicks} clicks / {self.total_impressions} imp)"


STAFF_FEEDBACK_CATEGORY_CHOICES = [
    ("content_correction", "Content correction"),
    ("medical_correction", "Medical information correction (clinician approval)"),
    ("design_formatting", "Design & formatting feedback"),
    ("missing_info", "Missing service or information"),
    ("technical_error", "Technical error"),
]

STAFF_FEEDBACK_TRACK_CHOICES = [
    ("medical_approval", "Medical Content Approval"),
    ("editorial_design", "Design, Content & Technical"),
]

STAFF_FEEDBACK_STATUS_CHOICES = [
    ("new", "New"),
    ("under_review", "Under Review"),
    ("approved", "Approved"),
    ("fixed", "Fixed"),
    ("rejected", "Rejected"),
]


class StaffReviewFeedback(models.Model):
    """Staging-only clinic staff review feedback register.

    Strictly separates Medical Content Approval (requiring clinician review)
    from ordinary design, content, or technical feedback. Never stores patient
    identifiers or clinical photographs. Supports JSON import/export so feedback
    collected on disposable/ephemeral staging instances is never lost.
    """

    reference_code = models.CharField(max_length=32, unique=True, db_index=True)
    category = models.CharField(
        max_length=32,
        choices=STAFF_FEEDBACK_CATEGORY_CHOICES,
        default="content_correction",
        db_index=True,
    )
    review_track = models.CharField(
        max_length=24,
        choices=STAFF_FEEDBACK_TRACK_CHOICES,
        default="editorial_design",
        db_index=True,
    )
    status = models.CharField(
        max_length=20,
        choices=STAFF_FEEDBACK_STATUS_CHOICES,
        default="new",
        db_index=True,
    )
    page_url = models.CharField(max_length=500)
    page_path = models.CharField(max_length=300, blank=True, db_index=True)
    page_title = models.CharField(max_length=240, blank=True)
    release_id = models.CharField(max_length=64, blank=True)
    device_summary = models.CharField(max_length=160, blank=True)
    viewport_width = models.PositiveIntegerField(null=True, blank=True)
    viewport_height = models.PositiveIntegerField(null=True, blank=True)
    reviewer_name = models.CharField(max_length=120, blank=True)
    summary = models.CharField(max_length=220)
    details = models.TextField()
    has_screenshot_attached = models.BooleanField(default=False)
    resolution_note = models.TextField(blank=True)
    reviewed_by_name = models.CharField(max_length=120, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Staff review feedback"
        verbose_name_plural = "Staff review feedback entries"

    def save(self, *args, **kwargs):
        self.review_track = (
            "medical_approval"
            if self.category == "medical_correction"
            else "editorial_design"
        )
        super().save(*args, **kwargs)

    def __str__(self):
        return f"[{self.reference_code}] {self.get_category_display()} — {self.summary[:60]}"
