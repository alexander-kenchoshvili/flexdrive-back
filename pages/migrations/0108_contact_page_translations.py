import json
from importlib import import_module
from pathlib import Path

from django.db import migrations


def seed_contact_copy(apps, schema_editor):
    component = apps.get_model("pages", "Component")
    item = apps.get_model("pages", "ContentItem")
    database = schema_editor.connection.alias
    merge = import_module("pages.migrations.0107_support_page_translations").merge_translations
    copy = json.loads(Path(__file__).with_name("contact_page_copy_0108.json").read_text(encoding="utf-8"))
    for row in component.objects.using(database).select_related("page").filter(
        page__slug="contact", component_type__name="Contact", enabled=True
    ):
        merge(row, copy["metadata"], database, metadata=row.page)
        if row.content_id is None:
            continue
        for entry in item.objects.using(database).filter(content_id=row.content_id):
            fields = copy["items"].get(entry.content_type, {}).get(entry.title)
            if fields:
                merge(entry, fields, database)


class Migration(migrations.Migration):
    dependencies = [("pages", "0107_support_page_translations")]
    operations = [migrations.RunPython(seed_contact_copy, migrations.RunPython.noop)]
