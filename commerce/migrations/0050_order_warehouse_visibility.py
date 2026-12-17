from django.db import migrations, models


def create_warehouse_group(apps, schema_editor):
    Group = apps.get_model("auth", "Group")
    Group.objects.using(schema_editor.connection.alias).get_or_create(name="Warehouse fulfillment")


class Migration(migrations.Migration):
    dependencies = [
        ("auth", "0012_alter_user_first_name_max_length"),
        ("commerce", "0049_manual_bank_transfer_orders"),
    ]

    operations = [
        migrations.AddField(
            model_name="order",
            name="show_in_warehouse",
            field=models.BooleanField("საწყობისთვის ჩვენება", default=False, db_default=False),
        ),
        migrations.RunPython(create_warehouse_group, migrations.RunPython.noop),
    ]
