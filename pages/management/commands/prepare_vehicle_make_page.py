from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction

from catalog.models import VehicleMake
from pages.models import Component, ComponentType, ContentItem, Page, VehicleMakePage
from pages.vehicle_pages import public_make_fitments, vehicle_make_seo_copy


class Command(BaseCommand):
    help = "Prepare one draft vehicle make page in a local development SQLite database."

    def add_arguments(self, parser):
        parser.add_argument("make_slug")

    @transaction.atomic
    def handle(self, *args, **options):
        if settings.APP_ENV != "development" or connection.vendor != "sqlite":
            raise CommandError("This preparation command is restricted to local development SQLite.")
        try:
            make = VehicleMake.objects.get(slug=options["make_slug"], is_active=True)
            item = ContentItem.objects.get(content__name="vehicle_brand_cards", slug=make.slug)
        except (VehicleMake.DoesNotExist, ContentItem.DoesNotExist, ContentItem.MultipleObjectsReturned):
            raise CommandError("An active catalog make and exactly one existing homepage brand card are required.")
        if not public_make_fitments(make.id).exists():
            raise CommandError("No public product fitments exist for this make.")
        page, created = Page.objects.get_or_create(slug="vehicles", defaults={
            "name": "ავტომობილების მიხედვით", "show_in_menu": False,
            "show_in_footer": False, "seo_noindex": True,
        })
        if not created and not page.components.filter(
            content=item.content, component_type__name="VehicleBrandSwiper",
        ).exists():
            raise CommandError("The vehicles route is already used by a different CMS page.")
        component_type = ComponentType.objects.get(name="VehicleBrandSwiper")
        Component.objects.get_or_create(page=page, component_type=component_type, defaults={
            "content": item.content, "title": "ნაწილები მარკის მიხედვით", "enabled": True,
        })
        seo_copy = vehicle_make_seo_copy(make)
        landing, created = VehicleMakePage.objects.get_or_create(vehicle_make=make, defaults={
            "content_item": item, "route_page": page,
            "seo_title": seo_copy["title"], "seo_description": seo_copy["description"],
        })
        if landing.content_item_id != item.id or landing.route_page_id != page.id:
            raise CommandError("An existing landing page uses a different CMS card or route; nothing was overwritten.")
        updated = []
        if landing.seo_title == f"{make.name}-ს ავტონაწილები | FlexDrive":
            landing.seo_title = seo_copy["title"]
            updated.append("seo_title")
        if landing.seo_description in ("", f"{make.name}-სთვის შერჩეული ავტონაწილები."):
            landing.seo_description = seo_copy["description"]
            updated.append("seo_description")
        if updated:
            landing.save(update_fields=[*updated, "updated_at"])
        self.stdout.write(self.style.SUCCESS(
            f"{'Created draft' if created else 'Preserved existing page'}: {make.slug}. "
            "No publication or Google submission was performed."
        ))
