from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("pages", "0103_hero_translations")]
    operations = [
        migrations.AddField(
            model_name="page", name="menu_name_en",
            field=models.CharField("მენიუს სახელი (EN)", max_length=255, blank=True, default=""),
        ),
        migrations.AddField(
            model_name="page", name="menu_name_ru",
            field=models.CharField("მენიუს სახელი (RU)", max_length=255, blank=True, default=""),
        ),
    ]
