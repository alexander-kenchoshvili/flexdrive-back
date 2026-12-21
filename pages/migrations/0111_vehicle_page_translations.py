from django.db import migrations


MODEL_SUBTITLE = "ყველა წლოვანების ნაწილები. ზუსტი თავსებადობისთვის აირჩიე შენი ავტომობილის გამოშვების წელი."


def add_copy(row, translations, database):
    merged = {language: dict(copy) for language, copy in row.home_translations.items()}
    for language, fields in translations.items():
        for name, value in fields.items():
            merged.setdefault(language, {}).setdefault(name, value)
    if merged != row.home_translations:
        type(row).objects.using(database).filter(pk=row.pk).update(home_translations=merged)


def seed_vehicle_copy(apps, schema_editor):
    database = schema_editor.connection.alias
    component = apps.get_model("pages", "Component")
    item = apps.get_model("pages", "ContentItem")
    for row in component.objects.using(database).filter(
        page__slug="vehicles", component_type__name="VehicleBrandSwiper", enabled=True
    ):
        if row.title == "ნაწილები მარკის მიხედვით":
            add_copy(row, {"en": {"title": "Parts by make"}, "ru": {"title": "Запчасти по марке"}}, database)
        if row.content_id is None:
            continue
        for entry in item.objects.using(database).filter(content_id=row.content_id, content_type="vehicle_brand"):
            if entry.description == f"{entry.title}-სთვის შერჩეული ავტონაწილები.":
                add_copy(entry, {
                    "en": {"description": f"Auto parts selected for {entry.title} vehicles."},
                    "ru": {"description": f"Подборка автозапчастей для автомобилей {entry.title}."},
                }, database)

    model_page = apps.get_model("pages", "VehicleModelPage")
    for landing in model_page.objects.using(database).select_related("vehicle_model__make"):
        model = landing.vehicle_model
        name = f"{model.make.name} {model.name}"
        for row in component.objects.using(database).filter(
            page_id=landing.page_id, component_type__name="ProductCatalog", enabled=True
        ):
            english = {}
            russian = {}
            if row.title == f"{name} — ავტონაწილები":
                english["title"] = f"Auto parts for {name}"
                russian["title"] = f"Автозапчасти для {name}"
            if row.subtitle == MODEL_SUBTITLE:
                english["subtitle"] = "Parts for all model years. Select your vehicle's year to check fitment."
                russian["subtitle"] = "Запчасти для всех годов выпуска. Укажите год выпуска вашего автомобиля, чтобы проверить совместимость."
            if english or russian:
                add_copy(row, {"en": english, "ru": russian}, database)


class Migration(migrations.Migration):
    dependencies = [("pages", "0110_terms_page_translations")]
    operations = [migrations.RunPython(seed_vehicle_copy, migrations.RunPython.noop)]
