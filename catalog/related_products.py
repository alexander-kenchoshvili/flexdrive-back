"""Select in-stock alternatives for a product detail page."""

from collections import defaultdict
import re

from .models import ProductSide, customer_in_stock_q
from .recommendations import SIDE_PATTERN, SIDE_TOKENS, _side_neutral_text
from .variant_hints import variant_hint


def _part_identity(name, side):
    named_sides = {SIDE_TOKENS[match[0].casefold()] for match in SIDE_PATTERN.finditer(name)}
    if len(named_sides) > 1 or (side and named_sides and side not in named_sides):
        return None
    # Preserve words such as front, rear, LED and trim names.
    name = " ".join(re.findall(r"\w+", _side_neutral_text(name)))
    return (name, side or next(iter(named_sides), "")) if name else None


def _fitment_score(source, candidate, year):
    if source.vehicle_model_id != candidate.vehicle_model_id:
        return 0
    if source.engine_id and candidate.engine_id and source.engine_id != candidate.engine_id:
        return 0
    if source.notes and candidate.notes:
        if source.notes.casefold().split() != candidate.notes.casefold().split():
            return 0
    start = max(source.year_from, candidate.year_from)
    end = min(source.year_to, candidate.year_to)
    if year is not None and not start <= year <= end:
        return 0
    return max(0, end - start + 1)


def related_product_ids(product, candidates, source_fitments, candidate_fitments, vehicle_filter):
    identity = _part_identity(product.name, product.side)
    if identity is None:
        return []

    # Candidates arrive in featured/newest order for ties. Load full products
    # and images only after the compatibility checks have picked four IDs.
    name, side = identity
    allowed_sides = {side}
    if side in (ProductSide.LEFT, ProductSide.RIGHT):
        allowed_sides.update((ProductSide.LEFT, ProductSide.RIGHT))
    parts = {}
    for row in candidates.filter(customer_in_stock_q(), placement=product.placement).values(
        "pk", "name", "side", "is_universal_fitment",
    ):
        candidate = _part_identity(row["name"], row["side"])
        if candidate and candidate[0] == name and candidate[1] in allowed_sides:
            parts[row["pk"]] = {**row, "same_side": candidate[1] == side}
    if not parts:
        return []
    if product.is_universal_fitment:
        return [pk for pk, row in parts.items() if row["is_universal_fitment"]][:4]

    by_model = defaultdict(list)
    for fitment in source_fitments:
        by_model[fitment.vehicle_model_id].append(fitment)
    if not by_model:
        return []

    scores = {}
    year = vehicle_filter["year"] if vehicle_filter else None
    variants = vehicle_filter["variants"] if vehicle_filter else ()
    for fitment in candidate_fitments.filter(product_id__in=parts, vehicle_model_id__in=by_model):
        overlap = max(_fitment_score(source, fitment, year) for source in by_model[fitment.vehicle_model_id])
        if not overlap or parts[fitment.product_id]["is_universal_fitment"]:
            continue
        variant_score = 0
        if variants:
            hint = variant_hint(variants, parts[fitment.product_id]["name"], [fitment.notes],
                                allowed=vehicle_filter["variant_scope"])
            if hint["status"] == "different":
                continue
            variant_score = int(hint["status"] == "mentioned")
        score = (variant_score, parts[fitment.product_id]["same_side"], overlap)
        scores[fitment.product_id] = max(score, scores.get(fitment.product_id, (0, False, 0)))
    return sorted((pk for pk in parts if pk in scores), key=scores.__getitem__, reverse=True)[:4]
