import hashlib
import json
from pathlib import Path

from django.db import migrations


def merge_translations(row, fields, database, metadata=None):
    translations = {language: dict(copy) for language, copy in row.home_translations.items()}
    for field, translation in fields.items():
        source = getattr(metadata if field.startswith("seo_") else row, field) or ""
        if hashlib.sha256(source.encode()).hexdigest() != translation["source_digest"]:
            continue
        for language in ("en", "ru"):
            translations.setdefault(language, {}).setdefault(field, translation[language])
    if translations != row.home_translations:
        type(row).objects.using(database).filter(pk=row.pk).update(home_translations=translations)


def seed_support_copy(apps, schema_editor, copy_filename="support_page_copy_0107.json"):
    component = apps.get_model("pages", "Component")
    item = apps.get_model("pages", "ContentItem")
    database = schema_editor.connection.alias
    copy_file = Path(__file__).with_name(copy_filename)
    pages = json.loads(copy_file.read_text(encoding="utf-8"))
    for slug, copy in pages.items():
        for row in component.objects.using(database).select_related("page").filter(
            page__slug=slug, component_type__name=copy["component_type"], enabled=True
        ):
            merge_translations(row, copy["component"], database, metadata=row.page)
            if row.content_id is not None:
                for entry in item.objects.using(database).filter(
                    content_id=row.content_id, title__in=copy["items"]
                ):
                    merge_translations(entry, copy["items"][entry.title], database)


class Migration(migrations.Migration):
    dependencies = [("pages", "0106_account_page_translations")]
    operations = [migrations.RunPython(seed_support_copy, migrations.RunPython.noop)]
