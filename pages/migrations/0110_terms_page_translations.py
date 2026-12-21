from importlib import import_module

from django.db import migrations


def seed_terms_copy(apps, schema_editor):
    seed = import_module("pages.migrations.0107_support_page_translations").seed_support_copy
    seed(apps, schema_editor, "terms_page_copy_0110.json")


class Migration(migrations.Migration):
    dependencies = [("pages", "0109_privacy_page_translations")]
    operations = [migrations.RunPython(seed_terms_copy, migrations.RunPython.noop)]
