"""Owner-approved financing content, using the existing CMS and SEO pipeline."""
from django.db import migrations
from django.db.models import F


SLUG = "installments"
TITLE = "ავტონაწილები განვადებით და თანხის გაყოფით"
SEO_DESCRIPTION = "ავტონაწილები განვადებით ან თანხის გაყოფით — კრედო ბანკი და „დაყავი“. ონლაინ განაცხადი, შეკვეთა 150 ლარიდან მიწოდების ჩათვლით. გაეცანი პირობებს."
SUBTITLE = (
    "შეარჩიე საჭირო ავტონაწილები და გადაიხადე ეტაპობრივად — კრედო ბანკის განვადებით ან „დაყავით“. "
    "განაცხადს ონლაინ, შეკვეთის გაფორმებისას ავსებ."
)
MINIMUM = "შეკვეთის ჯამური ღირებულება, მიწოდების ჩათვლით, მინიმუმ 150 ლარი უნდა იყოს."
SECTIONS = (
    ("credo-installment", "კრედო ბანკის განვადება",
     "ავტონაწილების ღირებულება გადაიხადე ეტაპობრივად, ბანკთან შეთანხმებული გრაფიკით.",
     "<p>შეკვეთის გაფორმებისას აირჩიე „კრედოს განვადება“. კრედოს გვერდზე გაეცნობი შენთვის ხელმისაწვდომ ვადას, გადასახდელ თანხასა და პირობებს.</p>"
     "<p>საპროცენტო განაკვეთი, შესაძლო საკომისიო და დაფინანსების დამტკიცება განისაზღვრება ბანკის მიერ. პირობებს დადასტურებამდე გაეცანი.</p>"),
    ("credo-dayavi", "თანხის გაყოფა — „დაყავი“",
     "შეკვეთის თანხა გაანაწილე რამდენიმე გადახდაზე კრედოს სერვისით „დაყავი“.",
     "<p>შეკვეთის გაფორმებისას აირჩიე „დაყავი“ და მიჰყევი ბანკის ინსტრუქციას. გადახდების რაოდენობა, გრაფიკი და შენთვის მოქმედი პირობები კრედოს გვერდზე გამოჩნდება.</p>"
     "<p>ეს განვადებისგან ცალკე არჩევანია. საბოლოო პირობებსა და დამტკიცებას ბანკი განსაზღვრავს.</p>"),
    ("how-to-buy", "როგორ შევიძინო?",
     "სასურველი მეთოდი შეკვეთის გაფორმებისას აირჩიე.",
     "<ol><li>შეარჩიე ავტონაწილი და დააჭირე „ახლავე ყიდვას“ ან დაამატე კალათაში.</li>"
     "<li>შეავსე მყიდველისა და მიწოდების მონაცემები. გადახდის მეთოდებში აირჩიე „კრედოს განვადება“ ან „დაყავი“.</li>"
     "<li>გადადიხარ ბანკის გვერდზე: გაეცანი პირობებს და დაასრულე განაცხადი ბანკის ინსტრუქციით.</li></ol>"
     "<p>ბანკის გვერდზე გადასვლა ან განაცხადის შევსება ჯერ კიდევ არ ნიშნავს დაფინანსების დამტკიცებას. შეკვეთის სტატუსს ნახავ საიტზე.</p>"),
    ("conditions", "რა უნდა ვიცოდე წინასწარ?", MINIMUM,
     f"<p>{MINIMUM} ეს შეკვეთის ჯამზე ვრცელდება და არა მხოლოდ ერთი ნაწილის ფასზე.</p>"
     "<p>დაფინანსების დამტკიცებას, ვადას, საპროცენტო განაკვეთსა და შესაძლო საკომისიოს ბანკი განსაზღვრავს. საბოლოო პირობები ბანკის გვერდზე, დადასტურებამდე გამოჩნდება.</p>"
     "<p>შეკვეთის გაფორმებისას იხელმძღვანელე იმ გადახდის მეთოდებით, რომლებიც იმ მომენტში ხელმისაწვდომია.</p>"
     '<p>სხვა ვარიანტები ნახე <a href="/payment-methods">გადახდის მეთოდების გვერდზე</a>. შეკვეთის გაუქმებისა და დაბრუნების შესახებ წაიკითხე <a href="/returns">დაბრუნების წესები</a>.</p>'),
)
PAYMENT_SUBTITLE = "გადაიხადე საბანკო ბარათით, კრედო ბანკის განვადებით ან თანხის გაყოფის სერვისით „დაყავი“. სასურველ მეთოდს შეკვეთის გაფორმებისას ირჩევ."
PAYMENT_DESCRIPTION = "FlexDrive-ის გადახდის მეთოდები: ბარათით ონლაინ გადახდა, კრედო ბანკის განვადება და თანხის გაყოფა — „დაყავი“. გაეცანი შეძენის წესსა და პირობებს."


def add_financing_information(apps, schema_editor):
    alias = schema_editor.connection.alias
    Page = apps.get_model("pages", "Page")
    Component = apps.get_model("pages", "Component")
    ComponentType = apps.get_model("pages", "ComponentType")
    Content = apps.get_model("pages", "Content")
    Item = apps.get_model("pages", "ContentItem")
    kind, _ = ComponentType.objects.using(alias).get_or_create(name="Financing")
    content, _ = Content.objects.using(alias).get_or_create(name="financing_sections")
    page, created = Page.objects.using(alias).get_or_create(slug=SLUG, defaults={
        "name": TITLE, "seo_title": f"{TITLE} | FlexDrive",
        "seo_description": SEO_DESCRIPTION,
        "seo_noindex": False, "seo_canonical_url": f"/{SLUG}",
        "show_in_menu": False, "show_in_footer": True,
        "footer_group": "help", "footer_order": 35, "footer_label": "განვადება და დაყავი",
    })
    if not created and not Component.objects.using(alias).filter(page_id=page.pk, component_type_id=kind.pk, content_id=content.pk).exists():
        raise RuntimeError("The financing route already belongs to a different CMS page.")
    Component.objects.using(alias).get_or_create(page_id=page.pk, component_type_id=kind.pk, defaults={
        "title": TITLE, "subtitle": SUBTITLE, "content_id": content.pk, "position": 10, "enabled": True,
    })
    for position, (slug, title, description, editor) in enumerate(SECTIONS, 1):
        Item.objects.using(alias).get_or_create(content_id=content.pk, slug=slug, defaults={
            "title": title, "description": description, "editor": editor,
            "position": position, "content_type": "financing_section",
        })
    payment = Page.objects.using(alias).get(slug="payment-methods")
    Page.objects.using(alias).filter(pk=payment.pk).update(
        seo_title="გადახდის მეთოდები — ბარათი, განვადება და დაყავი | FlexDrive",
        seo_description=PAYMENT_DESCRIPTION,
    )
    Component.objects.using(alias).filter(page_id=payment.pk, component_type__name="PaymentMethods").update(subtitle=PAYMENT_SUBTITLE)
    payment_content = Content.objects.using(alias).get(name="payment_methods_sections")
    items = Item.objects.using(alias).filter(content_id=payment_content.pk)
    slug = "financing-options"
    if not items.filter(slug=slug).exists():
        if items.filter(position=0).exists():
            items.update(position=F("position") + 1)
        items.create(content_id=payment_content.pk, slug=slug, position=0, content_type="payment_method_section",
            title="განვადება და თანხის გაყოფა",
            description="კრედო ბანკის განვადება და „დაყავი“ — აირჩიე შენთვის მოსახერხებელი ვარიანტი შეკვეთის გაფორმებისას.",
            editor=f"<p>FlexDrive-ზე ავტონაწილების შეძენა შეგიძლია კრედო ბანკის განვადებით ან თანხის გაყოფის სერვისით — „დაყავი“.</p><p>{MINIMUM}</p>"
                "<p>შეავსე შეკვეთის მონაცემები, აირჩიე სასურველი მეთოდი და მიჰყევი ბანკის ინსტრუქციას. დამტკიცებასა და საბოლოო პირობებს ბანკი განსაზღვრავს.</p>"
                '<p><a href="/installments">გაიგე, როგორ შეიძინო ავტონაწილები განვადებით ან თანხის გაყოფით →</a></p>')


class Migration(migrations.Migration):
    dependencies = [("pages", "0094_prepend_credo_faq")]
    operations = [migrations.RunPython(add_financing_information, migrations.RunPython.noop)]
