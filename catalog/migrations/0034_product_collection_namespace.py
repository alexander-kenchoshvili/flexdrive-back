from django.db import migrations, models


def preserve_existing_keys(apps, schema_editor):
    Product = apps.get_model("catalog", "Product")
    Category = apps.get_model("catalog", "Category")
    alias = schema_editor.connection.alias
    # Preserve the exact category slug used by the deployed /parts/ key formula.
    # Do not call live Product.save(), change timestamps, or recalculate prices/SKUs.
    for pk, slug in Category.objects.using(alias).values_list("pk", "slug"):
        Product.objects.using(alias).filter(category_id=pk, collection_namespace="").update(collection_namespace=slug)


class Migration(migrations.Migration):
    dependencies = [("catalog", "0033_product_crossmotors_safety_reserve_disabled")]
    operations = [
        migrations.SeparateDatabaseAndState(
            # In-place column addition preserves the PostgreSQL-only trigram
            # indexes which SQLite cannot recreate during a table rebuild.
            database_operations=[migrations.RunSQL(
                "ALTER TABLE catalog_product ADD COLUMN collection_namespace varchar(255) NOT NULL DEFAULT ''",
                "ALTER TABLE catalog_product DROP COLUMN collection_namespace",
            )],
            state_operations=[migrations.AddField(model_name="product", name="collection_namespace",
                field=models.CharField(blank=True, default="", db_default="", editable=False, max_length=255))],
        ),
        migrations.RunPython(preserve_existing_keys, migrations.RunPython.noop),
    ]
