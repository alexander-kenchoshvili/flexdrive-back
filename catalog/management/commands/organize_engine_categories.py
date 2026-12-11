"""Preview the approved engine/filter family, including its gearbox-parts child."""
from catalog.category_classification import (
    COOLING_ROOT, ELECTRICAL_ROOT, ENGINE_CHILDREN, ENGINE_ROOT, suggest_engine_category,
)
from .organize_exterior_categories import Command as CategoryOrganizer


class Command(CategoryOrganizer):
    help = "Preview engine/filter children and verified corrections; commit only the reviewed digest."
    root_slug = ENGINE_ROOT
    children_specs = ENGINE_CHILDREN
    external_target_slugs = (COOLING_ROOT, ELECTRICAL_ROOT)
    external_target_parents = {}

    def suggest_target(self, product):
        return suggest_engine_category(product.name, product.manufacturer_part_number)
