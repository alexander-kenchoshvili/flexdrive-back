"""Snapshot of approved storefront metadata, independent of future template changes."""
import json
from pathlib import Path

from django.db import migrations
from django.db.models import Q


ALIASES = {
    "subaru": "სუბარუს", "volkswagen": "ფოლკსვაგენის", "mazda": "მაზდას", "toyota": "ტოიოტას",
    "honda": "ჰონდას", "ford": "ფორდის", "hyundai": "ჰიუნდაის", "nissan": "ნისანის",
    "kia": "კიას", "lexus": "ლექსუსის", "audi": "აუდის", "mitsubishi": "მიცუბიშის",
    "forester": "ფორესტერის", "outback": "აუთბექის", "impreza": "იმპრეზას", "crosstrek": "კროსტრეკის",
    "legacy": "ლეგასის", "jetta": "ჯეტას", "passat": "პასატის", "camry": "ქამრის", "corolla": "კოროლას",
}


def store(row, db, copy, old_titles, old_descriptions, **changes):
    for lang, suffix in (("ka", ""), ("en", "_en"), ("ru", "_ru")):
        for key, defaults in (("title", old_titles), ("description", old_descriptions)):
            field = "seo_" + key + suffix
            current = (getattr(row, field) or "").strip()
            if not current or (lang == "ka" and current in defaults):
                changes[field] = copy[lang][key]
    if changes:
        type(row).objects.using(db).filter(pk=row.pk).update(**changes)


def vehicle_copy(make, model=None, models=()):
    name = f"{make} {model}" if model else make
    alias = ALIASES.get((model or make).lower())
    title = f"{name} ნაწილები — {alias} ავტონაწილები" if alias else f"{name} ავტონაწილები — ფასი და შერჩევა"
    intro = f"{name} — {', '.join(models)}. " if models else ""
    return {
        "ka": {
            "title": title + " | FlexDrive",
            "description": f"{intro}{name} ნაწილები — შეარჩიე {'გამოშვების წლის' if model else 'მოდელისა და წლის'} მიხედვით, შეადარე ფასები და გადაამოწმე OEM კოდი FlexDrive-ზე.",
        },
        "en": {
            "title": f"{name} Auto Parts — Prices & Fitment | FlexDrive",
            "description": f"{intro}Find {name} parts by {'year' if model else 'model and year'}. Compare prices and check OEM numbers on FlexDrive.",
        },
        "ru": {
            "title": f"Запчасти для {name} — цены и подбор | FlexDrive",
            "description": f"{intro}Подберите запчасти для {name} по {'году выпуска' if model else 'модели и году выпуска'}. Сравните цены и проверьте OEM-коды на FlexDrive.",
        },
    }


def seed(apps, schema_editor):
    db = schema_editor.connection.alias
    categories = apps.get_model("catalog", "Category").objects.using(db)
    path = Path(__file__).with_name("category_seo_v1.json")
    snapshot = json.loads(path.read_text(encoding="utf-8"))
    active = set()
    pending = dict(categories.filter(is_active=True).values_list("pk", "parent_id"))
    while pending:
        children = {pk for pk, parent in pending.items() if parent is None or parent in active}
        if not children:
            break
        active.update(children)
        for pk in children:
            del pending[pk]
    for row in categories.filter(pk__in=active, slug__in=snapshot):
        data = snapshot[row.slug]
        if row.name != data["name"]:
            continue
        default = f"დაათვალიერე {row.name} კატეგორიის ხარისხიანი ავტონაწილები FlexDrive-ზე."
        visible = (row.seo_description or "").strip() or default
        store(row, db, data, {f"{row.name} — ავტონაწილები | FlexDrive", f"{row.name} კატეგორია"},
              {data["old"], default}, catalog_subtitle=visible if row.catalog_subtitle is None else row.catalog_subtitle)

    fitments = apps.get_model("catalog", "ProductFitment").objects.using(db).filter(
        product__status="published", product__category_id__in=active,
        vehicle_model__make__is_active=True, vehicle_model__is_active=True,
    ).filter(Q(engine__isnull=True) | Q(engine__is_active=True))
    for row in apps.get_model("pages", "VehicleMakePage").objects.using(db).select_related("vehicle_make"):
        name = row.vehicle_make.name
        models = fitments.filter(vehicle_model__make_id=row.vehicle_make_id).order_by(
            "vehicle_model__sort_order", "vehicle_model__name", "vehicle_model_id",
        ).values_list("vehicle_model__name", flat=True).distinct()[:5]
        store(row, db, vehicle_copy(name, models=list(models)), {f"{name} — ავტონაწილები | FlexDrive"},
              {f"{name} — ავტონაწილები FlexDrive-ზე. აირჩიე მოდელი და დააზუსტე გამოშვების წელი შესაბამისი ნაწილების შესარჩევად."})
    for row in apps.get_model("pages", "VehicleModelPage").objects.using(db).select_related("page", "vehicle_model__make"):
        model = row.vehicle_model
        name = f"{model.make.name} {model.name}"
        store(row.page, db, vehicle_copy(model.make.name, model.name), {f"{name} — ავტონაწილები | FlexDrive"},
              {f"იპოვე ავტონაწილები {name} მოდელისთვის FlexDrive-ზე. დააზუსტე გამოშვების წელი და კატეგორია შესაბამისი ნაწილების შესარჩევად."})


class Migration(migrations.Migration):
    dependencies = [("catalog", "0036_listing_seo"), ("pages", "0113_listing_seo")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
