from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [("pages", "0092_vehicle_model_period")]
    operations = [migrations.CreateModel(
        name="VehicleModelPage",
        fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("is_published", models.BooleanField(default=False)),
            ("updated_at", models.DateTimeField(auto_now=True)),
            ("page", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="vehicle_model_page", to="pages.page")),
            ("vehicle_model", models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, related_name="catalog_page", to="catalog.vehiclemodel")),
        ],
    )]
