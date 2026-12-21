import pages.home_copy
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("pages", "0104_localized_menu_names")]
    operations = [
        migrations.AddField(
            model_name=model, name="home_translations",
            field=models.JSONField("მთავარი გვერდის თარგმანები", default=dict, blank=True,
                                   validators=[pages.home_copy.validate_home_translations]),
        )
        for model in ("component", "contentitem", "footersettings")
    ]
