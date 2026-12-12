"""Version mentions are merchandising hints, never proof of part fitment.

Read existing names and matching-fitment notes; do not mutate/import data or
infer that an unlabelled part fits every version. Composite names stay distinct.
"""
import re
from collections import defaultdict

from django.db.models import Case, IntegerField, Value, When


# Longer/composite variants precede their component words. No LED/HID, engine
# displacement, colour or body-style guesses from these text mentions.
VARIANTS = (
    ("premium_hybrid", "Premium Hybrid", r"premium[\s-]+hybrid|hybrid[\s-]+premium"),
    ("sport_hybrid", "Sport Hybrid", r"sport[\s-]+hybrid|hybrid[\s-]+sport"),
    ("limited_hybrid", "Limited Hybrid", r"limited[\s-]+hybrid|hybrid[\s-]+limited"),
    ("touring_hybrid", "Touring Hybrid", r"touring[\s-]+hybrid|hybrid[\s-]+touring"),
    ("wilderness", "Wilderness", r"wilderness"),
    ("base", "Base", r"base(?:[\s-]+plus)?"),
    ("m_sport", "M Sport", r"m[\s-]+sport"),
    ("r_line", "R-Line", r"r[\s-]+line"),
    ("st_line", "ST-Line", r"st[\s-]+line"),
    ("ex_v6", "EX-V6", r"ex[\s-]+v6"),
    ("ex_l", "EX-L", r"ex[\s-]+l"),
    ("gli", "GLI", r"gli"),
    ("gti", "GTI", r"gti"),
    ("gte", "GTE", r"gte"),
    ("gtd", "GTD", r"gtd"),
    ("amg", "AMG", r"amg"),
    ("sport", "Sport", r"sport|სპორტი(?:ს)?"),
    ("limited", "Limited", r"limited|ლიმიტედი"),
    ("hybrid", "Hybrid", r"hybrid|ჰიბრიდ(?:ი(?:ს)?|ული|ის)?"),
    ("premium", "Premium", r"premium"),
    ("touring", "Touring", r"touring"),
    ("xle", "XLE", r"xle"),
    ("xse", "XSE", r"xse"),
    ("sel", "SEL", r"sel"),
    ("se", "SE", r"se"),
    ("le", "LE", r"le"),
    ("lx", "LX", r"lx"),
    ("ex", "EX", r"ex"),
)
LABELS = {key: label for key, label, _ in VARIANTS}
PATTERNS = [(key, re.compile(r"(?<!\w)(?:" + pattern + r")(?!\w)", re.I)) for key, _, pattern in VARIANTS]
FORESTER_HYBRIDS = frozenset({"premium_hybrid", "sport_hybrid", "limited_hybrid", "touring_hybrid"})
FORESTER_VARIANTS = frozenset({"base", "premium", "sport", "limited", "touring", "wilderness"}) | FORESTER_HYBRIDS
MAKE_VARIANTS = {
    "gli": "volkswagen", "gti": "volkswagen", "gte": "volkswagen", "gtd": "volkswagen",
    "m_sport": "bmw", "r_line": "volkswagen", "st_line": "ford",
    "ex_v6": "honda", "ex_l": "honda", "amg": "mercedes",
    "xle": "toyota", "xse": "toyota", "sel": "volkswagen ford hyundai mitsubishi",
}
NON_TRIM_SUFFIX = re.compile(
    r"^\s*[- ]?\s*(?:look|style|inspired|design|edition styling|appearance|quality|mode|package)(?!\w)", re.I,
)
BASE_ALTERNATIVE_AFTER = re.compile(r"^\s*[/,]\s*(?:premium|sport|limited|touring|wilderness)\b", re.I)
BASE_ALTERNATIVE_BEFORE = re.compile(r"\b(?:premium|sport|limited|touring|wilderness)\s*[/,]\s*$", re.I)
NEGATIVE_BEFORE = re.compile(r"(?:\bnon|\bnot|\bexcept|\bexcluding|\bwithout|არა|გარდა)\s*[-:(]?\s*$", re.I)
NEGATIVE_AFTER = re.compile(
    r"^\s*(?:[-–]\s*)?(?:(?:ს|ის)\s+)?(?:გარდა|გარეშე|არ\s+(?:ერგება|მიდის|თავსდება)|excluded|not\s+(?:compatible|supported))(?!\w)",
    re.I,
)


def allowed_variants(make, model, year):
    make = re.sub(r"[^a-z0-9]", "", make.casefold()).removesuffix("benz")
    if make == "vw":
        make = "volkswagen"
    model = re.sub(r"[^a-z0-9]", "", model.casefold())
    if make == "subaru" and model == "forester" and year >= 2019:
        return FORESTER_VARIANTS - (
            (FORESTER_HYBRIDS if year < 2025 else frozenset())
            | ({"wilderness"} if year < 2022 else set())
        )
    allowed = LABELS.keys() - FORESTER_HYBRIDS - {"base", "wilderness"}
    return {key for key in allowed if key not in MAKE_VARIANTS or make in MAKE_VARIANTS[key].split()}


def extract_mentions(*texts, allowed=LABELS):
    positive, negative = set(), set()
    for text in texts:
        if not isinstance(text, str):
            continue
        occupied = set()
        for key, pattern in PATTERNS:
            for match in pattern.finditer(text):
                span = set(range(match.start(), match.end()))
                if span & occupied:
                    continue
                occupied.update(span)
                before, after = text[max(0, match.start() - 32):match.start()], text[match.end():match.end() + 32]
                if key == "sport" and re.match(r"\s+utility(?!\w)", after, re.I):
                    continue
                if key == "limited" and re.match(r"[-\s]+slip(?!\w)", after, re.I):
                    continue
                if key == "base" and not (
                    text.strip().casefold() == match[0].casefold()
                    or re.search(r"(?:trim|version|კომპლექტაცია)\s*[:=-]?\s*$", before, re.I)
                    or (before.endswith("(") and after.lstrip().startswith(")"))
                    or BASE_ALTERNATIVE_AFTER.match(after)
                    or BASE_ALTERNATIVE_BEFORE.search(before)
                ):
                    continue
                if key not in allowed or NON_TRIM_SUFFIX.match(after):
                    continue
                if NEGATIVE_BEFORE.search(before) or NEGATIVE_AFTER.search(after):
                    negative.add(key)
                else:
                    positive.add(key)
    return positive, negative


def variant_keys(*texts, make, model, year):
    """Recognize a single provider trim. Free-form part notes use a separate parser."""
    allowed = allowed_variants(make, model, year)
    candidates = set()
    for raw in texts:
        if not isinstance(raw, str) or not raw.strip():
            continue
        value = raw.strip()
        if make.casefold() == "subaru" and model.casefold() == "forester":
            value = re.sub(r"^forester\s+", "", value, flags=re.I)
            value = re.sub(r"(?:\s+eyesight|\s+es|\s*,?\s*smart|\s*,?\s*navi(?:\s*\(h/k\))?|\s*,?\s*h/k)+$", "", value, flags=re.I).strip()
            value = re.sub(r"^(premium|sport|limited)\s+base$", r"\1", value, flags=re.I)
        match = next((key for key, pattern in PATTERNS if pattern.fullmatch(value)), None)
        if match in allowed:
            candidates.add(match)
        elif match or any(extract_mentions(value)):
            return []
    return list(candidates) if len(candidates) == 1 else []


def decoded_variants(vehicle):
    return variant_keys(
        *(vehicle.get(field, "") for field in ("trim", "trim2", "series", "series2")),
        make=vehicle["make"], model=vehicle["model"], year=vehicle["year"],
    )


def parse_variant_query(value):
    if not value:
        return ()
    if not isinstance(value, str) or len(value) > 100:
        raise ValueError("invalid variant")
    keys = tuple(dict.fromkeys(value.split(",")))
    if len(keys) > 4 or any(key not in LABELS and key != "unspecified" for key in keys):
        raise ValueError("invalid variant")
    if "unspecified" in keys and len(keys) != 1:
        raise ValueError("invalid variant")
    return keys


def variant_hint(requested, name, notes=(), *, allowed=LABELS):
    targets = set(requested).intersection(allowed)
    if len(requested) != 1 or len(targets) != 1:
        return {"status": "unverified", "labels": []}
    name_positive, name_negative = extract_mentions(name, allowed=allowed)
    notes_positive, notes_negative = extract_mentions(*notes, allowed=allowed)
    positive = name_positive | notes_positive
    negative = name_negative | notes_negative
    if (
        (name_positive and notes_positive and name_positive.isdisjoint(notes_positive))
        or positive & negative
    ):
        return {"status": "unverified", "labels": []}
    mentioned = positive & targets
    status = "mentioned" if mentioned else "different" if positive or negative & targets else "unverified"
    return {"status": status, "labels": [LABELS[key] for key in LABELS if key in (mentioned or positive)]}


def annotate_variant_priority(queryset, requested, matching_fitments, allowed):
    """At most two lightweight reads across the filtered result, no N+1.

    No products excluded. Called only for recommended order; exact identifiers,
    price/name/date ordering, availability and pagination retain their semantics.
    """
    if len(requested) != 1 or requested[0] not in allowed:
        return queryset.annotate(variant_priority=Value(0, output_field=IntegerField()))
    names = dict(queryset.filter(is_universal_fitment=False).order_by().values_list("pk", "name").distinct())
    notes = defaultdict(list)
    for pk, note in matching_fitments.filter(product_id__in=names).values_list("product_id", "notes"):
        notes[pk].append(note)
    priorities = defaultdict(list)
    for pk, name in names.items():
        status = variant_hint(requested, name, notes[pk], allowed=allowed)["status"]
        if status != "unverified":
            priorities[status].append(pk)
    return queryset.annotate(variant_priority=Case(
        When(pk__in=priorities["mentioned"], then=Value(1)),
        When(pk__in=priorities["different"], then=Value(-1)),
        default=Value(0), output_field=IntegerField(),
    ))
