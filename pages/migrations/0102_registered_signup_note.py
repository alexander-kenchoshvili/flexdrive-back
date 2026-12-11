from django.db import migrations


OLD_TITLE = "Wishlist და განმეორებითი არჩევანი"
OLD_DESCRIPTION = "შეინახე ხშირად საჭირო ნაწილები და დაბრუნდი მათთან მოგვიანებით."
TITLE = "ჯერ არ გაქვს ანგარიში?"
DESCRIPTION = "[[დარეგისტრირდი]] და გამოიყენე ანგარიშის ყველა უპირატესობა."


def update_signup_note(apps, schema_editor):
    ContentItem = apps.get_model("pages", "ContentItem")
    notes = ContentItem.objects.using(schema_editor.connection.alias).filter(
        content__name="how_it_works_main", content_type="registered_card", position=700)
    if notes.count() > 1:
        raise RuntimeError("Duplicate registered signup notes; review before updating.")
    item = notes.first()
    if item is None:
        return
    updates = {}
    if item.title == OLD_TITLE:
        updates["title"] = TITLE
    if item.description == OLD_DESCRIPTION:
        updates["description"] = DESCRIPTION
    if updates:
        notes.filter(pk=item.pk).update(**updates)


class Migration(migrations.Migration):
    dependencies = [("pages", "0101_registered_account_benefits")]
    operations = [migrations.RunPython(update_signup_note, migrations.RunPython.noop)]
