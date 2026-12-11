from django.db import migrations


CARDS = (
    (1, "შეკვეთა მარტივად იწყება",
     "საჭირო ავტონაწილს ირჩევ ონლაინ და შეკვეთის ნაბიჯები თავიდანვე გასაგებია, ზედმეტი დაბნეულობის გარეშე.",
     "შეარჩიე საჭირო ნაწილი", "მოძებნე ავტონაწილი ონლაინ და დაამატე კალათაში."),
    (2, "რეგისტრაციის გარეშე",
     "თუ სწრაფად გჭირდება შეკვეთა, შეგიძლია პროცესი account-ის შექმნის გარეშე დაიწყო და დაასრულო.",
     "შეუკვეთე რეგისტრაციის გარეშე", "შეკვეთა შეგიძლია ანგარიშის შექმნის გარეშეც დაასრულო."),
    (3, "გადახდა შენზეა მორგებული",
     "გადაიხადე საკრედიტო ან სადებეტო ბარათით უსაფრთხოდ და სწრაფად.",
     "აირჩიე გადახდის მეთოდი", "გადაიხადე ბარათით, განვადებით ან თანხის გაყოფით."),
    (4, "მიწოდება წინასწარ გასაგებია",
     "შეკვეთამდე ხედავ მიწოდების პირობებს, რომ იცოდე როდის და როგორ მიიღებ საჭირო ნაწილს.",
     "წინასწარ ნახე მიწოდების პირობები",
     "შეკვეთის დასრულებამდე გაეცანი მიწოდების ღირებულებასა და პირობებს."),
)


def update_cards(apps, schema_editor):
    ContentItem = apps.get_model("pages", "ContentItem")
    items = ContentItem.objects.using(schema_editor.connection.alias).filter(content__name="order_confidence_cards")
    changes = []
    for position, old_title, old_description, title, description in CARDS:
        matches = list(items.filter(position=position))
        if len(matches) > 1:
            raise RuntimeError("Duplicate order-confidence card positions; review before updating.")
        if not matches:
            continue
        item = matches[0]
        updates = {}
        if item.title == old_title:
            updates["title"] = title
        if item.description == old_description:
            updates["description"] = description
        if updates:
            changes.append((item.pk, updates))
    for pk, updates in changes:
        items.filter(pk=pk).update(**updates)


class Migration(migrations.Migration):
    dependencies = [("pages", "0097_value_proposition_payment_methods")]
    operations = [migrations.RunPython(update_cards, migrations.RunPython.noop)]
