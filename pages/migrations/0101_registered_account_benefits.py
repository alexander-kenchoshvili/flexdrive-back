from django.db import migrations


CARDS = (
    (500, {"შედი ანგარიშში"}, "შენახული მონაცემებით checkout უფრო სწრაფად სრულდება.",
     "სასურველი ნაწილების შენახვა", "შეინახე ნაწილები Wishlist-ში და დაუბრუნდი მათ, როცა დაგჭირდება."),
    (501, {"გამოიყენე Wishlist", "გამოიყენე Wishlist და ისტორია"}, "დაიმახსოვრე ნაწილები ან ხელახლა შეუკვეთე წინა არჩევანი.",
     "შენახული მისამართები", "მომდევნო შეკვეთაზე გამოიყენე შენახული მისამართი ხელახლა შეყვანის გარეშე."),
    (502, {"დაასრულე Checkout სწრაფად"}, "მისამართი და საკონტაქტო ინფორმაცია უკვე მზად არის.",
     "შეკვეთის სტატუსის კონტროლი", "გადაამოწმე მიმდინარე შეკვეთის სტატუსი შენი ანგარიშიდან."),
    (503, {"სწრაფი Checkout", "აკონტროლე შეკვეთა"}, "ნახე შეკვეთის სტატუსი, მიწოდება და წინა შესყიდვები.",
     "შეკვეთების ისტორია", "ნახე წინა შეკვეთები და მათში შეძენილი ნაწილები ერთ სივრცეში."),
)


def update_registered_benefits(apps, schema_editor):
    ContentItem = apps.get_model("pages", "ContentItem")
    items = ContentItem.objects.using(schema_editor.connection.alias).filter(
        content__name="how_it_works_main", content_type="registered_step")
    changes = []
    for position, old_titles, old_description, title, description in CARDS:
        matches = list(items.filter(position=position))
        if len(matches) > 1:
            raise RuntimeError("Duplicate registered cards; review before updating.")
        if not matches:
            continue
        item = matches[0]
        updates = {}
        if item.title in old_titles:
            updates["title"] = title
        if item.description == old_description:
            updates["description"] = description
        if updates:
            changes.append((item.pk, updates))
    for pk, updates in changes:
        items.filter(pk=pk).update(**updates)


class Migration(migrations.Migration):
    dependencies = [("pages", "0100_shorten_guest_note")]
    operations = [migrations.RunPython(update_registered_benefits, migrations.RunPython.noop)]
