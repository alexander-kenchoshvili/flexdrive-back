"""Preview the approved suspension/brake hierarchy and engine/gearbox mounts."""
from catalog.category_classification import ENGINE_ROOT, SUSPENSION_CHILDREN, SUSPENSION_ROOT, suggest_suspension_category
from .organize_exterior_categories import Command as CategoryOrganizer


class Command(CategoryOrganizer):
    help = "Preview suspension/brake children and engine/gearbox mounts; commit only the reviewed digest."
    root_slug = SUSPENSION_ROOT
    children_specs = SUSPENSION_CHILDREN
    external_target_slugs = ("dzravis-detalebi", "gadacemis-kolofis-natsilebi")
    external_target_parents = dict.fromkeys(external_target_slugs, ENGINE_ROOT)

    def suggest_target(self, product):
        return suggest_suspension_category(product.name, product.manufacturer_part_number)
