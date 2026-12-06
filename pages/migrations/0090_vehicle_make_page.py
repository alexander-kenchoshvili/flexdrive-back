from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("pages", "0089_index_customer_information_pages"),
        ("catalog", "0033_product_crossmotors_safety_reserve_disabled"),
    ]

    operations = [
        migrations.CreateModel(
            name="VehicleMakePage",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("is_published", models.BooleanField(default=False)),
                ("seo_title", models.CharField(blank=True, max_length=255)),
                ("seo_description", models.TextField(blank=True)),
                ("seo_noindex", models.BooleanField(default=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("content_item", models.OneToOneField(limit_choices_to={"content__name": "vehicle_brand_cards"}, on_delete=django.db.models.deletion.CASCADE, related_name="vehicle_make_page", to="pages.contentitem")),
                ("route_page", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="vehicle_make_pages", to="pages.page")),
                ("vehicle_make", models.OneToOneField(on_delete=django.db.models.deletion.PROTECT, related_name="landing_page", to="catalog.vehiclemake")),
            ],
            options={"ordering": ("vehicle_make__sort_order", "vehicle_make__name")},
        ),
    ]
