from html import escape

from django.db import migrations
from django.db.models import F, Q


QUESTION = "შემიძლია განვადებით ან თანხის გაყოფით შეძენა?"
ANSWER = (
    "დიახ, FlexDrive-ზე შეგიძლია ისარგებლო კრედო ბანკის განვადებით ან თანხის გაყოფის სერვისით — „დაყავი“. "
    "შეკვეთის გაფორმებისას აირჩიე სასურველი გადახდის მეთოდი და მიჰყევი ბანკის ინსტრუქციას. "
    "შეკვეთის ჯამური ღირებულება, მიწოდების ჩათვლით, მინიმუმ 150 ლარი უნდა იყოს. "
    "დაფინანსების დამტკიცება და პირობები განისაზღვრება ბანკის მიერ."
)
SLUG = "faq-credo-financing"


def prepend_credo_faq(apps, schema_editor):
    alias = schema_editor.connection.alias
    Content = apps.get_model("pages", "Content")
    Item = apps.get_model("pages", "ContentItem")
    content = Content.objects.using(alias).get(name="faq_questions")
    items = Item.objects.using(alias).filter(content_id=content.pk)
    matches = list(items.filter(Q(slug=SLUG) | Q(title=QUESTION)))
    if len(matches) > 1:
        raise RuntimeError("Multiple financing FAQ entries exist; review before changing their order.")
    item = matches[0] if matches else None
    if item and item.title != QUESTION:
        raise RuntimeError("The financing FAQ slug already belongs to different content.")
    others = items.exclude(pk=item.pk) if item else items
    if others.filter(position=0).exists():
        others.update(position=F("position") + 1)
    if item:
        if item.position != 0:
            Item.objects.using(alias).filter(pk=item.pk).update(position=0)
    else:
        Item.objects.using(alias).create(
            content_id=content.pk, title=QUESTION, description=ANSWER,
            editor=f"<p>{escape(ANSWER)}</p>", slug=SLUG, content_type="faq", position=0,
        )


class Migration(migrations.Migration):
    dependencies = [("pages", "0093_vehicle_model_page")]
    operations = [migrations.RunPython(prepend_credo_faq, migrations.RunPython.noop)]
