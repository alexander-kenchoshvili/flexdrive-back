import re

from rest_framework import serializers

from .models import (
    Category,
    Product,
    ProductFitment,
    ProductImage,
    ProductPlacement,
    ProductSpec,
    ProductSide,
    VehicleEngine,
    VehicleMake,
    VehicleModel,
)
from .seo import product_fitment_labels, product_seo_description
from .category_tree import CategoryTree
from .localization import catalog_locale, catalog_translation

LOCALIZED_SIDES = {
    "en": dict(zip(ProductSide.values, ("Left", "Right", "Both", "Center"))),
    "ru": dict(zip(ProductSide.values, ("Левая", "Правая", "Обе", "Центр"))),
}
LOCALIZED_PLACEMENTS = {
    "en": dict(zip(ProductPlacement.values, ("Front", "Rear", "Upper", "Lower", "Inner", "Outer"))),
    "ru": dict(zip(ProductPlacement.values, ("Спереди", "Сзади", "Сверху", "Снизу", "Внутри", "Снаружи"))),
}


def _category_tree(context):
    if "category_tree" not in context:
        context["category_tree"] = CategoryTree()
    return context["category_tree"]


PLACEMENT_LABELS_KA = {
    ProductPlacement.FRONT: "წინა",
    ProductPlacement.REAR: "უკანა",
    ProductPlacement.UPPER: "ზედა",
    ProductPlacement.LOWER: "ქვედა",
    ProductPlacement.INNER: "შიდა",
    ProductPlacement.OUTER: "გარე",
}
SIDE_LABELS_KA = {
    ProductSide.LEFT: "მარცხენა",
    ProductSide.RIGHT: "მარჯვენა",
    ProductSide.BOTH: "ორივე",
    ProductSide.CENTER: "ცენტრი",
}


def _absolute_file_url(request, file_field):
    if not file_field:
        return None
    return request.build_absolute_uri(file_field.url)


def _resolve_category_seo_payload(request, category):
    canonical = category.seo_canonical_url or f"/catalog/category/{category.slug}"
    title = (category.seo_title or "").strip() or f"{category.name} კატეგორია"
    description = (category.seo_description or "").strip() or (
        f"დაათვალიერე {category.name} კატეგორიის ხარისხიანი ავტონაწილები FlexDrive-ზე."
    )

    return {
        "title": title,
        "description": description,
        "image": _absolute_file_url(request, category.seo_image),
        "noindex": bool(category.seo_noindex),
        "canonical": canonical,
    }


def _resolve_product_seo_payload(request, product, primary_image=None):
    title = product.effective_seo_title
    description = product_seo_description(product)
    canonical = product.public_canonical_url
    image = _absolute_file_url(request, product.seo_image)

    if not image and primary_image:
        image = (
            _absolute_file_url(request, primary_image.image_desktop)
            or _absolute_file_url(request, primary_image.image_tablet)
            or _absolute_file_url(request, primary_image.image_mobile)
        )

    return {
        "title": title,
        "description": description,
        "image": image,
        "noindex": bool(product.seo_noindex),
        "canonical": canonical,
    }


class CategorySerializer(serializers.ModelSerializer):
    product_count = serializers.SerializerMethodField()
    ancestors = serializers.SerializerMethodField()
    image = serializers.SerializerMethodField()
    seo = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = (
            "id",
            "name",
            "slug",
            "parent",
            "sort_order",
            "product_count",
            "ancestors",
            "image",
            "seo",
            "catalog_subtitle",
            "listing_seo",
        )

    def get_image(self, obj):
        request = self.context["request"]
        return {
            "desktop": _absolute_file_url(request, obj.desktop_image),
            "tablet": _absolute_file_url(request, obj.tablet_image),
            "mobile": _absolute_file_url(request, obj.mobile_image),
            "alt_text": (obj.image_alt_text or "").strip() or obj.name,
        }

    def get_seo(self, obj):
        request = self.context["request"]
        payload = _resolve_category_seo_payload(request, obj)
        locale = catalog_locale(request)
        if locale:
            copy = catalog_translation(obj.catalog_translations, locale)
            localized = obj.listing_seo()[locale]
            payload["title"] = localized["title"] or copy.get("name", "")
            payload["description"] = localized["description"] or copy.get("description", "")
        payload["noindex"] = _category_tree(self.context).noindex(obj.pk)
        return payload

    def get_product_count(self, obj):
        if "category_counts" not in self.context:
            self.context["category_counts"], _ = _category_tree(self.context).totals()
        return self.context["category_counts"].get(obj.pk, 0)

    def get_ancestors(self, obj):
        return _category_tree(self.context).references(obj.pk, include_self=False,
                                                       locale=catalog_locale(self.context.get("request")))

    def to_representation(self, obj):
        data = super().to_representation(obj)
        copy = catalog_translation(obj.catalog_translations, catalog_locale(self.context.get("request")))
        if copy.get("published"):
            data["name"] = copy["name"]
            data["catalog_subtitle"] = copy.get("description", "")
            data["image"]["alt_text"] = copy["name"]
        localized_names = {language: text["name"] for language, text in obj.catalog_translations.items()
                           if text.get("published")}
        if localized_names:
            data["available_locales"] = list(localized_names)
            data["localized_names"] = localized_names
        return data


class VehicleMakeSerializer(serializers.ModelSerializer):
    class Meta:
        model = VehicleMake
        fields = ("id", "name", "slug", "sort_order")


class VehicleModelSerializer(serializers.ModelSerializer):
    make = VehicleMakeSerializer(read_only=True)

    class Meta:
        model = VehicleModel
        fields = ("id", "name", "slug", "sort_order", "make")


class VehicleEngineSerializer(serializers.ModelSerializer):
    class Meta:
        model = VehicleEngine
        fields = ("id", "name", "slug", "sort_order")


class ProductSpecSerializer(serializers.ModelSerializer):
    LABELS = {
        "მწარმოებელი": ("manufacturer", "Manufacturer", "Производитель"),
        "მანქანა": ("vehicle", "Vehicle", "Автомобиль"),
        "თაობა": ("generation", "Generation", "Поколение"),
        "მდებარეობა": ("placement", "Position", "Расположение"),
        "მხარე": ("side", "Side", "Сторона"),
    }

    class Meta:
        model = ProductSpec
        fields = ("key", "value", "sort_order")

    def to_representation(self, obj):
        data = super().to_representation(obj)
        locale = catalog_locale(self.context.get("request"))
        label = self.LABELS.get(obj.key.strip().casefold())
        if not locale or not label:
            return data

        code, english, russian = label
        data["code"] = code
        data["key"] = english if locale == "en" else russian
        if code == "placement":
            data["value"] = self.localize_choice(obj.value, PLACEMENT_LABELS_KA, LOCALIZED_PLACEMENTS[locale])
        elif code == "side":
            data["value"] = self.localize_choice(obj.value, SIDE_LABELS_KA, LOCALIZED_SIDES[locale])
        return data

    @staticmethod
    def localize_choice(value, georgian_labels, localized_labels):
        normalized = value.strip().casefold()
        choice = next((code for code, label in georgian_labels.items()
                       if normalized == label or normalized == code), None)
        return localized_labels.get(choice, value)


class ProductImageSerializer(serializers.ModelSerializer):
    image = serializers.SerializerMethodField()

    class Meta:
        model = ProductImage
        fields = ("id", "alt_text", "is_primary", "sort_order", "image")

    def get_image(self, obj):
        request = self.context["request"]
        return {
            "desktop": _absolute_file_url(request, obj.desktop_image),
            "tablet": _absolute_file_url(request, obj.tablet_image),
            "mobile": _absolute_file_url(request, obj.mobile_image),
        }


class ProductFitmentSerializer(serializers.ModelSerializer):
    make = serializers.SerializerMethodField()
    model = serializers.SerializerMethodField()
    engine = serializers.SerializerMethodField()

    class Meta:
        model = ProductFitment
        fields = (
            "id",
            "make",
            "model",
            "engine",
            "year_from",
            "year_to",
            "notes",
        )

    def get_make(self, obj):
        make = obj.vehicle_model.make
        return {"id": make.id, "name": make.name, "slug": make.slug}

    def get_model(self, obj):
        model = obj.vehicle_model
        return {"id": model.id, "name": model.name, "slug": model.slug}

    def get_engine(self, obj):
        if not obj.engine_id:
            return None

        return {"id": obj.engine_id, "name": obj.engine.name, "slug": obj.engine.slug}


class ProductListSerializer(serializers.ModelSerializer):
    slug = serializers.CharField(source="public_slug", read_only=True)
    sku = serializers.CharField(source="display_sku", read_only=True)
    display_sku = serializers.CharField(read_only=True)
    brand = serializers.SerializerMethodField()
    category = serializers.SerializerMethodField()
    on_sale = serializers.SerializerMethodField()
    in_stock = serializers.SerializerMethodField()
    price_available = serializers.SerializerMethodField()
    purchasable = serializers.SerializerMethodField()
    placement_label = serializers.SerializerMethodField()
    side_label = serializers.SerializerMethodField()
    primary_image = serializers.SerializerMethodField()
    compatibility = serializers.SerializerMethodField()
    card = serializers.SerializerMethodField()
    seo = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = (
            "id",
            "name",
            "slug",
            "sku",
            "display_sku",
            "manufacturer_part_number",
            "short_description",
            "price",
            "old_price",
            "on_sale",
            "price_available",
            "purchasable",
            "is_new",
            "is_featured",
            "is_universal_fitment",
            "in_stock",
            "brand",
            "category",
            "placement",
            "placement_label",
            "side",
            "side_label",
            "primary_image",
            "compatibility",
            "card",
            "seo",
        )

    def get_brand(self, obj):
        if not obj.brand_id:
            return None

        return {"id": obj.brand_id, "name": obj.brand.name, "slug": obj.brand.slug}

    def get_category(self, obj):
        locale = catalog_locale(self.context.get("request"))
        copy = catalog_translation(obj.category.catalog_translations, locale)
        return {
            "id": obj.category_id,
            "name": copy.get("name") if copy.get("published") else obj.category.name,
            "slug": obj.category.slug,
            "ancestors": (_category_tree(self.context).references(obj.category_id, include_self=False, locale=locale)
                          if obj.category.parent_id else []),
        }

    def to_representation(self, obj):
        data = super().to_representation(obj)
        locale = catalog_locale(self.context.get("request"))
        copy = catalog_translation(obj.catalog_translations, locale)
        if copy.get("published"):
            for field in ("name", "short_description", "description"):
                if field in data:
                    data[field] = copy.get(field, "")
            if "card" in data:
                data["card"]["description"] = copy.get("short_description", "")
            if "side_label" in data:
                data["side_label"] = LOCALIZED_SIDES[locale].get(obj.side, data["side_label"])
            if "placement_label" in data:
                data["placement_label"] = LOCALIZED_PLACEMENTS[locale].get(obj.placement, data["placement_label"])
        published = {language: text for language, text in obj.catalog_translations.items() if text.get("published")}
        if published and "description" in data:
            data["available_locales"] = list(published)
        if published and "card" in data and not locale:
            data["localized_cards"] = {
                language: {"name": text["name"], "subtitle": text.get("short_description", ""),
                           "category": catalog_translation(obj.category.catalog_translations, language).get("name") or obj.category.name}
                for language, text in published.items()
            }
        return data

    def get_on_sale(self, obj):
        return obj.on_sale

    def get_in_stock(self, obj):
        return obj.in_stock

    def get_price_available(self, obj):
        return obj.price_available

    def get_purchasable(self, obj):
        return obj.purchasable

    def get_placement_label(self, obj):
        if not obj.placement:
            return ""
        return PLACEMENT_LABELS_KA.get(obj.placement, obj.get_placement_display())

    def get_side_label(self, obj):
        if not obj.side:
            return ""
        return SIDE_LABELS_KA.get(obj.side, obj.get_side_display())

    def get_primary_image(self, obj):
        primary = self._resolve_primary_image(obj)
        if not primary:
            return {
                "desktop": None,
                "tablet": None,
                "mobile": None,
                "alt_text": "",
            }

        request = self.context["request"]
        return {
            "desktop": _absolute_file_url(request, primary.desktop_image),
            "tablet": _absolute_file_url(request, primary.tablet_image),
            "mobile": _absolute_file_url(request, primary.mobile_image),
            "alt_text": primary.alt_text,
        }

    def get_compatibility(self, obj):
        if not self.context.get("vehicle_filter"):
            return None

        if obj.is_universal_fitment:
            return {
                "matched": True,
                "match_type": "universal",
                "notes": "",
            }

        matching_fitments = getattr(obj, "matching_fitments", None)
        if matching_fitments is None:
            matching_fitments = []

        if not matching_fitments:
            return {
                "matched": False,
                "match_type": "none",
                "notes": "",
            }

        match = matching_fitments[0]
        result = {
            "matched": True,
            "match_type": "engine" if match.engine_id else "vehicle_year",
            "notes": match.notes,
        }
        vehicle_filter = self.context["vehicle_filter"]
        variants = vehicle_filter.get("variants", ())
        if variants:
            from .variant_hints import variant_hint
            result["variant"] = variant_hint(
                variants, obj.name, [f.notes for f in matching_fitments], allowed=vehicle_filter["variant_scope"],
            )
        return result

    def get_card(self, obj):
        labels = product_fitment_labels(
            obj,
            separator=" · ",
            preferred_model_ids={fitment.vehicle_model_id for fitment in getattr(obj, "matching_fitments", ())},
        )
        description = obj.short_description
        if labels and description:
            # Only strip an exact trailing vehicle label or a list of dated vehicle labels.
            vehicles = "|".join(re.escape(label.rsplit(" · ", 1)[0]) for label in labels)
            years = r"\d{4}(?:\s*[-–—]\s*\d{4})?"
            vehicle_year = rf"(?:{vehicles}) - {years}"
            suffix = rf" - (?:{vehicle_year}(?:\s*;\s*{vehicle_year})*|{vehicles})\s*\Z"
            description = re.sub(suffix, "", description, flags=re.IGNORECASE)

        return {
            "description": description,
            "fitment": labels[0] if labels else "",
            "additional_models": max(0, len(labels) - 1),
        }

    def get_seo(self, obj):
        request = self.context["request"]
        primary = self._resolve_primary_image(obj)
        return _resolve_product_seo_payload(request, obj, primary)

    def _resolve_primary_image(self, obj):
        images = list(obj.images.all())
        if not images:
            return None

        primary = next((image for image in images if image.is_primary), None)
        return primary or images[0]


class ProductSuggestionSerializer(ProductListSerializer):
    fitment_summary = serializers.SerializerMethodField()

    class Meta(ProductListSerializer.Meta):
        fields = (
            "id",
            "name",
            "slug",
            "sku",
            "display_sku",
            "manufacturer_part_number",
            "price",
            "price_available",
            "purchasable",
            "in_stock",
            "brand",
            "category",
            "primary_image",
            "fitment_summary",
        )

    def get_fitment_summary(self, obj):
        labels = product_fitment_labels(obj, separator=" · ", year_separator="-")
        if labels:
            return " / ".join(labels)

        if obj.is_universal_fitment:
            return "უნივერსალური შესაბამისობა"

        return "შესაბამისობა დასაზუსტებელია"


class ProductDetailSerializer(ProductListSerializer):
    description = serializers.CharField()
    sku = serializers.CharField(source="display_sku", read_only=True)
    stock_qty = serializers.SerializerMethodField()
    status = serializers.CharField()
    images = ProductImageSerializer(many=True, read_only=True)
    specs = ProductSpecSerializer(many=True, read_only=True)
    fitments = ProductFitmentSerializer(many=True, read_only=True)
    related_products = serializers.SerializerMethodField()
    created_at = serializers.DateTimeField()
    updated_at = serializers.DateTimeField()

    class Meta(ProductListSerializer.Meta):
        fields = ProductListSerializer.Meta.fields + (
            "description",
            "stock_qty",
            "status",
            "images",
            "specs",
            "fitments",
            "related_products",
            "created_at",
            "updated_at",
        )

    def get_stock_qty(self, obj):
        return obj.customer_available_stock_qty

    def get_related_products(self, obj):
        related_products = self.context.get("related_products") or []
        vehicle_filter = self.context.get("vehicle_filter")
        context = {
            **self.context,
            "vehicle_filter": vehicle_filter if vehicle_filter and vehicle_filter["variants"] else None,
        }
        serializer = ProductListSerializer(
            related_products,
            many=True,
            context=context,
        )
        return serializer.data
