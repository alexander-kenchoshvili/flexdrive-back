"""Prepare model CMS pages from real published fitments, without changing the catalog."""
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction

from catalog.models import VehicleModel
from pages.models import Component, ComponentType, Page, VehicleMakePage, VehicleModelPage
from pages.vehicle_pages import public_make_fitments


class Command(BaseCommand):
    help = "Prepare one make's model CMS pages in local SQLite, preserving existing editorial settings."

    def add_arguments(self, parser):
        parser.add_argument("make_slug")
        parser.add_argument("--publish-preview", action="store_true")

    @transaction.atomic
    def handle(self, *args, **options):
        if settings.APP_ENV != "development" or connection.vendor != "sqlite":
            raise CommandError("Local development SQLite only.")
        landing = VehicleMakePage.objects.select_related("vehicle_make").filter(
            vehicle_make__slug=options["make_slug"], vehicle_make__is_active=True,
        ).first()
        if not landing:
            raise CommandError("Prepare the active make's existing homepage landing first.")
        make = landing.vehicle_make
        model_ids = public_make_fitments(make.id).values("vehicle_model_id")
        models = list(VehicleModel.objects.filter(pk__in=model_ids).order_by("sort_order", "name"))
        if not models:
            raise CommandError("No public product fitments exist for this make.")
        component_type, _ = ComponentType.objects.get_or_create(name="ProductCatalog")
        for model in models:
            title = f"{make.name} {model.name} — ავტონაწილები"
            legacy_title = f"{make.name} {model.name}-ის ავტონაწილები"
            description = f"იპოვე ავტონაწილები {make.name} {model.name} მოდელისთვის FlexDrive-ზე. დააზუსტე გამოშვების წელი და კატეგორია შესაბამისი ნაწილების შესარჩევად."
            legacy_description = f"იპოვე {make.name} {model.name}-ის ავტონაწილები FlexDrive-ზე. დააზუსტე გამოშვების წელი და კატეგორია შესაბამისი ნაწილების შესარჩევად."
            slug = f"{make.slug}-{model.slug}"
            if len(slug) > Page._meta.get_field("slug").max_length:
                raise CommandError(f"Model route is too long: {slug}. Nothing was overwritten.")
            page, created = Page.objects.get_or_create(slug=slug, defaults={
                "name": title, "seo_title": f"{title} | FlexDrive", "seo_noindex": True,
                "seo_canonical_url": f"/{slug}",
                "seo_description": description,
                "show_in_menu": False, "show_in_footer": False,
            })
            existing = VehicleModelPage.objects.filter(page=page).first()
            if not created and (not existing or existing.vehicle_model_id != model.id):
                raise CommandError(f"Route /{page.slug} already belongs to another page; nothing was overwritten.")
            # Correct only our exact prior generated defaults, preserving editorial copy.
            copy_updates = {
                field: new_value for field, old_value, new_value in (
                    ("name", legacy_title, title),
                    ("seo_title", f"{legacy_title} | FlexDrive", f"{title} | FlexDrive"),
                    ("seo_description", legacy_description, description),
                ) if getattr(page, field) == old_value
            }
            for field, value in copy_updates.items():
                setattr(page, field, value)
            if copy_updates:
                page.save(update_fields=list(copy_updates))
            meta, _ = VehicleModelPage.objects.get_or_create(page=page, vehicle_model=model)
            component, _ = Component.objects.get_or_create(page=page, component_type=component_type, defaults={
                "title": title,
                "subtitle": "ყველა წლოვანების ნაწილები. ზუსტი თავსებადობისთვის აირჩიე შენი ავტომობილის გამოშვების წელი.",
                "enabled": True,
            })
            if component.title == legacy_title:
                component.title = title
                component.save(update_fields=["title", "updated_at"])
            if options["publish_preview"] and not meta.is_published:
                meta.is_published = True
                meta.save(update_fields=["is_published", "updated_at"])
        self.stdout.write(self.style.SUCCESS(
            f"Prepared {len(models)} {make.name} model pages; existing SEO fields, images and catalog fitments preserved."
        ))
