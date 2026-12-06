from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [("pages", "0090_vehicle_make_page")]
    operations = [migrations.CreateModel(
        name="VehicleModelImage",
        fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("image", models.ImageField(blank=True, upload_to="vehicles/models/", verbose_name="მოდელის ფოტო")),
            ("updated_at", models.DateTimeField(auto_now=True)),
            ("vehicle_model", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="page_image", to="catalog.vehiclemodel")),
        ],
        options={"ordering": ("vehicle_model__make__name", "vehicle_model__name")},
    )]
