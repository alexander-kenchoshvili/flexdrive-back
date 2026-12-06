"""Compatibility entry point for the original local Subaru preparation command."""
from .prepare_vehicle_model_pages import Command as VehicleModelPagesCommand


class Command(VehicleModelPagesCommand):
    help = "Prepare Subaru model CMS pages using the shared vehicle page preparation."

    def add_arguments(self, parser):
        parser.add_argument("--publish-preview", action="store_true")

    def handle(self, *args, **options):
        return super().handle(*args, **{**options, "make_slug": "subaru"})
