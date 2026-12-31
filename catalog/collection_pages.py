"""Public vehicle/part listings derived from published products and real fitments.

No second compatibility table or editable per-combination CMS rows are required.
Only exact name groups and actual inclusive fitment years produce landing URLs.
"""
from collections import defaultdict
from hashlib import sha256
import re
from urllib.parse import quote, unquote

from django.conf import settings
from django.core.cache import cache
from django.db.models import Exists, OuterRef, Q
from django.http import Http404
from django.utils.text import slugify

from common.cache_utils import CACHE_GROUP_VEHICLE_PAGES, _cache_key
from .models import CollectionAlias, Product, ProductFitment, ProductStatus
from .category_tree import CategoryTree
from .localization import LANGUAGES, catalog_translation


_SIDE = re.compile(r"\(?\b(?:LH|RH|LEFT|RIGHT)\b\)?|\b(?:მარცხენა|მარჯვენა)\b", re.I)
_RUSSIAN_SIDE = re.compile(r"\(?\b(?:левый|левое|левая|левые|правый|правое|правая|правые)\b\)?", re.I)


# Natural Georgian possessives for search copy only. Keep model codes recognizable.
_KA_MODEL_GENITIVE = {
    "accord": "აკორდის", "ascent": "ასენტის", "camry": "ქამრის",
    "corolla": "კოროლას", "corolla cross": "კოროლა კროსის",
    "crosstrek": "კროსტრეკის", "escape": "ესკეიპის", "forester": "ფორესტერის",
    "highlander": "ჰაილენდერის", "impreza": "იმპრეზას", "insight": "ინსაიტის",
    "jetta": "ჯეტას", "legacy": "ლეგასის", "outback": "აუთბექის",
    "outlander": "აუთლენდერის", "passat": "პასატის", "tiguan": "ტიგუანის",
    "venza": "ვენზას", "c-class": "C კლასის", "e-class": "E კლასის",
    "3 series": "მესამე სერიის BMW-ს", "5 series": "მეხუთე სერიის BMW-ს",
    "model 3": "ტესლა მოდელ 3-ის", "model y": "ტესლა მოდელ Y-ის",
}
_KA_MAKES = {
    "audi": "აუდი", "bmw": "BMW", "ford": "ფორდი", "honda": "ჰონდა",
    "lexus": "ლექსუსი", "mazda": "მაზდა", "mercedes": "მერსედესი",
    "mercedes-benz": "მერსედეს-ბენცი", "mitsubishi": "მიცუბიში",
    "subaru": "სუბარუ", "tesla": "ტესლა", "toyota": "ტოიოტა",
    "volkswagen": "ფოლკსვაგენი",
}


def _ka_part_description(make, model, year, part):
    owner = _KA_MODEL_GENITIVE.get(model.strip().casefold())
    if not owner:
        brand = _KA_MAKES.get(make.strip().casefold(), make)
        owner = f"{brand} {model}-ის"
    prefix = f"{year} წლის " if year is not None else ""
    return (f"შეარჩიე {prefix}{owner} {part} FlexDrive-ზე. "
            "შეადარე ფასები, გადაამოწმე OEM კოდი და შეუკვეთე ონლაინ.")


def part_label(name):
    # Only side markers are grouped. LED/trim/material/front/rear facts survive.
    label = re.sub(r"\(\s*\)", " ", _SIDE.sub(" ", str(name or "")))
    return re.sub(r"\s+", " ", label).strip(" -–—,")


def localized_part_label(translations, locale):
    name = catalog_translation(translations, locale).get("name")
    if not name:
        return ""
    return part_label(_RUSSIAN_SIDE.sub(" ", name) if locale == "ru" else name)


def part_key(category_slug, name):
    label = part_label(name)
    digest = sha256(f"{category_slug}:{label.casefold()}".encode()).hexdigest()[:12]
    return f"{slugify(label, allow_unicode=True)[:70] or 'part'}-{digest}"


def landing_path(make, model, part, year=None):
    segments = ["parts", make, model]
    if year is not None:
        segments.append(str(year))
    segments.append(part)
    return "/" + "/".join(quote(segment, safe="-") for segment in segments)


def remember_collection_rename(product, old_name):
    """Snapshot affected groups before Product.save, in its existing transaction."""
    tree = CategoryTree()
    if product.category_id not in tree.active_ids:
        return
    namespace = product.collection_namespace or tree.paths[product.category_id][0]["slug"]
    old = part_key(namespace, old_name)
    if old == part_key(namespace, product.name) or not part_label(old_name):
        return
    # Read the transaction's current state, not the shared cache. Include both
    # sides, even when an editor renames them in separate saves.
    models = ProductFitment.objects.filter(product_id=product.pk).values("vehicle_model_id")
    rows = ProductFitment.objects.filter(
        vehicle_model_id__in=models, vehicle_model__is_active=True, vehicle_model__make__is_active=True,
        product__category_id__in=tree.active_ids, product__status=ProductStatus.PUBLISHED,
        product__collection_namespace__in=[namespace, ""],
    ).filter(Q(engine__isnull=True) | Q(engine__is_active=True)).values_list(
        "product_id", "product__internal_sku", "product__name", "product__collection_namespace",
        "product__category_id", "vehicle_model__make__slug", "vehicle_model__slug", "year_from", "year_to",
    )
    groups = defaultdict(set)
    affected = set()
    for pk, sku, name, ns, category, make, model, start, end in rows:
        if part_key(ns or tree.paths[category][0]["slug"], name) != old:
            continue
        for year in (None, *range(max(1900, start), min(2100, end) + 1)):
            path = unquote(landing_path(make, model, old, year))
            groups[path].add(sku)
            if pk == product.pk:
                affected.add(path)
    # The first snapshot is complete. Never shrink it during a partial rename.
    CollectionAlias.objects.bulk_create([
        CollectionAlias(path=path, skus=sorted(groups[path]))
        for path in sorted(affected) if all(groups[path])
    ], ignore_conflicts=True)


def collection_inventory():
    key = _cache_key(CACHE_GROUP_VEHICLE_PAGES, "part-collections-v5")
    if settings.CACHE_ENABLED:
        saved = cache.get(key)
        if saved is not None:
            return saved
    products, parts = {}, {}
    tree = CategoryTree()
    for row in Product.objects.filter(status=ProductStatus.PUBLISHED, category_id__in=tree.active_ids).values(
        "id", "internal_sku", "name", "collection_namespace", "category_id", "category__slug", "category__name", "category__seo_noindex",
        "seo_noindex", "updated_at", "category__updated_at", "catalog_translations",
    ).iterator():
        label = part_label(row["name"])
        if not label:
            continue
        namespace = row["collection_namespace"] or tree.paths[row["category_id"]][0]["slug"]
        part = part_key(namespace, row["name"])
        group = parts.setdefault(part, {
            "key": part, "name": label, "category": row["category__slug"],
            "category_name": row["category__name"], "noindex": True,
            "product_ids": set(),
        })
        group["product_ids"].add(row["id"])
        group["noindex"] = group["noindex"] and tree.noindex(row["category_id"])
        translated_labels = {}
        for locale in LANGUAGES:
            name = localized_part_label(row["catalog_translations"], locale)
            if name:
                translated_labels[locale] = name
        products[row["id"]] = {**row, "part": part, "translated_labels": translated_labels}

    groups, models = {}, {}
    rows = ProductFitment.objects.filter(
        product__status=ProductStatus.PUBLISHED, product__category_id__in=tree.active_ids,
        vehicle_model__is_active=True, vehicle_model__make__is_active=True,
    ).filter(Q(engine__isnull=True) | Q(engine__is_active=True)).values(
        "product_id", "year_from", "year_to", "updated_at",
        "vehicle_model_id", "vehicle_model__name", "vehicle_model__slug", "vehicle_model__updated_at",
        "vehicle_model__make_id", "vehicle_model__make__name", "vehicle_model__make__slug",
        "vehicle_model__make__updated_at",
    )
    for row in rows.iterator():
        product = products.get(row["product_id"])
        if not product:
            continue
        make, model = row["vehicle_model__make__slug"], row["vehicle_model__slug"]
        models.setdefault((make, model), {
            "make": {"id": row["vehicle_model__make_id"], "name": row["vehicle_model__make__name"], "slug": make},
            "model": {"id": row["vehicle_model_id"], "name": row["vehicle_model__name"], "slug": model},
        })
        group = groups.setdefault((make, model, product["part"]), {
            "years": defaultdict(set), "index_years": set(), "product_ids": set(),
            "lastmod": None, "year_lastmods": {},
        })
        group["product_ids"].add(row["product_id"])
        changed = max(row["updated_at"], row["vehicle_model__updated_at"], row["vehicle_model__make__updated_at"],
                      product["updated_at"], product["category__updated_at"])
        for year in range(max(1900, row["year_from"]), min(2100, row["year_to"]) + 1):
            group["years"][year].add(row["product_id"])
            group["year_lastmods"][year] = max(group["year_lastmods"].get(year, changed), changed)
            if not product["seo_noindex"] and not tree.noindex(product["category_id"]):
                group["index_years"].add(year)
        group["lastmod"] = max(group["lastmod"], changed) if group["lastmod"] else changed
    result = {"parts": parts, "groups": groups, "models": models,
              "by_sku": {row["internal_sku"]: (pk, row["part"]) for pk, row in products.items()},
              "translated_labels": {pk: row["translated_labels"] for pk, row in products.items()}}
    if settings.CACHE_ENABLED:
        cache.set(key, result, timeout=settings.CACHE_TTL_CATALOG_VEHICLES)
    return result


def _part_inventory(part):
    # Share a small slice across years, locales and the product list request.
    if not settings.CACHE_ENABLED:
        return collection_inventory()
    key = _cache_key(CACHE_GROUP_VEHICLE_PAGES, "part-slice-v1:" + sha256(part.encode()).hexdigest())
    saved = cache.get(key)
    if saved is not None:
        return saved
    inventory = collection_inventory()
    item = inventory["parts"].get(part)
    if not item:
        return inventory
    groups = {k: group for k, group in inventory["groups"].items() if k[2] == part}
    result = {
        "parts": {part: item},
        "groups": groups,
        "models": {k[:2]: inventory["models"][k[:2]] for k in groups},
        "translated_labels": {pk: inventory["translated_labels"][pk] for pk in item["product_ids"]},
    }
    cache.set(key, result, timeout=min(600, settings.CACHE_TTL_CATALOG_VEHICLES))
    return result


def filter_part(queryset, key):
    from rest_framework.exceptions import ValidationError
    part = _part_inventory(key)["parts"].get(key)
    if not part:
        raise ValidationError({"part": "Unknown part group."})
    return queryset.filter(pk__in=part["product_ids"])


def _catalog_page():
    from pages.models import Page
    return Page.objects.filter(slug="catalog", components__enabled=True,
                               components__component_type__name="ProductCatalog").distinct().first()


def _model_pages(model_id=None):
    from pages.models import Component, VehicleModelPage
    enabled = Component.objects.filter(page_id=OuterRef("page_id"), enabled=True,
                                       component_type__name="ProductCatalog")
    pages = VehicleModelPage.objects.select_related("page")
    if model_id is not None:
        pages = pages.filter(vehicle_model_id=model_id)
    return {row.vehicle_model_id: row for row in pages.annotate(
        catalog_enabled=Exists(enabled),
    )}


def resolve_landing(path):
    segments = unquote(str(path or "")).strip("/").split("/")
    if len(segments) not in (4, 5) or segments[0] != "parts":
        raise Http404
    _, make, model, *tail = segments
    year = None
    if len(tail) == 2:
        if not re.fullmatch(r"(?:19|20|21)\d{2}", tail[0]):
            raise Http404
        year = int(tail.pop(0))
    part = tail[0]
    payload = None
    if settings.CACHE_ENABLED:
        digest = sha256(repr((make, model, part, year)).encode()).hexdigest()
        key = _cache_key(CACHE_GROUP_VEHICLE_PAGES, "part-landing-v2:" + digest)
        payload = cache.get(key)
    if payload is None:
        payload = _build_landing(make, model, part, year)
        if settings.CACHE_ENABLED:
            cache.set(key, payload, timeout=min(300, settings.CACHE_TTL_CATALOG_VEHICLES))
    canonical = payload["seo"]["canonical"]
    return {**payload, "canonical_path": canonical if str(path).rstrip("/") != canonical else None}


def _renamed_group(inventory, make, model, part, year):
    path = unquote(landing_path(make, model, part, year))
    skus = CollectionAlias.objects.filter(path=path).values_list("skus", flat=True).first()
    if not skus:
        raise Http404
    if "by_sku" not in inventory:
        inventory = collection_inventory()
    # Resolve directly to today's group, never through another alias.
    members = [inventory["by_sku"].get(sku) for sku in skus]
    if not all(members) or len({key for _, key in members}) != 1:
        raise Http404
    target = members[0][1]
    group = inventory["groups"].get((make, model, target))
    if not group or target == part:
        raise Http404
    actual = group["product_ids"] if year is None else group["years"].get(year)
    if actual != {pk for pk, _ in members}:
        raise Http404
    return inventory, target, group


def _build_landing(make, model, part, year):
    inventory = _part_inventory(part)
    group = inventory["groups"].get((make, model, part))
    renamed = not group or (year is not None and year not in group["years"])
    if renamed:
        inventory, part, group = _renamed_group(inventory, make, model, part, year)
    catalog = _catalog_page()
    if catalog is None:
        raise Http404
    vehicle = inventory["models"][(make, model)]
    model_page = _model_pages(vehicle["model"]["id"]).get(vehicle["model"]["id"])
    if model_page and (not model_page.is_published or not model_page.catalog_enabled):
        raise Http404
    item = inventory["parts"][part]
    canonical = landing_path(make, model, part, year)
    heading = " ".join(str(value) for value in (vehicle["make"]["name"], vehicle["model"]["name"], year) if value is not None)
    heading = f"{heading} — {item['name']}"
    noindex = bool(catalog.seo_noindex or item["noindex"] or not group["index_years"]
                   or (year is not None and year not in group["index_years"])
                   or (model_page and model_page.page.seo_noindex))
    if renamed and noindex:
        raise Http404
    breadcrumbs = [{"name": "მთავარი", "url": "/"}, {"name": "კატალოგი", "url": "/catalog"}]
    if model_page:
        breadcrumbs.append({"name": f"{vehicle['make']['name']} {vehicle['model']['name']}", "url": f"/{model_page.page.slug}"})
    if year is not None:
        breadcrumbs.append({"name": item["name"], "url": landing_path(make, model, part)})
    breadcrumbs.append({"name": heading, "url": canonical})
    description = f"{heading}. დაათვალიერე შესაბამისი ნაწილები, შეადარე ფასები და შეამოწმე პროდუქტის თავსებადობის დეტალები FlexDrive-ზე."
    context = {**vehicle, "url": canonical, "breadcrumbs": breadcrumbs, "year": year,
               "part": part, "part_name": item["name"]}
    matching_ids = group["product_ids"] if year is None else group["years"][year]
    translations = {}
    vehicle_label = " ".join(str(value) for value in (vehicle["make"]["name"], vehicle["model"]["name"], year) if value is not None)
    # Collection pages are derived, with no database row per year/part pair.
    # Keep display headings and subtitles independent from search metadata.
    context["listing_seo"] = {"ka": {
        "title": f"{heading} — ფასი და შერჩევა | FlexDrive",
        "description": _ka_part_description(vehicle["make"]["name"], vehicle["model"]["name"], year, item["name"]),
    }}
    for locale in LANGUAGES:
        labels = defaultdict(int)
        for pk in matching_ids:
            name = inventory["translated_labels"][pk].get(locale)
            if name:
                labels[name] += 1
        if not labels:
            continue
        part_name = min(labels, key=lambda label: (-labels[label], label.casefold(), label))
        title = f"{vehicle_label} — {part_name}"
        subtitle = (
            f"{title}. Browse matching parts, compare prices, and check fitment details on FlexDrive."
            if locale == "en"
            else f"{title}. Подберите подходящие запчасти, сравните цены и проверьте совместимость на FlexDrive."
        )
        translations[locale] = {"title": title, "subtitle": subtitle, "description": subtitle}
        context.setdefault("localized_part_names", {})[locale] = part_name
        context["listing_seo"][locale] = {
            "title": f"{vehicle_label} {part_name} — Prices & Fitment | FlexDrive",
            "description": f"Compare prices for {vehicle_label} {part_name} and check vehicle compatibility and part numbers on FlexDrive.",
        } if locale == "en" else {
            "title": f"{part_name} для {vehicle_label} — цены и подбор | FlexDrive",
            "description": f"{part_name} для {vehicle_label} на FlexDrive. Сравните цены, проверьте номера деталей и совместимость с автомобилем.",
        }
    return {
        "secondary": {"catalog_landing": {"conf": {"unicId": "catalog_landing", "enabled": "1", "componentName": "ProductCatalog"},
            "data": {"title": heading, "subtitle": description, "vehicle_model": context,
                     **({"home_translations": translations} if translations else {})}}},
        "seo": {**context["listing_seo"]["ka"], "canonical": canonical, "noindex": noindex, "image": None},
    }


def collection_sitemap_entries():
    catalog = _catalog_page()
    if catalog is None or catalog.seo_noindex:
        return []
    inventory, model_pages = collection_inventory(), _model_pages()
    result = []
    for (make, model, part), group in inventory["groups"].items():
        model_page = model_pages.get(inventory["models"][(make, model)]["model"]["id"])
        if (inventory["parts"][part]["noindex"] or not group["index_years"]
                or (model_page and (not model_page.is_published or not model_page.catalog_enabled or model_page.page.seo_noindex))):
            continue
        for year in [None, *sorted(group["index_years"])]:
            lastmod = group["lastmod"] if year is None else group["year_lastmods"][year]
            matching_ids = group["product_ids"] if year is None else group["years"][year]
            locales = [locale for locale in LANGUAGES
                       if any(inventory["translated_labels"][pk].get(locale) for pk in matching_ids)]
            result.append({"loc": landing_path(make, model, part, year), "lastmod": lastmod, "locales": locales})
    return result

