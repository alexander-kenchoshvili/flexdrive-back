"""Allow the three owner-approved customer information pages in search."""
from django.db import migrations


INDEXABLE_INFORMATION_SLUGS = ("delivery", "payment-methods", "returns")


def allow_customer_information_indexing(apps, schema_editor):
    Page = apps.get_model("pages", "Page")
    pages = Page.objects.using(schema_editor.connection.alias).filter(slug__in=INDEXABLE_INFORMATION_SLUGS)
    for page in pages.only("pk", "slug", "seo_noindex", "seo_canonical_url"):
        updates = {}
        if page.seo_noindex:
            updates["seo_noindex"] = False
        canonical = f"/{page.slug}"
        saved = str(page.seo_canonical_url or "").strip()
        # Both slash variants must identify one preferred page after indexing
        # opens. Keep any separately configured custom canonical untouched.
        if saved in ("", canonical, f"{canonical}/") and page.seo_canonical_url != canonical:
            updates["seo_canonical_url"] = canonical
        if updates:
            pages.filter(pk=page.pk).update(**updates)


class Migration(migrations.Migration):
    dependencies = [("pages", "0088_georgian_legal_company_name")]
    # Do not restore an earlier block or overwrite later admin decisions on rollback.
    operations = [migrations.RunPython(allow_customer_information_indexing, migrations.RunPython.noop)]
