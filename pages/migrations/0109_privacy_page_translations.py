from importlib import import_module

from django.db import migrations


def seed_privacy_copy(apps, schema_editor):
    seed = import_module("pages.migrations.0107_support_page_translations").seed_support_copy
    seed(apps, schema_editor, "privacy_page_copy_0109.json")


class Migration(migrations.Migration):
    dependencies = [("pages", "0108_contact_page_translations")]
    operations = [migrations.RunPython(seed_privacy_copy, migrations.RunPython.noop)]
