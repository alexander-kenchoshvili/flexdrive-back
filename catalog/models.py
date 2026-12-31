import os
import re
import uuid
from decimal import Decimal, ROUND_HALF_UP
from urllib.parse import urlsplit, urlunsplit

from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.contrib.postgres.indexes import GinIndex, OpClass
from django.db import models, transaction
from django.db.models import F, Q
from django.db.models.functions import Upper
from django.utils import timezone
from PIL import Image, ImageOps

from .localization import validate_catalog_translations
from common.listing_seo import TranslatedListingSEO

from common.image_processing import (
    build_contained_webp_content,
    build_conversion_update_fields,
    build_resized_webp_content,
    convert_image_field_to_webp,
    detect_content_crop_box,
    save_generated_webp_to_field,
)


def product_image_upload_to(instance, filename):
    ext = os.path.splitext(filename)[1].lower() or ".jpg"
    product_id = instance.product_id or "unsaved"
    return f"catalog/products/{product_id}/images/{uuid.uuid4().hex}{ext}"


def category_image_upload_to(instance, filename):
    ext = os.path.splitext(filename)[1].lower() or ".jpg"
    category_id = instance.pk or instance.slug or "unsaved"
    return f"catalog/categories/{category_id}/images/{uuid.uuid4().hex}{ext}"


CUSTOMER_STOCK_RESERVE_QTY = 5


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class SkuSequence(models.Model):
    code = models.CharField(max_length=2, primary_key=True, validators=[RegexValidator(r"\A[0-9]{2}\Z")])
    last_number = models.PositiveIntegerField(default=0, editable=False)

    def __str__(self):
        return self.code


class Category(TimeStampedModel, TranslatedListingSEO):
    catalog_subtitle = models.TextField("კატეგორიის ხილული აღწერა", null=True, blank=True)
    catalog_translations = models.JSONField("კატეგორიის თარგმანები", blank=True, default=dict,
                                            validators=[validate_catalog_translations])
    sku_sequence = models.OneToOneField(
        SkuSequence, on_delete=models.PROTECT, null=True, blank=True,
        verbose_name="FlexDrive SKU ჯგუფი",
        help_text="ქვეკატეგორია ავტომატურად იყენებს მთავარი კატეგორიის ჯგუფს.",
    )
    STANDARDIZED_VARIANT_SPECS = {
        "image_desktop": ((1440, 1440), "desktop"),
        "image_tablet": ((1080, 1080), "tablet"),
        "image_mobile": ((720, 720), "mobile"),
    }

    name = models.CharField(max_length=255)
    slug = models.SlugField(max_length=255, unique=True)
    image_original = models.ImageField(
        upload_to=category_image_upload_to,
        blank=True,
        null=True,
    )
    image_desktop = models.ImageField(
        upload_to=category_image_upload_to,
        blank=True,
        null=True,
    )
    image_tablet = models.ImageField(
        upload_to=category_image_upload_to,
        blank=True,
        null=True,
    )
    image_mobile = models.ImageField(
        upload_to=category_image_upload_to,
        blank=True,
        null=True,
    )
    image_alt_text = models.CharField(max_length=255, blank=True)
    seo_title = models.CharField(max_length=255, blank=True, null=True)
    seo_description = models.TextField(blank=True, null=True)
    seo_image = models.ImageField(upload_to="seo/", blank=True, null=True)
    seo_noindex = models.BooleanField(default=False)
    seo_canonical_url = models.CharField(max_length=500, blank=True, null=True)
    parent = models.ForeignKey(
        "self",
        related_name="children",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    sort_order = models.PositiveIntegerField(default=0)
    markup_percent = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[
            MinValueValidator(Decimal("0.00")),
            MaxValueValidator(Decimal("1000.00")),
        ],
        help_text="Default markup percentage used to calculate customer prices for products in this category.",
    )
    default_shipping_weight_kg = models.DecimalField(
        max_digits=8,
        decimal_places=3,
        blank=True,
        null=True,
        validators=[MinValueValidator(Decimal("0.001"))],
        help_text="Default packaged product weight in kilograms for EasyWay quotes.",
    )
    default_shipping_length_cm = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        blank=True,
        null=True,
        validators=[MinValueValidator(Decimal("0.01"))],
        help_text="Default packaged product length in centimeters for EasyWay quotes.",
    )
    default_shipping_width_cm = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        blank=True,
        null=True,
        validators=[MinValueValidator(Decimal("0.01"))],
        help_text="Default packaged product width in centimeters for EasyWay quotes.",
    )
    default_shipping_height_cm = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        blank=True,
        null=True,
        validators=[MinValueValidator(Decimal("0.01"))],
        help_text="Default packaged product height in centimeters for EasyWay quotes.",
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ("sort_order", "name")
        constraints = [
            models.CheckConstraint(
                condition=Q(
                    markup_percent__gte=Decimal("0.00"),
                    markup_percent__lte=Decimal("1000.00"),
                ),
                name="catalog_category_markup_range",
            ),
        ]
        indexes = [
            models.Index(fields=["is_active", "sort_order"]),
        ]

    def clean(self):
        if self.pk and self.parent_id == self.pk:
            raise ValidationError({"parent": "Category cannot be parent of itself."})
        seen = {self.pk} if self.pk else set()
        current = self.parent
        while current is not None:
            if current.pk in seen:
                raise ValidationError({"parent": "Category hierarchy cannot contain cycles."})
            seen.add(current.pk)
            current = current.parent

    def save(self, *args, **kwargs):
        self.clean()
        tracked_fields = {
            "image_original",
            "image_desktop",
            "image_tablet",
            "image_mobile",
        }
        update_fields = kwargs.get("update_fields")
        update_field_set = set(update_fields) if update_fields is not None else None
        original_changed = False

        if self.pk and (update_field_set is None or "image_original" in update_field_set):
            previous_original_name = (
                type(self)
                .objects.filter(pk=self.pk)
                .values_list("image_original", flat=True)
                .first()
            )
            original_changed = str(previous_original_name or "") != str(
                self.image_original.name or ""
            )
        elif self.image_original:
            original_changed = True

        variants_missing = any(
            not getattr(self, field_name)
            for field_name in self.STANDARDIZED_VARIANT_SPECS
        )

        super().save(*args, **kwargs)

        if update_field_set is not None and tracked_fields.isdisjoint(update_field_set):
            return

        if self.image_original and (original_changed or variants_missing):
            generated_fields = self._generate_variants_from_original()
            if generated_fields:
                super().save(
                    update_fields=build_conversion_update_fields(self, generated_fields)
                )
            return

        if self.image_original:
            return

        converted_fields = self._convert_variants_to_webp()
        if converted_fields:
            super().save(update_fields=build_conversion_update_fields(self, converted_fields))

    def _generate_variants_from_original(self):
        generated_fields = []
        source_name = str(self.image_original.name or "")

        for field_name, (size, suffix) in self.STANDARDIZED_VARIANT_SPECS.items():
            content = build_contained_webp_content(
                self.image_original,
                size=size,
                background_color=(255, 255, 255),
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

    def _convert_variants_to_webp(self):
        converted_fields = []
        for field_name in ("image_desktop", "image_tablet", "image_mobile"):
            image_field = getattr(self, field_name)
            if convert_image_field_to_webp(image_field, quality=85):
                converted_fields.append(field_name)

        return converted_fields

    def _fallback_image(self, *field_names):
        for field_name in field_names:
            image = getattr(self, field_name)
            if image:
                return image
        return None

    @property
    def desktop_image(self):
        return self._fallback_image("image_desktop", "image_tablet", "image_mobile")

    @property
    def tablet_image(self):
        return self._fallback_image("image_tablet", "image_desktop", "image_mobile")

    @property
    def mobile_image(self):
        return self._fallback_image("image_mobile", "image_tablet", "image_desktop")

    def __str__(self):
        return self.name


class Brand(TimeStampedModel):
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True)
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ("sort_order", "name")
        indexes = [
            models.Index(fields=["is_active", "sort_order"]),
        ]

    def __str__(self):
        return self.name


class VehicleMake(TimeStampedModel):
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True)
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ("sort_order", "name")
        indexes = [
            models.Index(fields=["is_active", "sort_order"]),
        ]

    def __str__(self):
        return self.name


class VehicleModel(TimeStampedModel):
    make = models.ForeignKey(
        VehicleMake,
        related_name="models",
        on_delete=models.PROTECT,
    )
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140)
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ("make__sort_order", "make__name", "sort_order", "name")
        constraints = [
            models.UniqueConstraint(
                fields=["make", "slug"],
                name="catalog_unique_vehicle_model_slug_per_make",
            ),
        ]
        indexes = [
            models.Index(fields=["make", "is_active", "sort_order"]),
        ]

    def __str__(self):
        return f"{self.make.name} {self.name}"


class VehicleEngine(TimeStampedModel):
    model = models.ForeignKey(
        VehicleModel,
        related_name="engines",
        on_delete=models.PROTECT,
    )
    name = models.CharField(max_length=140)
    slug = models.SlugField(max_length=160)
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = (
            "model__make__sort_order",
            "model__make__name",
            "model__sort_order",
            "model__name",
            "sort_order",
            "name",
        )
        constraints = [
            models.UniqueConstraint(
                fields=["model", "slug"],
                name="catalog_unique_vehicle_engine_slug_per_model",
            ),
        ]
        indexes = [
            models.Index(fields=["model", "is_active", "sort_order"]),
        ]

    def __str__(self):
        return f"{self.model} {self.name}"


class CollectionAlias(models.Model):
    """Former decoded /parts/ path and its original set of public SKUs."""
    path = models.CharField(max_length=512, primary_key=True)
    skus = models.JSONField()


class ProductStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    PUBLISHED = "published", "Published"
    ARCHIVED = "archived", "Archived"


class SupplierSyncReport(models.Model):
    class Status(models.TextChoices):
        SUCCESS = "success", "წარმატებული"
        FAILED = "failed", "შეცდომა"

    started_at = models.DateTimeField("დაწყება")
    finished_at = models.DateTimeField("დასრულება")
    status = models.CharField("შედეგი", max_length=16, choices=Status.choices, db_index=True)
    summary = models.TextField("შეჯამება")
    changes = models.JSONField(default=dict, editable=False)

    class Meta:
        ordering = ("-started_at", "-pk")
        verbose_name = "სინქრონიზაციის ანგარიში"
        verbose_name_plural = "სინქრონიზაციის ანგარიშები"

    def __str__(self):
        started_at = timezone.localtime(self.started_at)
        return f"Cross Motors — {self.get_status_display()} — {started_at:%Y-%m-%d %H:%M}"


class SupplierProductBlock(TimeStampedModel):
    source_name = models.CharField(max_length=120)
    supplier_sku = models.CharField(max_length=64)
    note = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ("source_name", "supplier_sku")
        constraints = [
            models.UniqueConstraint(
                fields=["source_name", "supplier_sku"],
                name="catalog_unique_supplier_product_block",
            ),
        ]

    def __str__(self):
        return f"{self.source_name}: {self.supplier_sku}"


class ProductPlacement(models.TextChoices):
    FRONT = "front", "Front"
    REAR = "rear", "Rear"
    UPPER = "upper", "Upper"
    LOWER = "lower", "Lower"
    INNER = "inner", "Inner"
    OUTER = "outer", "Outer"


class ProductSide(models.TextChoices):
    LEFT = "left", "Left"
    RIGHT = "right", "Right"
    BOTH = "both", "Both"
    CENTER = "center", "Center"


class ProductSupplierSource(models.TextChoices):
    MANUAL = "manual", "ხელით დამატებული"
    CROSS_MOTORS = "cross_motors", "Cross Motors"


def customer_available_stock_quantity(*, stock_qty, owned_stock_qty=0,
                                      supplier_source=ProductSupplierSource.MANUAL,
                                      crossmotors_safety_reserve_disabled=False):
    reserve = (0 if supplier_source == ProductSupplierSource.CROSS_MOTORS
               and crossmotors_safety_reserve_disabled else CUSTOMER_STOCK_RESERVE_QTY)
    return owned_stock_qty + max(stock_qty - reserve, 0)


def customer_in_stock_q():
    """SQL equivalent of customer_available_stock_quantity() > 0."""
    return (Q(owned_stock_qty__gt=0) | Q(stock_qty__gt=CUSTOMER_STOCK_RESERVE_QTY)
            | Q(supplier_source=ProductSupplierSource.CROSS_MOTORS,
                crossmotors_safety_reserve_disabled=True, stock_qty__gt=0))


class Product(TimeStampedModel):
    catalog_translations = models.JSONField("პროდუქტის თარგმანები", blank=True, default=dict,
                                            validators=[validate_catalog_translations])
    category = models.ForeignKey(
        Category,
        related_name="products",
        on_delete=models.PROTECT,
    )
    brand = models.ForeignKey(
        Brand,
        related_name="products",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    name = models.CharField(max_length=255)
    preserve_manual_name = models.BooleanField(
        "ხელით შეცვლილი დასახელება დაცულია",
        default=False,
        db_default=False,
        editable=False,
        help_text="ადმინისტრატორში სახელის შეცვლისას ავტომატურად ირთვება; იმპორტი ფასსა და მარაგს კვლავ აახლებს.",
    )
    slug = models.SlugField(max_length=255, unique=True)
    sku = models.CharField(max_length=64, unique=True)
    collection_namespace = models.CharField(max_length=255, blank=True, default="", db_default="", editable=False)
    internal_sku = models.CharField(
        "FlexDrive SKU", max_length=64, blank=True, null=True, unique=True,
        validators=[RegexValidator(r"\A[A-Z0-9][A-Z0-9._-]*\Z", "Use uppercase letters, digits, dots, underscores or hyphens.")],
        help_text="Customer-facing code. The existing SKU remains the supplier/integration identifier.",
    )
    manufacturer_part_number = models.CharField(max_length=120, blank=True)
    preserve_manual_oem = models.BooleanField(
        "ხელით შეცვლილი OEM დაცულია",
        default=False,
        db_default=False,
        editable=False,
        help_text="ადმინისტრატორში OEM-ის შეცვლისას ავტომატურად ირთვება; ფასი და მარაგი კვლავ განახლდება.",
    )
    seo_title = models.CharField(max_length=255, blank=True, null=True)
    seo_description = models.TextField(blank=True, null=True)
    seo_image = models.ImageField(upload_to="seo/", blank=True, null=True)
    seo_noindex = models.BooleanField(default=False)
    seo_canonical_url = models.CharField(max_length=500, blank=True, null=True)
    short_description = models.CharField(max_length=300, blank=True)
    description = models.TextField(blank=True)
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    supplier_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        validators=[MinValueValidator(Decimal("0.00"))],
        help_text="Private supplier cost. Supplier changes do not automatically change the customer price.",
    )
    supplier_price_review_pending = models.BooleanField(
        "მომწოდებლის ფასი გადასახედია",
        default=False,
        db_default=False,
        editable=False,
        db_index=True,
    )
    markup_percent_override = models.DecimalField(
        max_digits=14,
        decimal_places=10,
        default=Decimal("0.00"),
        blank=True,
        null=True,
        validators=[
            MinValueValidator(Decimal("0.00")),
            MaxValueValidator(Decimal("1000.00")),
        ],
        help_text="Individual product markup percentage. Empty means 0%; categories do not affect prices.",
    )
    old_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    shipping_weight_kg = models.DecimalField(
        max_digits=8,
        decimal_places=3,
        blank=True,
        null=True,
        validators=[MinValueValidator(Decimal("0.001"))],
        help_text="Optional packaged weight override in kilograms. Leave empty to use the category default.",
    )
    shipping_length_cm = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        blank=True,
        null=True,
        validators=[MinValueValidator(Decimal("0.01"))],
        help_text="Optional packaged length override in centimeters. Leave empty to use the category default.",
    )
    shipping_width_cm = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        blank=True,
        null=True,
        validators=[MinValueValidator(Decimal("0.01"))],
        help_text="Optional packaged width override in centimeters. Leave empty to use the category default.",
    )
    shipping_height_cm = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        blank=True,
        null=True,
        validators=[MinValueValidator(Decimal("0.01"))],
        help_text="Optional packaged height override in centimeters. Leave empty to use the category default.",
    )
    placement = models.CharField(
        max_length=20,
        choices=ProductPlacement.choices,
        blank=True,
    )
    side = models.CharField(
        max_length=20,
        choices=ProductSide.choices,
        blank=True,
    )
    stock_qty = models.PositiveIntegerField(default=0)
    owned_stock_qty = models.PositiveIntegerField(
        "FlexDrive-ის საკუთარი ნაშთი", default=0, db_default=0, editable=False,
    )
    supplier_source = models.CharField(
        "მომწოდებელი",
        max_length=32,
        choices=ProductSupplierSource.choices,
        default=ProductSupplierSource.MANUAL,
        db_index=True,
    )
    supplier_stock_qty = models.PositiveIntegerField(
        "Cross Motors-ის ბოლო ნაშთი",
        null=True,
        blank=True,
    )
    supplier_stock_synced_at = models.DateTimeField(
        "ბოლო სინქრონიზაცია",
        null=True,
        blank=True,
    )
    crossmotors_safety_reserve_disabled = models.BooleanField(
        "Cross Motors-ის −5 შეზღუდვის გამორთვა", default=False, db_default=False,
        help_text=(
            "მოქმედებს მხოლოდ ამ Cross Motors-ის პროდუქტზე. მონიშვნისას მომწოდებლის "
            "ხელმისაწვდომ ნაშთს 5 აღარ აკლდება; შეკვეთების ჯავშნები ძალაში რჩება. "
            "მოქმედებს ყველა მყიდველისთვის. ავტომატურად არ გამოირთვება — შეკვეთის "
            "დადასტურების შემდეგ მოხსენით მონიშვნა და შეინახეთ."
        ),
    )
    is_new = models.BooleanField(default=False, db_index=True)
    is_featured = models.BooleanField(default=False, db_index=True)
    is_universal_fitment = models.BooleanField(default=False, db_index=True)
    preserve_manual_fitment_content = models.BooleanField(
        default=False,
        help_text=(
            "Keep manually edited fitments, descriptions, and specs during supplier imports. "
            "Supplier price and stock will still be refreshed."
        ),
    )
    supplier_missing = models.BooleanField(
        default=False,
        editable=False,
        help_text="Archived automatically because the product disappeared from the supplier feed.",
    )
    status = models.CharField(
        max_length=20,
        choices=ProductStatus.choices,
        default=ProductStatus.DRAFT,
        db_index=True,
    )

    class Meta:
        ordering = ("-created_at", "id")
        constraints = [
            models.CheckConstraint(
                condition=~Q(status="published") | (Q(internal_sku__isnull=False) & ~Q(internal_sku="")),
                name="catalog_published_requires_sku",
            ),
            models.CheckConstraint(
                condition=Q(price__gte=Decimal("0.00")),
                name="catalog_product_price_nonnegative",
            ),
            models.CheckConstraint(
                condition=(
                    Q(supplier_price__isnull=True)
                    | Q(supplier_price__gte=Decimal("0.00"))
                ),
                name="catalog_product_supplier_price_nonnegative",
            ),
            models.CheckConstraint(
                condition=(
                    Q(markup_percent_override__isnull=True)
                    | Q(
                        markup_percent_override__gte=Decimal("0.00"),
                        markup_percent_override__lte=Decimal("1000.00"),
                    )
                ),
                name="catalog_product_markup_range",
            ),
            models.CheckConstraint(
                condition=Q(old_price__isnull=True) | Q(old_price__gt=F("price")),
                name="catalog_product_old_price_above_price",
            ),
        ]
        indexes = [
            models.Index(fields=["category", "status"]),
            models.Index(fields=["brand", "status"]),
            models.Index(fields=["status", "created_at"]),
            models.Index(fields=["is_featured", "is_new"]),
            models.Index(fields=["placement", "side"]),
            models.Index(fields=["is_universal_fitment", "status"]),
            GinIndex(
                OpClass(Upper("name"), name="gin_trgm_ops"),
                name="catalog_product_name_trgm",
            ),
            GinIndex(
                OpClass(
                    Upper("manufacturer_part_number"),
                    name="gin_trgm_ops",
                ),
                name="catalog_product_mpn_trgm",
            ),
        ]

    def clean(self):
        if self.status == ProductStatus.PUBLISHED and not self.internal_sku and not getattr(self, "_admin_sku_pending", False):
            raise ValidationError({"status": "გამოქვეყნებამდე საჭიროა FlexDrive SKU."})
        if self.old_price is not None and self.old_price <= self.price:
            raise ValidationError(
                {
                    "old_price": (
                        "Old price must be greater than current price. "
                        "Leave it empty if product is not on sale."
                    )
                }
            )

    @transaction.atomic
    def save(self, *args, **kwargs):
        existing_code = None
        existing_product = bool(self.pk and not self._state.adding)
        previous_supplier_price = None
        if existing_product:
            # Only the inventory ledger may write this materialized balance.
            self.owned_stock_qty = type(self).objects.select_for_update().filter(pk=self.pk).values_list("owned_stock_qty", flat=True).get()
            existing_code = type(self).objects.select_for_update().filter(pk=self.pk).values_list("internal_sku", flat=True).first()
            previous_supplier_price = type(self).objects.select_for_update().filter(pk=self.pk).values_list("supplier_price", flat=True).first()
            if existing_code:
                # A stale importer/admin instance must never clear or replace a code.
                self.internal_sku = existing_code
            namespace, old_name, old_status = type(self).objects.filter(pk=self.pk).values_list(
                "collection_namespace", "name", "status",
            ).get()
            if namespace:
                self.collection_namespace = namespace
            if (old_status == self.status == ProductStatus.PUBLISHED and old_name != self.name
                    and (kwargs.get("update_fields") is None or "name" in kwargs["update_fields"])):
                from .collection_pages import remember_collection_rename
                remember_collection_rename(self, old_name)
        if not self.collection_namespace and self.status == ProductStatus.PUBLISHED:
            from .category_tree import category_namespace
            self.collection_namespace = category_namespace(self.category)
            if kwargs.get("update_fields") is not None:
                kwargs["update_fields"] = set(kwargs["update_fields"]) | {"collection_namespace"}
        update_fields = kwargs.get("update_fields")
        update_field_set = set(update_fields) if update_fields is not None else None
        supplier_changed = (
            existing_product
            and previous_supplier_price != self.supplier_price
            and (update_field_set is None or "supplier_price" in update_field_set)
        )
        if supplier_changed:
            self.supplier_price_review_pending = True
            if update_field_set is not None:
                update_field_set.add("supplier_price_review_pending")
                kwargs["update_fields"] = list(update_field_set)

        super().save(*args, **kwargs)
        if supplier_changed:
            from .pricing_review import record_supplier_price_change
            record_supplier_price_change(self, previous_supplier_price, self.supplier_price)

        if self.internal_sku and not existing_code:
            match = re.fullmatch(r"FD-([0-9]{2})-([0-9]+)", self.internal_sku)
            if match:
                SkuSequence.objects.filter(pk=match[1], last_number__lt=int(match[2])).update(last_number=int(match[2]))

    @property
    def display_sku(self):
        return self.internal_sku or ""

    @property
    def effective_seo_title(self):
        from .seo import product_seo_title

        return product_seo_title(self)

    @property
    def public_slug(self):
        if not self.internal_sku:
            return ""
        stem = re.sub(re.escape(self.sku), "", self.slug, flags=re.IGNORECASE).strip("-")
        return f"{stem}-{self.internal_sku.lower()}" if stem else self.internal_sku.lower()

    @property
    def public_canonical_url(self):
        public_path = f"/catalog/{self.public_slug}"
        canonical = str(self.seo_canonical_url or "").strip()
        if not canonical:
            return public_path
        try:
            parsed = urlsplit(canonical)
        except ValueError:
            return public_path
        # Translate only a saved legacy product path. The new public slug may
        # itself start with the old slug; substring replacement duplicated its
        # FlexDrive code and could also rewrite unrelated paths or query values.
        if parsed.path.rstrip("/") == f"/catalog/{self.slug}":
            return urlunsplit((parsed.scheme, parsed.netloc, public_path, parsed.query, parsed.fragment))
        return canonical

    @property
    def customer_available_stock_qty(self):
        return customer_available_stock_quantity(
            stock_qty=self.stock_qty, owned_stock_qty=self.owned_stock_qty,
            supplier_source=self.supplier_source,
            crossmotors_safety_reserve_disabled=self.crossmotors_safety_reserve_disabled,
        )

    @property
    def is_cross_motors_product(self):
        return self.supplier_source == ProductSupplierSource.CROSS_MOTORS

    @property
    def in_stock(self):
        return self.customer_available_stock_qty > 0

    @property
    def price_available(self):
        return self.price > Decimal("0.00") and not (
            self.supplier_price_review_pending
            and (self.supplier_price is None or self.supplier_price >= self.price)
        )

    @property
    def purchasable(self):
        return self.in_stock and self.price_available

    @property
    def on_sale(self):
        return self.old_price is not None and self.old_price > self.price

    @property
    def effective_markup_percent(self):
        if self.markup_percent_override is not None:
            return self.markup_percent_override

        return Decimal("0.00")

    @property
    def effective_shipping_weight_kg(self):
        return self.shipping_weight_kg

    @property
    def effective_shipping_length_cm(self):
        return self.shipping_length_cm

    @property
    def effective_shipping_width_cm(self):
        return self.shipping_width_cm

    @property
    def effective_shipping_height_cm(self):
        return self.shipping_height_cm

    @property
    def has_complete_shipping_measurements(self):
        return all(
            value is not None
            for value in (
                self.effective_shipping_weight_kg,
                self.effective_shipping_length_cm,
                self.effective_shipping_width_cm,
                self.effective_shipping_height_cm,
            )
        )

    def calculate_customer_price(self):
        if self.supplier_price is None:
            return self.price

        supplier_price = Decimal(str(self.supplier_price))
        markup_percent = Decimal(str(self.effective_markup_percent or Decimal("0.00")))
        multiplier = Decimal("1.00") + (markup_percent / Decimal("100"))
        return (supplier_price * multiplier).quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )

    def __str__(self):
        return self.name


class SupplierPriceReview(models.Model):
    product = models.OneToOneField(
        Product, on_delete=models.CASCADE, related_name="supplier_price_review",
        verbose_name="პროდუქტი",
    )
    previous_supplier_price = models.DecimalField("წინა შესყიდვის ფასი", max_digits=10, decimal_places=2, null=True, blank=True)
    latest_supplier_price = models.DecimalField("ახალი შესყიდვის ფასი", max_digits=10, decimal_places=2, null=True, blank=True)
    first_changed_at = models.DateTimeField("პირველი ცვლილება", default=timezone.now)
    latest_changed_at = models.DateTimeField("ბოლო ცვლილება", default=timezone.now)

    class Meta:
        ordering = ("-latest_changed_at", "-pk")
        verbose_name = "გადასახედი ფასი"
        verbose_name_plural = "გადასახედი ფასები"

    def __str__(self):
        return self.product.name


class DraftProduct(Product):
    class Meta:
        proxy = True
        verbose_name = "Draft product"
        verbose_name_plural = "Drafts"
        default_permissions = ()


class ArchivedProduct(Product):
    class Meta:
        proxy = True
        verbose_name = "Archived product"
        verbose_name_plural = "Archived"
        default_permissions = ()


class ProductFitment(TimeStampedModel):
    product = models.ForeignKey(
        Product,
        related_name="fitments",
        on_delete=models.CASCADE,
    )
    vehicle_model = models.ForeignKey(
        VehicleModel,
        related_name="product_fitments",
        on_delete=models.PROTECT,
    )
    engine = models.ForeignKey(
        VehicleEngine,
        related_name="product_fitments",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )
    year_from = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1900), MaxValueValidator(2100)]
    )
    year_to = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1900), MaxValueValidator(2100)]
    )
    notes = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = (
            "vehicle_model__make__name",
            "vehicle_model__name",
            "year_from",
            "year_to",
            "engine__name",
        )
        constraints = [
            models.CheckConstraint(
                condition=Q(year_to__gte=F("year_from")),
                name="catalog_fitment_year_range_valid",
            ),
            models.UniqueConstraint(
                fields=["product", "vehicle_model", "engine", "year_from", "year_to"],
                name="catalog_unique_product_fitment",
            ),
            models.UniqueConstraint(
                fields=["product", "vehicle_model", "year_from", "year_to"],
                condition=Q(engine__isnull=True),
                name="catalog_unique_generic_product_fitment",
            ),
        ]
        indexes = [
            models.Index(fields=["product", "vehicle_model"]),
            models.Index(fields=["vehicle_model", "year_from", "year_to"]),
            models.Index(fields=["engine", "year_from", "year_to"]),
        ]

    def clean(self):
        if self.year_from > self.year_to:
            raise ValidationError(
                {"year_to": "year_to must be greater than or equal to year_from."}
            )

        if (
            self.engine_id
            and self.vehicle_model_id
            and self.engine.model_id != self.vehicle_model_id
        ):
            raise ValidationError(
                {"engine": "Engine must belong to the selected vehicle model."}
            )

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        year_range = (
            str(self.year_from)
            if self.year_from == self.year_to
            else f"{self.year_from}-{self.year_to}"
        )
        engine = f" {self.engine.name}" if self.engine_id else ""
        return f"{self.product.name}: {self.vehicle_model} {year_range}{engine}"


class ProductImage(TimeStampedModel):
    STANDARDIZED_VARIANT_SPECS = {
        "image_desktop": ((1440, 1440), "desktop"),
        "image_tablet": ((1080, 1080), "tablet"),
        "image_mobile": ((720, 720), "mobile"),
    }

    product = models.ForeignKey(
        Product,
        related_name="images",
        on_delete=models.CASCADE,
    )
    image_original = models.ImageField(upload_to=product_image_upload_to, blank=True, null=True)
    image_desktop = models.ImageField(upload_to=product_image_upload_to, blank=True, null=True)
    image_tablet = models.ImageField(upload_to=product_image_upload_to, blank=True, null=True)
    image_mobile = models.ImageField(upload_to=product_image_upload_to, blank=True, null=True)
    image_ai_background = models.ImageField(
        upload_to=product_image_upload_to, blank=True, null=True
    )
    use_ai_background = models.BooleanField(
        "AI-ით თეთრი ფონის გამოყენება",
        default=False,
    )
    alt_text = models.CharField(max_length=255, blank=True)
    is_primary = models.BooleanField(default=False, db_index=True)
    sort_order = models.PositiveIntegerField(default=0)
    crop_x = models.DecimalField(max_digits=6, decimal_places=5, blank=True, null=True)
    crop_y = models.DecimalField(max_digits=6, decimal_places=5, blank=True, null=True)
    crop_width = models.DecimalField(max_digits=6, decimal_places=5, blank=True, null=True)
    crop_height = models.DecimalField(max_digits=6, decimal_places=5, blank=True, null=True)
    image_padding = models.DecimalField(max_digits=5, decimal_places=2, default=12)
    replace_background_with_white = models.BooleanField(default=False)

    class Meta:
        ordering = ("sort_order", "id")
        constraints = [
            models.UniqueConstraint(
                fields=["product"],
                condition=Q(is_primary=True),
                name="catalog_one_primary_image_per_product",
            )
        ]
        indexes = [
            models.Index(fields=["product", "sort_order"]),
        ]

    def clean(self):
        has_any_image = any(
            [
                self.image_original,
                self.image_desktop,
                self.image_tablet,
                self.image_mobile,
            ]
        )
        if not has_any_image:
            raise ValidationError("At least one image upload is required.")

    def save(self, *args, **kwargs):
        tracked_fields = {
            "image_original",
            "image_desktop",
            "image_tablet",
            "image_mobile",
            "image_ai_background",
            "use_ai_background",
            "crop_x",
            "crop_y",
            "crop_width",
            "crop_height",
            "image_padding",
            "replace_background_with_white",
        }
        crop_fields = {"crop_x", "crop_y", "crop_width", "crop_height"}
        update_fields = kwargs.get("update_fields")
        update_field_set = set(update_fields) if update_fields is not None else None
        original_changed = False
        crop_changed = False
        background_changed = False

        if self.pk and (
            update_field_set is None
            or "image_original" in update_field_set
            or not crop_fields.isdisjoint(update_field_set)
            or "replace_background_with_white" in update_field_set
            or "image_padding" in update_field_set
            or "image_ai_background" in update_field_set
            or "use_ai_background" in update_field_set
        ):
            previous_values = (
                type(self)
                .objects.filter(pk=self.pk)
                .values(
                    "image_original",
                    "image_ai_background",
                    "use_ai_background",
                    "crop_x",
                    "crop_y",
                    "crop_width",
                    "crop_height",
                    "image_padding",
                    "replace_background_with_white",
                )
                .first()
            )
            if previous_values:
                original_changed = str(previous_values["image_original"] or "") != str(
                    self.image_original.name or ""
                )
                crop_changed = any(
                    previous_values[field_name] != getattr(self, field_name)
                    for field_name in crop_fields
                )
                background_changed = (
                    previous_values["replace_background_with_white"]
                    != self.replace_background_with_white
                    or previous_values["image_padding"] != self.image_padding
                    or str(previous_values["image_ai_background"] or "")
                    != str(self.image_ai_background.name or "")
                    or previous_values["use_ai_background"] != self.use_ai_background
                )
        elif self.image_original:
            original_changed = True

        variants_missing = any(
            not getattr(self, field_name)
            for field_name in self.STANDARDIZED_VARIANT_SPECS
        )

        super().save(*args, **kwargs)

        if update_field_set is not None and tracked_fields.isdisjoint(update_field_set):
            return

        if self.image_original and (
            original_changed or crop_changed or background_changed or variants_missing
        ):
            generated_fields = self._generate_variants_from_original()
            if generated_fields:
                super().save(
                    update_fields=build_conversion_update_fields(self, generated_fields)
                )
            return

        if self.image_original:
            return

        converted_fields = self._convert_variants_to_webp()
        if converted_fields:
            super().save(update_fields=build_conversion_update_fields(self, converted_fields))

    def _generate_variants_from_original(self):
        generated_fields = []
        source_image = (
            self.image_ai_background
            if self.use_ai_background and self.image_ai_background
            else self.image_original
        )
        source_name = str(source_image.name or self.image_original.name or "")
        crop_box = self._get_crop_box()

        for field_name, (size, suffix) in self.STANDARDIZED_VARIANT_SPECS.items():
            content = build_resized_webp_content(
                source_image,
                max_size=size,
                crop_box=crop_box,
                padding_ratio=float(self.image_padding or 0) / 100,
                replace_background=self.replace_background_with_white,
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

    def has_crop(self):
        return all(
            value is not None
            for value in (self.crop_x, self.crop_y, self.crop_width, self.crop_height)
        )

    def clear_crop(self):
        self.crop_x = None
        self.crop_y = None
        self.crop_width = None
        self.crop_height = None

    def set_crop_from_box(self, crop_box, *, image_size):
        left, top, right, bottom = crop_box
        width, height = image_size
        if width <= 0 or height <= 0 or right <= left or bottom <= top:
            self.clear_crop()
            return

        self.crop_x = Decimal(str(max(min(left / width, 1), 0))).quantize(Decimal("0.00001"))
        self.crop_y = Decimal(str(max(min(top / height, 1), 0))).quantize(Decimal("0.00001"))
        self.crop_width = Decimal(str(max(min((right - left) / width, 1), 0))).quantize(Decimal("0.00001"))
        self.crop_height = Decimal(str(max(min((bottom - top) / height, 1), 0))).quantize(Decimal("0.00001"))

    def auto_crop_from_original(self):
        crop_box = detect_content_crop_box(self.image_original)
        if not crop_box:
            return False

        self.image_original.open("rb")
        try:
            with Image.open(self.image_original) as img:
                img = ImageOps.exif_transpose(img)
                self.set_crop_from_box(crop_box, image_size=img.size)
        finally:
            self.image_original.close()
        return self.has_crop()

    def _get_crop_box(self):
        if not self.has_crop() or not self.image_original:
            return None

        self.image_original.open("rb")
        try:
            with Image.open(self.image_original) as img:
                img = ImageOps.exif_transpose(img)
                width, height = img.size
        finally:
            self.image_original.close()

        left = int(Decimal(self.crop_x) * width)
        top = int(Decimal(self.crop_y) * height)
        right = int((Decimal(self.crop_x) + Decimal(self.crop_width)) * width)
        bottom = int((Decimal(self.crop_y) + Decimal(self.crop_height)) * height)

        left = max(min(left, width - 1), 0)
        top = max(min(top, height - 1), 0)
        right = max(min(right, width), left + 1)
        bottom = max(min(bottom, height), top + 1)

        return (left, top, right, bottom)

    def _convert_variants_to_webp(self):
        converted_fields = []
        for field_name in ("image_desktop", "image_tablet", "image_mobile"):
            image_field = getattr(self, field_name)
            if convert_image_field_to_webp(image_field, quality=85):
                converted_fields.append(field_name)

        return converted_fields

    def _fallback_image(self, *field_names):
        for field_name in field_names:
            image = getattr(self, field_name)
            if image:
                return image
        return None

    @property
    def desktop_image(self):
        return self._fallback_image("image_desktop", "image_tablet", "image_mobile")

    @property
    def tablet_image(self):
        return self._fallback_image("image_tablet", "image_desktop", "image_mobile")

    @property
    def mobile_image(self):
        return self._fallback_image("image_mobile", "image_tablet", "image_desktop")

    def __str__(self):
        return f"{self.product.name} image {self.sort_order}"


class ProductSpec(TimeStampedModel):
    product = models.ForeignKey(
        Product,
        related_name="specs",
        on_delete=models.CASCADE,
    )
    key = models.CharField(max_length=120)
    value = models.CharField(max_length=500)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("sort_order", "id")
        constraints = [
            models.UniqueConstraint(
                fields=["product", "key"],
                name="catalog_unique_spec_key_per_product",
            ),
        ]
        indexes = [
            models.Index(fields=["product", "sort_order"]),
        ]

    def __str__(self):
        return f"{self.product.name}: {self.key}"
