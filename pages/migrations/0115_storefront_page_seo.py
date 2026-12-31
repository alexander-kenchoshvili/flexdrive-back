from django.db import migrations


# Only replace known defaults. An editor's changes take precedence per field.
PREVIOUS = {
    "main": (
        "პრემიუმ ხარისხის ავტონაწილების ონლაინ მაღაზია საქართველოში",
        "შეიძინე ხარისხიანი ტაივანური ანალოგი ავტონაწილები FlexDrive-ზე. ონლაინ შეკვეთა და ბარათით გადახდა.",
        "შეიძინე ხარისხიანი ტაივანური ანალოგი ავტონაწილები FlexDrive-ზე. ონლაინ შეკვეთა, ნაღდი ან ბარათით გადახდა, ონლაინ განვადება და 0% ნაწილ-ნაწილ გადახდა.",
    ),
    "installments": (
        "ავტონაწილები განვადებით და თანხის გაყოფით | FlexDrive",
        "ავტონაწილები განვადებით ან თანხის გაყოფით — კრედო ბანკი და „დაყავი“. ონლაინ განაცხადი, შეკვეთა 150 ლარიდან მიწოდების ჩათვლით. გაეცანი პირობებს.",
    ),
    "payment-methods": (
        "გადახდის მეთოდები — ბარათი, განვადება და დაყავი | FlexDrive",
        "FlexDrive-ის გადახდის მეთოდები: ბარათით ონლაინ გადახდა, კრედო ბანკის განვადება და თანხის გაყოფა — „დაყავი“. გაეცანი შეძენის წესსა და პირობებს.",
    ),
}

COPY = {
    "main": {
        "ka": ("ავტონაწილები ონლაინ — ავტონაწილების მაღაზია საქართველოში | FlexDrive",
               "მოძებნე ავტონაწილები VIN კოდით, შეუკვეთე ონლაინ და თვალი ადევნე შეკვეთის სტატუსს. ისარგებლე ონლაინ განვადებით ან თანხის განაწილებით."),
        "en": ("Auto Parts Online in Georgia | FlexDrive",
               "Find car parts by VIN, order online and track your order. Explore installment financing and split payment options in Georgia."),
        "ru": ("Интернет-магазин автозапчастей в Грузии | FlexDrive",
               "Найдите автозапчасти по VIN, оформите заказ онлайн и отслеживайте его статус. Выберите рассрочку или оплату частями."),
    },
    "catalog": {
        "ka": ("ავტონაწილების კატალოგი — ძებნა მარკით, მოდელით და OEM კოდით | FlexDrive",
               "შეარჩიე ავტონაწილები მარკის, მოდელისა და გამოშვების წლის მიხედვით. მოძებნე ნაწილი VIN ან OEM კოდით, შეამოწმე ფასი და მარაგი."),
        "en": ("Auto Parts Catalog — Search by Make, Model or OEM Number | FlexDrive",
               "Browse car parts by make, model and year. Search by VIN or OEM number and check prices and availability."),
        "ru": ("Каталог автозапчастей по марке, модели и OEM-коду | FlexDrive",
               "Подберите запчасти по марке, модели и году выпуска автомобиля. Найдите деталь по VIN или OEM-коду, проверьте цену и наличие."),
    },
    "installments": {
        "ka": ("ავტონაწილები განვადებით — ონლაინ განვადება და „დაყავი“ | FlexDrive",
               "შეადარე კრედო ბანკის განვადებისა და თანხის განაწილების სერვისის „დაყავი“ პირობები. გაიგე, როგორ შეავსო განაცხადი ონლაინ."),
        "en": ("Car Parts on Installments and Split Payments | FlexDrive",
               "Compare Credo Bank installment financing and split payments for auto parts. Review the terms and learn how to apply online."),
        "ru": ("Автозапчасти в рассрочку и оплата частями | FlexDrive",
               "Сравните условия рассрочки и оплаты частями от Credo Bank при покупке автозапчастей. Узнайте, как подать заявку онлайн."),
    },
    "payment-methods": {
        "ka": ("გადახდის მეთოდები — ბარათი, განვადება და „დაყავი“ | FlexDrive",
               "გაიგე, როგორ გადაიხადო ავტონაწილების საფასური ბარათით, როგორ მუშაობს კრედო ბანკის ონლაინ განვადება და როგორ გაყო თანხა რამდენიმე გადასახადად."),
        "en": ("Payment Methods for Auto Parts | FlexDrive",
               "Learn how to pay by card, finance your order with Credo Bank or split your payment when buying auto parts online."),
        "ru": ("Способы оплаты автозапчастей | FlexDrive",
               "Узнайте, как оплатить заказ картой, оформить онлайн-рассрочку в Credo Bank или разделить сумму покупки на несколько платежей."),
    },
}


def seed(apps, schema_editor):
    pages = apps.get_model("pages", "Page").objects.using(schema_editor.connection.alias)
    for page in pages.select_for_update().filter(slug__in=COPY):
        changes = {}
        for lang, texts in COPY[page.slug].items():
            suffix = "" if lang == "ka" else "_" + lang
            for key, text in zip(("title", "description"), texts):
                field = f"seo_{key}{suffix}"
                current = (getattr(page, field) or "").strip()
                if current != text and (not current or (lang == "ka" and current in PREVIOUS.get(page.slug, ()))):
                    changes[field] = text
        if changes:
            pages.filter(pk=page.pk).update(**changes)


class Migration(migrations.Migration):
    dependencies = [("pages", "0114_seed_listing_seo")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
