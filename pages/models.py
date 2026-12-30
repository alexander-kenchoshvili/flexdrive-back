from django.core.exceptions import ValidationError
from django.db import models, transaction
from ckeditor.fields import RichTextField

from common.image_processing import (
    build_conversion_update_fields,
    build_resized_webp_content,
    convert_image_field_to_webp,
    save_generated_webp_to_field,
)
from common.models_mixins import WebPImageMixin
from .home_copy import validate_home_translations
from common.listing_seo import TranslatedListingSEO



class Page(TranslatedListingSEO):
    class FooterGroup(models.TextChoices):
        NAVIGATION = "navigation", "Navigation"
        HELP = "help", "Help"
        LEGAL = "legal", "Legal"

    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    menu_name_en = models.CharField("მენიუს სახელი (EN)", max_length=255, blank=True, default="")
    menu_name_ru = models.CharField("მენიუს სახელი (RU)", max_length=255, blank=True, default="")
    seo_title = models.CharField(max_length=255, blank=True, null=True)
    seo_description = models.TextField(blank=True, null=True)
    seo_image = models.ImageField(upload_to="seo/", blank=True, null=True)
    seo_noindex = models.BooleanField(default=False)
    seo_canonical_url = models.CharField(max_length=500, blank=True, null=True)

    show_in_menu = models.BooleanField(default=True)
    show_in_footer = models.BooleanField(default=False)
    footer_group = models.CharField(
        max_length=32,
        choices=FooterGroup.choices,
        blank=True,
        null=True,
    )
    footer_order = models.PositiveIntegerField(default=0)
    footer_label = models.CharField(max_length=255, blank=True, null=True)
    order = models.PositiveIntegerField(default=0)
    parent = models.ForeignKey(
        'self',
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name='children'
    )
    url = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return self.name


class FooterSettings(models.Model):
    home_translations = models.JSONField("მთავარი გვერდის თარგმანები", default=dict, blank=True,
                                         validators=[validate_home_translations])
    brand_name = models.CharField(max_length=255, default="FlexDrive")
    brand_description = models.TextField(blank=True, null=True)
    trust_item_1 = models.CharField(max_length=255, blank=True, null=True)
    trust_item_2 = models.CharField(max_length=255, blank=True, null=True)
    trust_item_3 = models.CharField(max_length=255, blank=True, null=True)
    phone = models.CharField(max_length=255, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    working_hours = models.CharField(max_length=255, blank=True, null=True)
    city = models.CharField(max_length=255, blank=True, null=True)
    instagram_url = models.URLField(blank=True, null=True)
    facebook_url = models.URLField(blank=True, null=True)
    linkedin_url = models.URLField(blank=True, null=True)
    tiktok_url = models.URLField(blank=True, null=True)
    copyright_text = models.CharField(max_length=255, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Footer Settings"
        verbose_name_plural = "Footer Settings"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def __str__(self):
        return "Footer Settings"


class SiteSettings(models.Model):
    site_name = models.CharField(max_length=255, default="FlexDrive")
    default_seo_title = models.CharField(max_length=255, blank=True, null=True)
    default_seo_description = models.TextField(blank=True, null=True)
    default_seo_image = models.ImageField(upload_to="seo/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Site Settings"
        verbose_name_plural = "Site Settings"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def __str__(self):
        return "Site Settings"



class LaunchControl(models.Model):
    """Independent of cached public CMS settings; closed until explicitly opened."""

    id = models.PositiveSmallIntegerField(primary_key=True, default=1, editable=False)
    public_open = models.BooleanField(default=False)
    preview_version = models.PositiveIntegerField(default=1)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "საიტის საჯარო გახსნა"
        verbose_name_plural = "საიტის საჯარო გახსნა"
        constraints = [models.CheckConstraint(condition=models.Q(id=1), name="pages_launch_singleton")]

    def __str__(self):
        return "საიტის საჯარო გახსნა"


class ContactInquiryStatus(models.TextChoices):
    NEW = "new", "New"
    IN_PROGRESS = "in_progress", "In Progress"
    RESOLVED = "resolved", "Resolved"


class ContactInquiry(models.Model):
    full_name = models.CharField(max_length=255)
    phone = models.CharField(max_length=64)
    email = models.EmailField()
    topic_slug = models.SlugField(max_length=255)
    topic_label = models.CharField(max_length=255)
    order_number = models.CharField(max_length=120, blank=True)
    message = models.TextField()
    status = models.CharField(
        max_length=20,
        choices=ContactInquiryStatus.choices,
        default=ContactInquiryStatus.NEW,
        db_index=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-created_at", "-id")

    def __str__(self):
        return f"{self.topic_label} - {self.full_name}"


class ComponentType(models.Model):
    name = models.CharField(max_length=255, unique=True)

    def __str__(self):
        return self.name


class Content(models.Model):
    name = models.CharField(max_length=255, unique=True)

    def __str__(self):
        return self.name


class ContentItem(WebPImageMixin,models.Model):
    home_translations = models.JSONField("მთავარი გვერდის თარგმანები", default=dict, blank=True,
                                         validators=[validate_home_translations])
    content = models.ForeignKey(Content, related_name='items', on_delete=models.CASCADE)
    title = models.CharField(max_length=255, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    editor = RichTextField(blank=True, null=True)
    slug = models.SlugField(max_length=255, unique=False, blank=True, null=True)
    singlePageRoute = models.ForeignKey(
        'Page',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="აირჩიე გვერდი, რომლის ქვეშაც უნდა ჩაჯდეს single view URL."
    )
    content_type = models.CharField(max_length=50, blank=True, null=True)
    position = models.PositiveIntegerField(default=0, db_index=True)
    icon_svg = models.TextField(blank=True, null=True)
    catalog_category = models.ForeignKey(
        "catalog.Category",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="page_content_items",
    )
    created_at = models.DateField(auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(
                fields=["content", "position"],
                name="pages_ci_content_pos_idx",
            ),
            models.Index(
                fields=["content", "content_type", "slug"],
                name="pages_ci_content_type_slug_idx",
            ),
        ]



    def __str__(self):
        return self.title or f"Item of {self.content.name}"

    @property
    def effective_updated_at(self):
        """Include article text and metadata edits in the public modification date."""
        try:
            blog_post = self.blog_post
        except BlogPost.DoesNotExist:
            return self.updated_at

        updates = [value for value in (self.updated_at, blog_post.updated_at) if value is not None]
        return max(updates) if updates else blog_post.published_at


class BlogStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    PUBLISHED = "published", "Published"


class VehicleMakePage(TranslatedListingSEO):
    """Editorial page attached to a real catalog make and an existing CMS card."""

    content_item = models.OneToOneField(
        ContentItem, on_delete=models.CASCADE, related_name="vehicle_make_page",
        limit_choices_to={"content__name": "vehicle_brand_cards"},
    )
    vehicle_make = models.OneToOneField(
        "catalog.VehicleMake", on_delete=models.PROTECT, related_name="landing_page",
    )
    route_page = models.ForeignKey(Page, on_delete=models.PROTECT, related_name="vehicle_make_pages")
    is_published = models.BooleanField(default=False)
    seo_title = models.CharField(max_length=255, blank=True)
    seo_description = models.TextField(blank=True)
    seo_noindex = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("vehicle_make__sort_order", "vehicle_make__name")

    def clean(self):
        super().clean()
        if self.content_item_id and self.vehicle_make_id:
            if self.content_item.content.name != "vehicle_brand_cards":
                raise ValidationError({"content_item": "აირჩიეთ მარკების სექციის ქარდი."})
            if self.content_item.slug != self.vehicle_make.slug:
                raise ValidationError({"content_item": "ქარდი და კატალოგის მარკა უნდა ემთხვეოდეს."})

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.vehicle_make} — {'Published' if self.is_published else 'Draft'}"


class VehicleModelPage(models.Model):
    """A normal CMS page using the shared catalog for one real vehicle model."""

    page = models.OneToOneField(Page, on_delete=models.CASCADE, related_name="vehicle_model_page")
    vehicle_model = models.OneToOneField(
        "catalog.VehicleModel", on_delete=models.PROTECT, related_name="catalog_page",
    )
    is_published = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return str(self.vehicle_model)


class VehicleModelImage(models.Model):
    """Optional editorial photo; supplier catalog imports never replace it."""

    vehicle_model = models.OneToOneField(
        "catalog.VehicleModel", on_delete=models.CASCADE, related_name="page_image",
    )
    image = models.ImageField("მოდელის ფოტო", upload_to="vehicles/models/", blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("vehicle_model__make__name", "vehicle_model__name")

    def save(self, *args, **kwargs):
        if self.image and not self.image._committed:
            from uuid import uuid4
            from django.core.files.base import ContentFile
            content = build_resized_webp_content(self.image, max_size=(960, 640), quality=85)
            self.image.save(f"{uuid4().hex}.webp", ContentFile(content), save=False)
        return super().save(*args, **kwargs)

    def __str__(self):
        return str(self.vehicle_model)


class VehicleModelPeriod(models.Model):
    """Retired local period metadata; retained to preserve applied migration/data/photos."""
    vehicle_model = models.ForeignKey("catalog.VehicleModel", on_delete=models.CASCADE, related_name="page_periods")
    year_from = models.PositiveSmallIntegerField()
    year_to = models.PositiveSmallIntegerField(blank=True, null=True, help_text="ცარიელი — მიმდინარე პერიოდი")
    image = models.ImageField("პერიოდის ფოტო", upload_to="vehicles/periods/", blank=True)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)
    reference_url = models.URLField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("sort_order", "vehicle_model__name", "year_from", "id")
        constraints = [models.CheckConstraint(
            condition=models.Q(year_from__gte=1900, year_from__lte=2100) & (
                models.Q(year_to__isnull=True) | models.Q(year_to__gte=models.F("year_from"), year_to__lte=2100)
            ), name="pages_vehicle_period_years_valid",
        )]

    def clean(self):
        super().clean()
        if not isinstance(self.year_from, int) or not 1900 <= self.year_from <= 2100 or (self.year_to is not None and (not isinstance(self.year_to, int) or not self.year_from <= self.year_to <= 2100)):
            raise ValidationError({"year_to": "შეიყვანეთ სწორი წლების დიაპაზონი (1900–2100)."})
        if self.is_active and self.vehicle_model_id:
            overlap = type(self).objects.filter(vehicle_model_id=self.vehicle_model_id, is_active=True,
                year_from__lte=self.year_to or 2100).filter(
                models.Q(year_to__isnull=True) | models.Q(year_to__gte=self.year_from)
            ).exclude(pk=self.pk)
            if overlap.exists():
                raise ValidationError({"year_from": "ამ მოდელისთვის აქტიური პერიოდების წლები ერთმანეთს არ უნდა ემთხვეოდეს."})

    @transaction.atomic
    def save(self, *args, **kwargs):
        from catalog.models import VehicleModel
        VehicleModel.objects.select_for_update().get(pk=self.vehicle_model_id)
        self.full_clean()
        if self.image and not self.image._committed:
            from uuid import uuid4
            from django.core.files.base import ContentFile
            content = build_resized_webp_content(self.image, max_size=(960, 640), quality=85)
            self.image.save(f"{uuid4().hex}.webp", ContentFile(content), save=False)
        return super().save(*args, **kwargs)

    @property
    def year_label(self):
        return (str(self.year_from) if self.year_to == self.year_from
                else f"{self.year_from}–{self.year_to or ''}")

    def __str__(self):
        return f"{self.vehicle_model} {self.year_label}"


class BlogPost(models.Model):
    TEASER_VARIANT_SPECS = {
        "teaser_image_desktop": ((1280, 960), "teaser-desktop"),
        "teaser_image_tablet": ((960, 720), "teaser-tablet"),
        "teaser_image_mobile": ((640, 640), "teaser-mobile"),
    }
    COVER_VARIANT_SPECS = {
        "cover_image_desktop": ((1600, 1200), "cover-desktop"),
        "cover_image_tablet": ((1200, 900), "cover-tablet"),
        "cover_image_mobile": ((800, 800), "cover-mobile"),
    }

    content_item = models.OneToOneField(
        "ContentItem",
        on_delete=models.CASCADE,
        related_name="blog_post",
        limit_choices_to={"content__name": "bloglist"},
    )
    excerpt = models.CharField(max_length=320, blank=True)
    seo_title = models.CharField(max_length=255, blank=True, null=True)
    seo_description = models.TextField(blank=True, null=True)
    seo_image = models.ImageField(upload_to="seo/", blank=True, null=True)
    seo_noindex = models.BooleanField(default=False)
    seo_canonical_url = models.CharField(max_length=500, blank=True, null=True)
    read_time_minutes = models.PositiveSmallIntegerField(default=1)
    author_name = models.CharField(max_length=120, blank=True)
    author_role = models.CharField(max_length=120, blank=True)
    category = models.CharField(max_length=120, blank=True)
    tags = models.CharField(
        max_length=255,
        blank=True,
        help_text="Comma-separated tags. Example: safety, maintenance, tips",
    )
    teaser_image_original = models.ImageField(upload_to="blog_posts/teasers/", blank=True, null=True)
    teaser_image_desktop = models.ImageField(upload_to="blog_posts/teasers/", blank=True, null=True)
    teaser_image_tablet = models.ImageField(upload_to="blog_posts/teasers/", blank=True, null=True)
    teaser_image_mobile = models.ImageField(upload_to="blog_posts/teasers/", blank=True, null=True)
    cover_image_original = models.ImageField(upload_to="blog_posts/covers/", blank=True, null=True)
    cover_image_desktop = models.ImageField(upload_to="blog_posts/covers/", blank=True, null=True)
    cover_image_tablet = models.ImageField(upload_to="blog_posts/covers/", blank=True, null=True)
    cover_image_mobile = models.ImageField(upload_to="blog_posts/covers/", blank=True, null=True)
    status = models.CharField(
        max_length=12,
        choices=BlogStatus.choices,
        default=BlogStatus.DRAFT,
        db_index=True,
    )
    published_at = models.DateTimeField(null=True, blank=True, db_index=True)
    is_featured = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-published_at", "-id")
        indexes = [
            models.Index(fields=["status", "published_at"]),
            models.Index(fields=["is_featured", "published_at"]),
        ]

    def clean(self):
        if self.status == BlogStatus.PUBLISHED and not self.published_at:
            raise ValidationError({"published_at": "Published posts must have published_at date."})

        if self.content_item_id:
            content_name = (self.content_item.content.name or "").lower()
            if content_name != "bloglist":
                raise ValidationError({"content_item": "Only bloglist ContentItem can be linked to BlogPost."})

    def save(self, *args, **kwargs):
        tracked_fields = {
            "teaser_image_original",
            "teaser_image_desktop",
            "teaser_image_tablet",
            "teaser_image_mobile",
            "cover_image_original",
            "cover_image_desktop",
            "cover_image_tablet",
            "cover_image_mobile",
        }
        update_fields = kwargs.get("update_fields")
        update_field_set = set(update_fields) if update_fields is not None else None

        teaser_original_changed = self._did_original_change(
            "teaser_image_original",
            update_field_set,
        )
        cover_original_changed = self._did_original_change(
            "cover_image_original",
            update_field_set,
        )
        teaser_variants_missing = any(
            not getattr(self, field_name) for field_name in self.TEASER_VARIANT_SPECS
        )
        cover_variants_missing = any(
            not getattr(self, field_name) for field_name in self.COVER_VARIANT_SPECS
        )

        super().save(*args, **kwargs)

        if update_field_set is not None and tracked_fields.isdisjoint(update_field_set):
            return

        generated_fields = []
        if self.teaser_image_original and (teaser_original_changed or teaser_variants_missing):
            generated_fields.extend(
                self._generate_variants_from_original(
                    "teaser_image_original",
                    self.TEASER_VARIANT_SPECS,
                )
            )
        if self.cover_image_original and (cover_original_changed or cover_variants_missing):
            generated_fields.extend(
                self._generate_variants_from_original(
                    "cover_image_original",
                    self.COVER_VARIANT_SPECS,
                )
            )

        converted_fields = []
        if not self.teaser_image_original:
            converted_fields.extend(
                self._convert_variants_to_webp(self.TEASER_VARIANT_SPECS.keys())
            )
        if not self.cover_image_original:
            converted_fields.extend(
                self._convert_variants_to_webp(self.COVER_VARIANT_SPECS.keys())
            )

        updated_fields = sorted(set(generated_fields + converted_fields))
        if updated_fields:
            super().save(update_fields=build_conversion_update_fields(self, updated_fields))

    def _did_original_change(self, field_name, update_field_set):
        if self.pk and (update_field_set is None or field_name in update_field_set):
            previous_original_name = (
                type(self)
                .objects.filter(pk=self.pk)
                .values_list(field_name, flat=True)
                .first()
            )
            return str(previous_original_name or "") != str(
                getattr(getattr(self, field_name), "name", "") or ""
            )

        return bool(getattr(self, field_name))

    def _generate_variants_from_original(self, source_field_name, variant_specs):
        source_image_field = getattr(self, source_field_name)
        source_name = str(source_image_field.name or "")
        generated_fields = []

        for field_name, (max_size, suffix) in variant_specs.items():
            content = build_resized_webp_content(
                source_image_field,
                max_size=max_size,
                quality=85,
            )
            target_field = getattr(self, field_name)
            if save_generated_webp_to_field(
                target_field,
                source_name,
                content,
                suffix=suffix,
            ):
                generated_fields.append(field_name)

        return generated_fields

    def _convert_variants_to_webp(self, field_names):
        converted_fields = []
        for field_name in field_names:
            image_field = getattr(self, field_name)
            if convert_image_field_to_webp(image_field, quality=85):
                converted_fields.append(field_name)

        return converted_fields

    def _fallback_image(self, *images):
        for image in images:
            if image:
                return image
        return None

    @property
    def teaser_desktop_image(self):
        return self._fallback_image(
            self.teaser_image_desktop,
            self.teaser_image_tablet,
            self.teaser_image_mobile,
            self.content_item.image_desktop,
            self.content_item.image_tablet,
            self.content_item.image_mobile,
        )

    @property
    def teaser_tablet_image(self):
        return self._fallback_image(
            self.teaser_image_tablet,
            self.teaser_image_desktop,
            self.teaser_image_mobile,
            self.content_item.image_tablet,
            self.content_item.image_desktop,
            self.content_item.image_mobile,
        )

    @property
    def teaser_mobile_image(self):
        return self._fallback_image(
            self.teaser_image_mobile,
            self.teaser_image_tablet,
            self.teaser_image_desktop,
            self.content_item.image_mobile,
            self.content_item.image_tablet,
            self.content_item.image_desktop,
        )

    @property
    def cover_desktop_image(self):
        return self._fallback_image(
            self.cover_image_desktop,
            self.cover_image_tablet,
            self.cover_image_mobile,
            self.teaser_desktop_image,
            self.teaser_tablet_image,
            self.teaser_mobile_image,
        )

    @property
    def cover_tablet_image(self):
        return self._fallback_image(
            self.cover_image_tablet,
            self.cover_image_desktop,
            self.cover_image_mobile,
            self.teaser_tablet_image,
            self.teaser_desktop_image,
            self.teaser_mobile_image,
        )

    @property
    def cover_mobile_image(self):
        return self._fallback_image(
            self.cover_image_mobile,
            self.cover_image_tablet,
            self.cover_image_desktop,
            self.teaser_mobile_image,
            self.teaser_tablet_image,
            self.teaser_desktop_image,
        )

    def __str__(self):
        return self.content_item.title or f"Blog post #{self.pk}"


class Component(WebPImageMixin,models.Model):
    home_translations = models.JSONField("მთავარი გვერდის თარგმანები", default=dict, blank=True,
                                         validators=[validate_home_translations])
    page = models.ForeignKey(Page, related_name='components', on_delete=models.CASCADE)
    component_type = models.ForeignKey(ComponentType, on_delete=models.PROTECT)
    content = models.ForeignKey(Content, null=True, blank=True,  related_name="components", on_delete=models.SET_NULL)

    position = models.PositiveIntegerField(default=0, db_index=True)
    title = models.CharField(max_length=255, blank=True, null=True)
    subtitle = models.CharField(max_length=255, blank=True, null=True)
    button_text = models.CharField(max_length=255, blank=True, null=True)
    hero_translations = models.JSONField(default=dict, blank=True, editable=False)
    
    enabled = models.BooleanField(default=True)
    created_at = models.DateField(auto_now_add=True, blank=True, null=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(
                fields=["page", "enabled", "position"],
                name="pages_comp_page_en_pos_idx",
            ),
        ]

    def __str__(self):
        return f"{self.component_type.name} - {self.title or 'No Title'}"


class HeroSlide(WebPImageMixin, models.Model):
    """Additional banners; the Component remains the unchanged first hero slide."""

    component = models.ForeignKey(Component, on_delete=models.CASCADE, related_name="hero_slides")
    title = models.CharField("სათაური", max_length=255)
    subtitle = models.CharField("აღწერა", max_length=255, blank=True)
    button_text = models.CharField("ღილაკის ტექსტი", max_length=100, default="მოძებნე ნაწილი")
    hero_translations = models.JSONField(default=dict, blank=True, editable=False)
    button_url = models.CharField("ღილაკის ბმული", max_length=500, default="/catalog",
                                  help_text="საიტის შიდა ბმული, მაგალითად /catalog")
    position = models.PositiveIntegerField("რიგითობა", default=0)
    enabled = models.BooleanField("ჩართულია", default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("position", "id")
        verbose_name = "დამატებითი hero სლაიდი"
        verbose_name_plural = "დამატებითი hero სლაიდები"

    def get_upload_path(self, field_name):
        return "hero_slides/"

    def clean(self):
        super().clean()
        from .hero import is_internal_hero_url
        if self.component_id and self.component.component_type.name != "HeroSection":
            raise ValidationError({"component": "სლაიდი მხოლოდ HeroSection კომპონენტს ეკუთვნის."})
        if not is_internal_hero_url(self.button_url):
            raise ValidationError({"button_url": "მიუთითეთ საიტის შიდა ბმული, მაგალითად /catalog."})
        if self.enabled and not any((self.image_mobile, self.image_tablet, self.image_desktop)):
            raise ValidationError("ჩართული სლაიდისთვის ატვირთეთ მინიმუმ ერთი სურათი.")

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        return self.title
