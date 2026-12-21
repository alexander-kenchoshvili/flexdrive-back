from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("pages", "0102_registered_signup_note")]
    operations = [
        migrations.AddField(
            model_name="component", name="hero_translations",
            field=models.JSONField(default=dict, blank=True, editable=False),
        ),
        migrations.AddField(
            model_name="heroslide", name="hero_translations",
            field=models.JSONField(default=dict, blank=True, editable=False),
        ),
    ]
