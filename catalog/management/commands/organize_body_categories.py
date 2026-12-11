"""Reuse the guarded category-only organizer for the approved body taxonomy."""
from catalog.category_classification import BODY_CHILDREN, BODY_ROOT, COOLING_ROOT, ENGINE_ROOT, EXTERIOR_ROOT, suggest_body_category
from .organize_exterior_categories import Command as CategoryOrganizer


class Command(CategoryOrganizer):
    help = "Preview approved body children and cooling exclusions; commit only the reviewed digest."
    root_slug = BODY_ROOT
    children_specs = BODY_CHILDREN
    external_target_slugs = (COOLING_ROOT, ENGINE_ROOT, "bamperis-detalebi")
    external_target_parents = {"bamperis-detalebi": EXTERIOR_ROOT}

    def suggest_target(self, product):
        return suggest_body_category(product.name, product.manufacturer_part_number)

    def child_metadata_updates(self, category, name, description):
        if category.slug != "padkrilnikebi-da-shida-safarebi":
            return {}
        old_name = "პადკრილნიკები და შიდა საფარები"
        known = {"name": (old_name, name),
                 "seo_title": (f"{old_name} — ავტონაწილები | FlexDrive", f"{name} — ავტონაწილები | FlexDrive"),
                 "seo_description": ("შეარჩიე ფრთის შიდა დამცავი საფარი ავტომობილის მოდელის, წლისა და მხარის მიხედვით.", description)}
        return {field: new for field, (old, new) in known.items() if getattr(category, field) == old and old != new}
