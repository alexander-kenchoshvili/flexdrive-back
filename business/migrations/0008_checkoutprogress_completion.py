from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("business", "0007_checkoutprogress_form_snapshot")]
    operations = [
        migrations.AddField(model_name="checkoutprogress", name="completed_at", field=models.DateTimeField(blank=True, null=True)),
        migrations.AddField(model_name="checkoutprogress", name="closed_at", field=models.DateTimeField(blank=True, null=True)),
        migrations.AddField(model_name="checkoutprogress", name="context_id", field=models.UUIDField(blank=True, null=True, db_index=True)),
        migrations.AddField(model_name="checkoutprogress", name="journey_key", field=models.CharField(blank=True, default="", max_length=64, db_index=True)),
        migrations.AlterField(model_name="checkoutprogress", name="basket_key", field=models.CharField(max_length=64, db_index=True)),
    ]
