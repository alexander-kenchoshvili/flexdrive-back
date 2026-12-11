from django.db import migrations


PAYMENT_DESCRIPTION = (
    "პროდუქტის შეძენა შეგიძლია სადებეტო ან საკრედიტო ბარათით, "
    "განვადებით ან თანხის გაყოფით."
)
GENERATED_DESCRIPTIONS = {
    "პროდუქტის შეძენა შეგიძლია სადებეტო ან საკრედიტო ბარათით.",
    "თუ თანხის ერთიანად გადახდა არ გსურს, შეგიძლია ისარგებლო ნაწილ-ნაწილ გადახდის შესაძლებლობით.",
}


def update_payment_card(apps, schema_editor):
    ContentItem = apps.get_model("pages", "ContentItem")
    cards = ContentItem.objects.using(schema_editor.connection.alias).filter(
        content__name="value_proposition_cards", position=2,
        title="ისარგებლე მოქნილი გადახდით",
    )
    if cards.count() > 1:
        raise RuntimeError("Duplicate payment cards; review content before updating.")
    cards.filter(description__in=GENERATED_DESCRIPTIONS).update(description=PAYMENT_DESCRIPTION)


class Migration(migrations.Migration):
    dependencies = [("pages", "0096_hero_slides")]
    operations = [migrations.RunPython(update_payment_card, migrations.RunPython.noop)]
