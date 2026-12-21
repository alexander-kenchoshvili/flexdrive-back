from django.db import migrations


# The Georgian source travels with each translation so a site with different
# copy can provide its own translation in admin.
COMPONENT_COPY = {
    "login": {
        "title": ("შედით თქვენს Flex[[Drive]] ანგარიშში", "Sign in to your Flex[[Drive]] account", "Войдите в аккаунт Flex[[Drive]]"),
        "subtitle": (
            "მართეთ შეკვეთები, სურვილების სია და მიწოდების მონაცემები ერთ ადგილას.",
            "Manage your orders, wishlist, and delivery details in one place.",
            "Управляйте заказами, избранным и данными доставки в одном месте.",
        ),
        "button_text": ("FlexDrive ანგარიში", "FlexDrive account", "Аккаунт FlexDrive"),
    },
    "register": {
        "title": ("შექმენი Flex[[Drive]] ანგარიში", "Create a Flex[[Drive]] account", "Создайте аккаунт Flex[[Drive]]"),
        "subtitle": (
            "შეინახე შეკვეთები, სურვილების სია და მიწოდების მონაცემები ერთ პროფილში.",
            "Keep your orders, wishlist, and delivery details in one account.",
            "Храните заказы, избранное и данные доставки в одном аккаунте.",
        ),
        "button_text": ("FlexDrive პროფილი", "FlexDrive account", "Аккаунт FlexDrive"),
    },
}

ITEM_COPY = {
    "login": [
        (
            ("შეკვეთების კონტროლი", "Track your orders", "Отслеживание заказов"),
            (
                "ნახე მიმდინარე სტატუსები და წინა შეკვეთები ერთ ადგილას.",
                "See your order status and order history in one place.",
                "Проверяйте статусы и историю заказов в одном месте.",
            ),
        ),
        (
            ("რჩეულები და კალათა", "Wishlist and cart", "Избранное и корзина"),
            (
                "ნახე შენახული ნაწილები და გააგრძელე შეკვეთა იქიდან, სადაც გაჩერდი.",
                "Find your saved parts and pick up where you left off.",
                "Откройте сохранённые детали и продолжите оформление заказа.",
            ),
        ),
    ],
    "register": [
        (
            ("შენახული მონაცემები", "Saved details", "Сохранённые данные"),
            (
                "შეკვეთის გაფორმებისას საკონტაქტო და მიწოდების ინფორმაცია ავტომატურად შეივსება.",
                "Your contact and delivery details are filled in automatically at checkout.",
                "При оформлении заказа контактные данные и адрес доставки заполняются автоматически.",
            ),
        ),
        (
            ("შეკვეთების ისტორია", "Order history", "История заказов"),
            (
                "ყველა შეკვეთა და მიმდინარე სტატუსი შენს პროფილში დაგხვდება.",
                "Find all your orders and their current status in your account.",
                "Все заказы и их текущие статусы доступны в личном кабинете.",
            ),
        ),
        (
            ("სურვილების სია", "Wishlist", "Избранное"),
            (
                "შეინახე საჭირო ნაწილები და ყიდვამდე მარტივად დაუბრუნდი.",
                "Save the parts you need and find them again when you’re ready to buy.",
                "Сохраняйте нужные детали, чтобы легко найти их перед покупкой.",
            ),
        ),
    ],
}


def merge_copy(row, source, database):
    copy = {locale: dict(values) for locale, values in row.home_translations.items()}
    for field, (georgian, english, russian) in source.items():
        if getattr(row, field) == georgian:
            key = "buttonText" if field == "button_text" else field
            for locale, text in (("en", english), ("ru", russian)):
                copy.setdefault(locale, {}).setdefault(key, text)
    if copy != row.home_translations:
        type(row).objects.using(database).filter(pk=row.pk).update(home_translations=copy)


def seed_account_copy(apps, schema_editor):
    component = apps.get_model("pages", "Component")
    item = apps.get_model("pages", "ContentItem")
    database = schema_editor.connection.alias
    for slug, copy in COMPONENT_COPY.items():
        for row in component.objects.using(database).filter(
            page__slug=slug, component_type__name={"login": "Login", "register": "RegisterForm"}[slug]
        ):
            merge_copy(row, copy, database)
            if row.content_id is None:
                continue
            for title, description in ITEM_COPY[slug]:
                for entry in item.objects.using(database).filter(content_id=row.content_id, title=title[0]):
                    merge_copy(entry, {"title": title, "description": description}, database)


class Migration(migrations.Migration):
    dependencies = [("pages", "0105_home_translations")]
    operations = [migrations.RunPython(seed_account_copy, migrations.RunPython.noop)]
