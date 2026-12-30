"""CMS vehicle landing pages. Product fitments remain the only compatibility source."""
from collections import OrderedDict
from urllib.parse import urlencode

from django.core.exceptions import ObjectDoesNotExist
from django.db.models import Max, Q

from catalog.models import Product, ProductFitment, ProductStatus
from catalog.category_tree import CategoryTree


def public_make_fitments(make_id):
    return ProductFitment.objects.filter(
        vehicle_model__make_id=make_id,
        vehicle_model__make__is_active=True,
        vehicle_model__is_active=True,
        product__status=ProductStatus.PUBLISHED,
        product__category_id__in=CategoryTree().active_ids,
    ).filter(Q(engine__isnull=True) | Q(engine__is_active=True))


def get_vehicle_make_page(item):
    try:
        return item.vehicle_make_page
    except ObjectDoesNotExist:
        return None


def vehicle_make_page_is_public(landing):
    if not landing or not landing.is_published or not landing.vehicle_make.is_active:
        return False
    if (landing.content_item.content.name != "vehicle_brand_cards"
            or landing.content_item.slug != landing.vehicle_make.slug):
        return False
    if not landing.route_page.components.filter(
        content_id=landing.content_item.content_id, enabled=True,
    ).exists():
        return False
    return public_make_fitments(landing.vehicle_make_id).exists()


def vehicle_make_path(landing):
    return f"/{landing.route_page.slug}/{landing.content_item_id}-{landing.content_item.slug}"


def vehicle_make_seo_copy(make):
    return {
        "title": f"{make.name} — ავტონაწილები | FlexDrive",
        "description": f"{make.name} — ავტონაწილები FlexDrive-ზე. აირჩიე მოდელი და დააზუსტე გამოშვების წელი შესაბამისი ნაწილების შესარჩევად.",
    }


def vehicle_make_models(landing, request=None):
    from .models import VehicleModelPage
    model_pages = {
        page.vehicle_model_id: page for page in VehicleModelPage.objects.filter(
            vehicle_model__make_id=landing.vehicle_make_id, is_published=True,
            page__components__enabled=True, page__components__component_type__name="ProductCatalog",
        ).select_related("page").distinct()
    }
    models = OrderedDict()
    rows = public_make_fitments(landing.vehicle_make_id).order_by(
        "vehicle_model__sort_order", "vehicle_model__name", "vehicle_model_id",
    ).values(
        "vehicle_model_id", "vehicle_model__name", "vehicle_model__slug",
        "product_id", "year_from", "year_to",
        "vehicle_model__page_image__image",
    )
    all_products = set()
    for row in rows:
        model_id = row["vehicle_model_id"]
        model = models.setdefault(model_id, {
            "id": model_id, "name": row["vehicle_model__name"],
            "slug": row["vehicle_model__slug"], "years": set(), "products": set(),
            "image": row["vehicle_model__page_image__image"],
        })
        # Explicit years preserve gaps; this is not a guessed vehicle generation.
        start, end = max(1900, row["year_from"]), min(2100, row["year_to"])
        model["years"].update(range(start, end + 1))
        model["products"].add(row["product_id"])
        all_products.add(row["product_id"])
    result = []
    for model in models.values():
        image_url = None
        if model["image"]:
            from .models import VehicleModelImage
            image_url = VehicleModelImage._meta.get_field("image").storage.url(model["image"])
            if request is not None:
                image_url = request.build_absolute_uri(image_url)
        result.append({
            "id": model["id"], "name": model["name"], "slug": model["slug"],
            "years": sorted(model["years"], reverse=True),
            "product_count": len(model["products"]),
            "image_url": image_url,
            "url": f"/{model_pages[model['id']].page.slug}" if model["id"] in model_pages else None,
            "catalog_url": "/catalog?" + urlencode({
                "make": landing.vehicle_make.slug, "model": model["slug"],
            }),
        })
    return result, len(all_products)


def vehicle_make_payload(landing, request=None):
    models, count = vehicle_make_models(landing, request=request)
    make = landing.vehicle_make
    path = vehicle_make_path(landing)
    return {
        "make": {"id": make.id, "name": make.name, "slug": make.slug},
        "url": path,
        "listing_seo": landing.listing_seo(),
        "catalog_url": "/catalog?" + urlencode({"make": make.slug}),
        "models": models,
        "product_count": count,
        "breadcrumbs": [
            {"name": "მთავარი", "url": "/"},
            {"name": "კატალოგი", "url": "/catalog"},
            {"name": make.name, "url": path},
        ],
    }


def get_vehicle_model_page(page):
    try:
        return page.vehicle_model_page
    except ObjectDoesNotExist:
        return None


def vehicle_model_page_is_public(landing):
    return bool(
        landing and landing.is_published
        and landing.vehicle_model.is_active and landing.vehicle_model.make.is_active
        and landing.page.components.filter(enabled=True, component_type__name="ProductCatalog").exists()
        and public_make_fitments(landing.vehicle_model.make_id).filter(
            vehicle_model_id=landing.vehicle_model_id,
        ).exists()
    )


def vehicle_model_payload(landing):
    model = landing.vehicle_model
    make = model.make
    path = f"/{landing.page.slug}"
    breadcrumbs = [{"name": "მთავარი", "url": "/"}, {"name": "კატალოგი", "url": "/catalog"}]
    try:
        make_page = make.landing_page
    except ObjectDoesNotExist:
        make_page = None
    if vehicle_make_page_is_public(make_page):
        breadcrumbs.append({"name": make.name, "url": vehicle_make_path(make_page)})
    breadcrumbs.append({"name": f"{make.name} {model.name}", "url": path})
    return {
        "url": path,
        "listing_seo": landing.page.listing_seo(),
        "make": {"id": make.id, "name": make.name, "slug": make.slug},
        "model": {"id": model.id, "name": model.name, "slug": model.slug},
        "breadcrumbs": breadcrumbs,
    }


def vehicle_model_lastmod(landing):
    updates = public_make_fitments(landing.vehicle_model.make_id).filter(
        vehicle_model_id=landing.vehicle_model_id,
    ).aggregate(product=Max("product__updated_at"), fitment=Max("updated_at"))
    return max(value for value in (landing.updated_at, landing.vehicle_model.updated_at, *updates.values()) if value)


def vehicle_make_lastmod(landing):
    changes = public_make_fitments(landing.vehicle_make_id).aggregate(
        fitment=Max("updated_at"), product=Max("product__updated_at"),
        model=Max("vehicle_model__updated_at"), engine=Max("engine__updated_at"),
        image=Max("vehicle_model__page_image__updated_at"),
    )
    return max(value for value in (
        landing.updated_at, landing.content_item.updated_at, landing.vehicle_make.updated_at,
        *changes.values(),
    ) if value is not None)
