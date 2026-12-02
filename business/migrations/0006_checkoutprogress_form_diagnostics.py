from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("business", "0005_checkoutprogress_device_type")]

    operations = [migrations.AddField(
        model_name="checkoutprogress", name="form_diagnostics",
        field=models.JSONField(blank=True, default=dict),
    )]
