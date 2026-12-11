"""Preview the six approved cooling/washer children and shared body mounts."""
from catalog.category_classification import BODY_ROOT, COOLING_CHILDREN, COOLING_ROOT, suggest_cooling_category
from .organize_exterior_categories import Command as CategoryOrganizer


class Command(CategoryOrganizer):
    help = "Preview cooling/washer children and body mounts; commit only the reviewed digest."
    root_slug = COOLING_ROOT
    children_specs = COOLING_CHILDREN
    external_target_slugs = ("dzaris-samagrebi-da-breketebi",)
    external_target_parents = {"dzaris-samagrebi-da-breketebi": BODY_ROOT}

    def suggest_target(self, product):
        return suggest_cooling_category(product.name, product.manufacturer_part_number)
