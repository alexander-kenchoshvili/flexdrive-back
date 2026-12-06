from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [("pages", "0091_vehicle_model_image")]
    operations = [migrations.CreateModel(
        name="VehicleModelPeriod",
        fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("year_from", models.PositiveSmallIntegerField()),
            ("year_to", models.PositiveSmallIntegerField(blank=True, null=True, help_text="ცარიელი — მიმდინარე პერიოდი")),
            ("image", models.ImageField(blank=True, upload_to="vehicles/periods/", verbose_name="პერიოდის ფოტო")),
            ("is_active", models.BooleanField(default=True)),
            ("sort_order", models.PositiveIntegerField(default=0)),
            ("reference_url", models.URLField(blank=True)),
            ("updated_at", models.DateTimeField(auto_now=True)),
            ("vehicle_model", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="page_periods", to="catalog.vehiclemodel")),
        ],
        options={"ordering": ("sort_order", "vehicle_model__name", "year_from", "id"),
            "constraints": [models.CheckConstraint(condition=models.Q(year_from__gte=1900, year_from__lte=2100) & (models.Q(year_to__isnull=True) | models.Q(year_to__gte=models.F("year_from"), year_to__lte=2100)), name="pages_vehicle_period_years_valid")]},
    )]
