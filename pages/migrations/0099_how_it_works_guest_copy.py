from django.db import migrations


OLD_SUBTITLE = "სწრაფი checkout სტუმრისთვის ან სრული კონტროლი ავტორიზებული მომხმარებლისთვის - ორივე გზით შეკვეთა მარტივად სრულდება."
SUBTITLE = "შეუკვეთე როგორც სტუმარმა ან გამოიყენე ანგარიში დამატებითი შესაძლებლობებისთვის."
STEPS = (
    (100, {"იპოვე საჭირო ნაწილი"}, {"მოძებნე კატეგორიით, ბრენდით ან ნაწილის დასახელებით."},
     "მოძებნე საჭირო ნაწილი", "მოძებნე კატეგორიის, ავტომობილის ან ნაწილის დასახელების მიხედვით."),
    (101, {"აირჩიე ყიდვის გზა", "დაამატე კალათაში"},
     {"ერთი ნივთისთვის გამოიყენე ახლავე ყიდვა, რამდენიმე ნაწილისთვის კი კალათაში შეაგროვე.", "გადაამოწმე ფასი, რაოდენობა და ხელმისაწვდომობა."},
     "აირჩიე ყიდვის გზა", "გამოიყენე „ახლავე იყიდე“ ან დაამატე ნაწილები კალათაში."),
    (102, {"შეავსე მონაცემები"}, {"მიუთითე სახელი, ტელეფონი და მიწოდების დეტალები."},
     "შეავსე მონაცემები", "მიუთითე სახელი, ტელეფონის ნომერი და მიწოდების მისამართი."),
    (103, {"შეკვეთის შემოწმება", "დაადასტურე შეკვეთა"},
     {"პროდუქტის ყიდვის შემდეგ მიიღებ შეკვეთის ნომერს, რისი მეშვეობითაც შეგიძლია გადაამოწმო შენი შეკვეთის სტატუსი.", "შეკვეთის სტატუსს მიიღებ SMS-ით ან ოპერატორისგან."},
     "მიიღე შეკვეთის ნომერი", "დასრულების შემდეგ მიღებული ნომრით გადაამოწმე შეკვეთის სტატუსი."),
)


def update_guest_copy(apps, schema_editor):
    alias = schema_editor.connection.alias
    Component = apps.get_model("pages", "Component")
    ContentItem = apps.get_model("pages", "ContentItem")
    items = ContentItem.objects.using(alias).filter(content__name="how_it_works_main", content_type="guest_step")
    changes = []
    for position, old_titles, old_descriptions, title, description in STEPS:
        matches = list(items.filter(position=position))
        if len(matches) > 1:
            raise RuntimeError("Duplicate guest step positions; review before updating.")
        if not matches:
            continue
        item = matches[0]
        updates = {}
        if item.title in old_titles:
            updates["title"] = title
        if item.description in old_descriptions:
            updates["description"] = description
        if updates:
            changes.append((item.pk, updates))
    components = Component.objects.using(alias).filter(
        page__slug="main", component_type__name="HowItWorks", content__name="how_it_works_main")
    if components.count() > 1:
        raise RuntimeError("Duplicate HowItWorks components; review before updating.")
    for pk, updates in changes:
        items.filter(pk=pk).update(**updates)
    components.filter(subtitle=OLD_SUBTITLE).update(subtitle=SUBTITLE)


class Migration(migrations.Migration):
    dependencies = [("pages", "0098_order_confidence_concise_copy")]
    operations = [migrations.RunPython(update_guest_copy, migrations.RunPython.noop)]
