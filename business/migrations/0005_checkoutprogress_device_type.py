from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("business", "0004_cart_addition")]

    operations = [migrations.AddField(
        model_name="checkoutprogress",
        name="device_type",
        field=models.CharField(
            choices=[("mobile", "ტელეფონი"), ("tablet", "ტაბლეტი"),
                     ("desktop", "კომპიუტერი (ლეპტოპი / დესკტოპი)"), ("unknown", "უცნობია")],
            default="unknown", max_length=8,
        ),
    )]
