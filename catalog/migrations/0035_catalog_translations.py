import catalog.localization
from django.db import migrations, models


class AddCatalogTranslations(migrations.AddField):
    def database_forwards(self, app_label, schema_editor, from_state, to_state):
        if schema_editor.connection.vendor != "sqlite":
            return super().database_forwards(app_label, schema_editor, from_state, to_state)
        model = to_state.apps.get_model(app_label, self.model_name)
        table = schema_editor.quote_name(model._meta.db_table)
        # A direct SQLite addition preserves the table and avoids recreating PostgreSQL-only GIN indexes.
        schema_editor.execute(
            f"ALTER TABLE {table} ADD COLUMN catalog_translations text NOT NULL DEFAULT '{{}}' "
            "CHECK (JSON_VALID(catalog_translations))"
        )

    def database_backwards(self, app_label, schema_editor, from_state, to_state):
        if schema_editor.connection.vendor != "sqlite":
            return super().database_backwards(app_label, schema_editor, from_state, to_state)
        model = from_state.apps.get_model(app_label, self.model_name)
        table = schema_editor.quote_name(model._meta.db_table)
        schema_editor.execute(f"ALTER TABLE {table} DROP COLUMN catalog_translations")


class Migration(migrations.Migration):
    dependencies = [("catalog", "0034_product_collection_namespace")]
    operations = [
        AddCatalogTranslations(
            model_name=model, name="catalog_translations",
            field=models.JSONField(label, blank=True, default=dict,
                                   validators=[catalog.localization.validate_catalog_translations]),
        )
        for model, label in (("category", "კატეგორიის თარგმანები"), ("product", "პროდუქტის თარგმანები"))
    ]
