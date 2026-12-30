import json

from django import forms
from django.contrib import admin
from django.db import models
from .models import (
    Page,
    ComponentType,
    Component,
    HeroSlide,
    Content,
    ContentItem,
    BlogPost,
    FooterSettings,
    ContactInquiry,
    SiteSettings,
    VehicleMakePage,
    VehicleModelPage,
    VehicleModelImage,
)
from .svg_safety import sanitize_editor_html, sanitize_svg_markup
from .hero_admin import HeroTranslationForm, hero_translation_fields
from . import launch_admin  # noqa: F401 -- registers the private launch control.


class HomeTranslationWidget(forms.Textarea):
    def format_value(self, value):
        if not value:
            return value
        try:
            return json.dumps(json.loads(value), ensure_ascii=False, indent=2)
        except (TypeError, ValueError):
            return value


HOME_TRANSLATION_FIELDS = {
    models.JSONField: {
        "widget": HomeTranslationWidget(attrs={"rows": 14, "spellcheck": "false"}),
        "help_text": "en — ინგლისური, ru — რუსული. შეცვალეთ შესაბამისი ენის ტექსტი. "
                     "თუ ველის თარგმანი მითითებული არ არის, გამოჩნდება ქართული ტექსტი.",
    },
}


@admin.register(VehicleModelPage)
class VehicleModelPageAdmin(admin.ModelAdmin):
    list_display = ("vehicle_model", "page", "is_published")
    list_select_related = ("vehicle_model__make", "page")
    list_filter = ("vehicle_model__make", "is_published")
    autocomplete_fields = ("vehicle_model",)
    readonly_fields = ("updated_at",)


@admin.register(VehicleModelImage)
class VehicleModelImageAdmin(admin.ModelAdmin):
    list_display = ("vehicle_model", "updated_at")
    list_select_related = ("vehicle_model__make",)
    search_fields = ("vehicle_model__name", "vehicle_model__make__name")
    autocomplete_fields = ("vehicle_model",)
    readonly_fields = ("updated_at",)
    fields = ("vehicle_model", "image", "updated_at")


class VehicleModelImageInline(admin.StackedInline):
    model = VehicleModelImage
    extra = 1
    max_num = 1
    fields = ("image",)
    verbose_name = "მოდელის ფოტო"
    verbose_name_plural = "მოდელის ფოტო"


@admin.register(VehicleMakePage)
class VehicleMakePageAdmin(admin.ModelAdmin):
    list_display = ("vehicle_make", "content_item", "route_page", "is_published", "seo_noindex")
    list_filter = ("is_published", "seo_noindex")
    list_select_related = ("vehicle_make", "content_item", "route_page")
    search_fields = ("vehicle_make__name", "content_item__title")
    autocomplete_fields = ("content_item", "vehicle_make")
    readonly_fields = ("updated_at",)
    fields = (
        "content_item", "vehicle_make", "route_page", "is_published",
        "seo_title", "seo_description", "seo_title_en", "seo_description_en",
        "seo_title_ru", "seo_description_ru", "seo_noindex", "updated_at",
    )

class ComponentInline(admin.TabularInline):
    model = Component
    extra = 1
    fields = ("position", "component_type", "title", "subtitle", "button_text", "content", "enabled")
    ordering = ("position", "id")
    show_change_link = True


@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'slug',
        'show_in_menu',
        'show_in_footer',
        'footer_group',
        'order',
        'footer_order',
        'parent',
        'url',
        'seo_noindex',
    )
    list_editable = (
        'show_in_menu',
        'show_in_footer',
        'footer_group',
        'order',
        'footer_order',
        'parent',
        'url',
        'seo_noindex',
    )
    list_select_related = ("parent",)
    prepopulated_fields = {"slug": ("name",)}
    fields = (
        'name',
        'slug',
        'show_in_menu',
        'menu_name_en',
        'menu_name_ru',
        'show_in_footer',
        'footer_group',
        'footer_order',
        'footer_label',
        'order',
        'parent',
        'url',
        'seo_title',
        'seo_description',
        'seo_title_en', 'seo_description_en',
        'seo_title_ru', 'seo_description_ru',
        'seo_image',
        'seo_noindex',
        'seo_canonical_url',
    )
    inlines = [ComponentInline]


@admin.register(ComponentType)
class ComponentTypeAdmin(admin.ModelAdmin):
    list_display = ('name',)


@admin.register(FooterSettings)
class FooterSettingsAdmin(admin.ModelAdmin):
    formfield_overrides = HOME_TRANSLATION_FIELDS
    fieldsets = (
        (
            "Brand",
            {
                "fields": (
                    "brand_name",
                    "brand_description",
                    "trust_item_1",
                    "trust_item_2",
                    "trust_item_3",
                )
            },
        ),
        (
            "Contact",
            {
                "fields": (
                    "phone",
                    "email",
                    "working_hours",
                    "city",
                )
            },
        ),
        (
            "Socials & Legal",
            {
                "fields": (
                    "instagram_url",
                    "facebook_url",
                    "linkedin_url",
                    "tiktok_url",
                    "copyright_text",
                )
            },
        ),
        ("ქართული გვერდის ინგლისური და რუსული ვერსიები", {"fields": ("home_translations",)}),
    )

    def has_add_permission(self, request):
        if FooterSettings.objects.exists():
            return False
        return super().has_add_permission(request)

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        (
            "Global SEO",
            {
                "fields": (
                    "site_name",
                    "default_seo_title",
                    "default_seo_description",
                    "default_seo_image",
                )
            },
        ),
    )

    def has_add_permission(self, request):
        if SiteSettings.objects.exists():
            return False
        return super().has_add_permission(request)

    def has_delete_permission(self, request, obj=None):
        return False



@admin.register(ContactInquiry)
class ContactInquiryAdmin(admin.ModelAdmin):
    list_display = (
        "full_name",
        "email",
        "phone",
        "topic_label",
        "status",
        "order_number",
        "created_at",
    )
    list_filter = ("status", "topic_slug", "created_at")
    search_fields = (
        "full_name",
        "email",
        "phone",
        "topic_label",
        "order_number",
        "message",
    )
    ordering = ("-created_at", "-id")
    list_editable = ("status",)
    readonly_fields = (
        "full_name",
        "phone",
        "email",
        "topic_slug",
        "topic_label",
        "order_number",
        "message",
        "created_at",
        "updated_at",
    )
    fields = (
        "status",
        "topic_label",
        "topic_slug",
        "full_name",
        "phone",
        "email",
        "order_number",
        "message",
        "created_at",
        "updated_at",
    )


class HeroSlideInline(admin.StackedInline):
    model = HeroSlide
    form = HeroTranslationForm
    extra = 0
    ordering = ("position", "id")
    fieldsets = (
        (None, {"fields": ("enabled", "position", "title", "subtitle", "button_text", "button_url",
                           "image_mobile", "image_tablet", "image_desktop")}),
        ("Русский", {"fields": hero_translation_fields("ru"), "classes": ("collapse",)}),
        ("English", {"fields": hero_translation_fields("en"), "classes": ("collapse",)}),
    )


@admin.register(Component)
class ComponentAdmin(admin.ModelAdmin):
    formfield_overrides = HOME_TRANSLATION_FIELDS
    list_display = ('page', 'position', 'component_type', 'title', 'content', 'enabled')
    list_select_related = ("page", "component_type", "content")
    list_filter = ('page', 'component_type', 'enabled')
    search_fields = ('title', 'component_type__name', 'content__name', 'page__name')
    ordering = ('page', 'position', 'id')
    list_editable = ('position', 'enabled')
    inlines = [HeroSlideInline]

    def get_form(self, request, obj=None, change=False, **kwargs):
        if obj and obj.component_type.name == "HeroSection":
            kwargs.setdefault("form", HeroTranslationForm)
        return super().get_form(request, obj, change, **kwargs)

    def get_fieldsets(self, request, obj=None):
        if not obj or obj.component_type.name != "HeroSection":
            return super().get_fieldsets(request, obj)
        fields = super().get_form(request, obj, fields=None).base_fields
        return (
            (None, {"fields": tuple(field for field in fields if field != "home_translations")}),
            ("Русский", {"fields": hero_translation_fields("ru")}),
            ("English", {"fields": hero_translation_fields("en")}),
        )

    def get_inlines(self, request, obj=None):
        if obj and obj.component_type.name == "HeroSection":
            return self.inlines
        return []


class ContentItemAdminForm(forms.ModelForm):
    def clean_icon_svg(self):
        value = self.cleaned_data.get("icon_svg")
        if not value:
            return value
        sanitized = sanitize_svg_markup(value)
        if not sanitized:
            raise forms.ValidationError(
                "SVG markup is invalid or contains no supported SVG elements."
            )
        return sanitized

    def clean_editor(self):
        value = self.cleaned_data.get("editor")
        return sanitize_editor_html(value) if value else value

    class Meta:
        model = ContentItem
        fields = "__all__"
        widgets = {
            "icon_svg": forms.Textarea(
                attrs={"rows": 8, "style": "width: 48rem; font-family: monospace;"}
            ),
        }


class ContentItemInline(admin.TabularInline):
    model = ContentItem
    form = ContentItemAdminForm
    extra = 1
    fields = ("title", "content_type", "catalog_category", "position", "singlePageRoute")
    ordering = ("position", "id")
    show_change_link = True

    base_fields = (
        "title",
        "description",
        "content_type",
        "position",
        "singlePageRoute",
    )
    category_fields = (
        "title",
        "content_type",
        "catalog_category",
        "position",
        "singlePageRoute",
    )
    image_fields = (
        "image_desktop",
        "image_tablet",
        "image_mobile",
    )
    vehicle_brand_fields = (
        "title",
        "description",
        "slug",
        "content_type",
        "icon_svg",
        "position",
    )

    def get_fields(self, request, obj=None):
        content_name = (getattr(obj, "name", "") or "").lower()
        if content_name == "faq_questions":
            return ("title", "description", "position")
        if content_name == "value_proposition_cards":
            return self.base_fields + self.image_fields
        if content_name == "vehicle_brand_cards":
            return self.vehicle_brand_fields
        return self.category_fields


@admin.register(Content)
class ContentAdmin(admin.ModelAdmin):
    list_display = ('name',)
    inlines = [ContentItemInline]


class BlogPostInline(admin.StackedInline):
    model = BlogPost
    extra = 0
    can_delete = False
    fields = (
        "excerpt",
        "seo_title",
        "seo_description",
        "seo_image",
        "seo_noindex",
        "seo_canonical_url",
        "read_time_minutes",
        "author_name",
        "author_role",
        "category",
        "tags",
        "teaser_image_original",
        "teaser_image_desktop",
        "teaser_image_tablet",
        "teaser_image_mobile",
        "cover_image_original",
        "cover_image_desktop",
        "cover_image_tablet",
        "cover_image_mobile",
        "status",
        "published_at",
        "is_featured",
    )


@admin.register(ContentItem)
class ContentItemAdmin(admin.ModelAdmin):
    formfield_overrides = HOME_TRANSLATION_FIELDS
    form = ContentItemAdminForm
    inlines = [BlogPostInline]
    list_display = ("content", "title", "content_type", "catalog_category", "position", "singlePageRoute")
    list_select_related = ("content", "catalog_category", "singlePageRoute")
    list_filter = ("content", "content_type", "catalog_category")
    search_fields = ("title", "description", "content_type")
    ordering = ("content", "position", "id")
    list_editable = ("position",)
    base_fields = (
        "content",
        "title",
        "description",
        "home_translations",
        "content_type",
        "position",
        "icon_svg",
        "catalog_category",
        "singlePageRoute",
        "slug",
        "editor",
    )
    image_fields = (
        "image_desktop",
        "image_tablet",
        "image_mobile",
    )

    def get_inline_instances(self, request, obj=None):
        if obj and obj.content and (obj.content.name or "").lower() == "bloglist":
            return super().get_inline_instances(request, obj)
        return []

    def get_fields(self, request, obj=None):
        if obj and obj.content and (obj.content.name or "").lower() == "faq_questions":
            return ("content", "title", "description", "home_translations", "position")
        if obj and obj.content and (obj.content.name or "").lower() == "bloglist":
            return self.base_fields
        return self.base_fields + self.image_fields


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = (
        "content_item",
        "status",
        "published_at",
        "is_featured",
        "category",
        "read_time_minutes",
    )
    list_select_related = ("content_item", "content_item__content")
    list_filter = ("status", "is_featured", "category")
    search_fields = (
        "content_item__title",
        "excerpt",
        "author_name",
        "category",
        "tags",
    )
    autocomplete_fields = ("content_item",)
    fields = (
        "content_item",
        "excerpt",
        "read_time_minutes",
        "author_name",
        "author_role",
        "category",
        "tags",
        "teaser_image_original",
        "teaser_image_desktop",
        "teaser_image_tablet",
        "teaser_image_mobile",
        "cover_image_original",
        "cover_image_desktop",
        "cover_image_tablet",
        "cover_image_mobile",
        "status",
        "published_at",
        "is_featured",
    )
