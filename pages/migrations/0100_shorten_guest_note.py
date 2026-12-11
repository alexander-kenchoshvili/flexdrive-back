from django.db import migrations


OLD_DESCRIPTION = (
    "შეკვეთას ასრულებ ანგარიშის შექმნის გარეშე. სტატუსს მიიღებ SMS-ით ან "
    "ოპერატორისგან. [[დარეგისტრირდი]], თუ გინდა შეკვეთების ისტორია და Wishlist შეინახო."
)
DESCRIPTION = "[[დარეგისტრირდი]], თუ გინდა შეკვეთების ისტორია და Wishlist შეინახო."


def shorten_guest_note(apps, schema_editor):
    ContentItem = apps.get_model("pages", "ContentItem")
    notes = ContentItem.objects.using(schema_editor.connection.alias).filter(
        content__name="how_it_works_main", content_type="guest_card", position=200)
    if notes.count() > 1:
        raise RuntimeError("Duplicate guest notes; review before updating.")
    notes.filter(description=OLD_DESCRIPTION).update(description=DESCRIPTION)


class Migration(migrations.Migration):
    dependencies = [("pages", "0099_how_it_works_guest_copy")]
    operations = [migrations.RunPython(shorten_guest_note, migrations.RunPython.noop)]
