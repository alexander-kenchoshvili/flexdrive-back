"""Private checkout diagnostics from saved observations and bank transactions."""

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from types import SimpleNamespace

from django.core.paginator import Paginator
from django.utils import timezone

from catalog.models import Product
from commerce.models import PaymentTransaction

from .checkout_progress import SOURCES, STAGE_LABELS, basket_key
from .checkout_device import DEVICE_TYPES
from .checkout_diagnostics import present_form_diagnostics
from .checkout_snapshot import TEXT_LIMITS, present_checkout_snapshot
from .models import CheckoutProgress
from .payment_attempts import DELIVERY_LABELS, WINDOW, _amount, _dict, _identity, checkout_summary, failure_reason


MAX_RECORDS = 2500
PAGE_SIZE = 20
MAX_STEPS = 40
RESULT_LABELS = {
    "open": "გადახდის დაწყება არ დაფიქსირებულა",
    "before_bank": "ბანკამდე შეჩერდა",
    "bank_pending": "ბანკის შედეგი მოლოდინშია",
    "bank_issue": "გადახდა ვერ დასრულდა",
    "paid": "წარმატებით დასრულდა",
    "paid_later": "შეფერხების შემდეგ წარმატებით დასრულდა",
}
ERROR_STAGES = {"quote_error", "form_invalid", "price_changed", "stock_changed", "submit_unconfirmed"}


@dataclass
class CheckoutCase:
    started_at: datetime
    source: str
    items: list | tuple
    observed: list = field(default_factory=list)
    attempts: list = field(default_factory=list)
    paid_at: datetime | None = None


def _snapshot_items(payment):
    items = _dict(payment.checkout_snapshot).get("items")
    if not isinstance(items, list):
        return []
    result = []
    for item in items:
        item = _dict(item)
        product, quantity, price = item.get("product_id"), item.get("quantity"), _amount(item.get("unit_price"))
        if type(product) is int and product > 0 and type(quantity) is int and quantity > 0 and price is not None:
            result.append((product, quantity, price))
    return result


def _cases(observations, payments):
    records = [(row.created_at, 2 if row.stage == "completed" else 0, row.pk, row.basket_key, row.source, row.items, row)
               for row in observations if row.stage != "closed_context"]
    for payment in payments:
        identity = _identity(payment, max_items=None)
        items = identity[3] if identity else _snapshot_items(payment)
        if items:
            source = identity[1] if identity else _dict(payment.checkout_snapshot).get("source")
            key = basket_key(identity) if identity else f"payment:{payment.pk}"
            known_source = source if isinstance(source, str) and source in SOURCES else ""
            records.append((payment.created_at, 1, payment.pk, key, known_source, items, payment))
    latest, cases = {}, []
    for time, kind, _, key, source, items, row in sorted(records):
        case = latest.get(key)
        if case is None or time >= case.started_at + WINDOW or (case.paid_at and time > case.paid_at):
            case = latest[key] = CheckoutCase(time, source, items)
            cases.append(case)
        if kind == 2:
            case.observed.append(row)
            if row.completed_at:
                case.paid_at = max(case.paid_at, row.completed_at) if case.paid_at else row.completed_at
        elif kind:
            case.attempts.append(row)
            if row.order_id and row.captured_at and case.paid_at is None:
                case.paid_at = row.captured_at
        else:
            case.observed.append(row)
            if row.completed_at:
                case.paid_at = max(case.paid_at, row.completed_at) if case.paid_at else row.completed_at
    return cases


def _payment_result(payment):
    if payment.order_id and payment.captured_at:
        return "გადახდა დადასტურდა"
    if payment.status in {"pending", "authorized"}:
        return "გადახდა მოლოდინშია" if payment.provider_order_id else "ბანკის პასუხი ჯერ ვერ დადასტურდა"
    if payment.status == "cancelled":
        return "გადახდის მცდელობა გაუქმდა"
    reason = failure_reason(payment)
    return reason["label"] if reason else "გადახდის შედეგი ვერ დადასტურდა"


def _last_activity(case):
    """Compare actual datetimes, matching the events shown in the timeline."""
    bank_completed = any(payment.order_id and payment.captured_at for payment in case.attempts)
    times = [case.started_at]
    for row in case.observed:
        if row.stage == "completed":
            if not bank_completed and row.completed_at:
                times.append(row.completed_at)
        else:
            times.append(row.created_at)
    for payment in case.attempts:
        times.extend((payment.created_at, payment.captured_at or payment.updated_at))
    if case.paid_at and not bank_completed:
        times.append(case.paid_at)
    return max(times)


def _case_sort_key(entry):
    case = entry[0]
    return (_last_activity(case), case.started_at,
            max((row.pk for row in case.observed), default=0),
            max((row.pk for row in case.attempts), default=0))


def _outcome(case, now):
    if case.paid_at:
        retried = any(row.status in {"failed", "cancelled"} and row.created_at < case.paid_at for row in case.attempts)
        resolved_blocker = any(row.stage in ERROR_STAGES and row.created_at < case.paid_at for row in case.observed)
        return ("paid_later" if retried or resolved_blocker else "paid"), None
    if case.attempts:
        last = case.attempts[-1]
        if last.status in {"pending", "authorized"}:
            return "bank_pending", None
        return "bank_issue", _payment_result(last)
    last = case.observed[-1]
    reason = STAGE_LABELS.get(last.stage) if last.stage in ERROR_STAGES else None
    return ("open" if now < last.created_at + WINDOW else "before_bank"), reason


def _timeline(case):
    steps = [{"at": row.completed_at if row.stage == "completed" else row.created_at,
              "label": STAGE_LABELS.get(row.stage, "გაფორმების ნაბიჯი"),
              "stage": row.stage,
              "kind": "issue" if row.stage in ERROR_STAGES else "step",
              **({"form_diagnostics": present_form_diagnostics(row.form_diagnostics)}
                 if row.stage == "form_invalid" else {}),
              **({"form_snapshot": None if case.paid_at else present_checkout_snapshot(row.form_snapshot, row.created_at)}
                 if row.stage == "form_invalid" else {}),
              "device_type": row.device_type if row.device_type in DEVICE_TYPES else "unknown",
              "delivery": _amount(row.delivery_amount), "service": DELIVERY_LABELS.get(row.delivery_service)}
             for row in case.observed if row.stage != "form_updated"
             and (row.stage != "completed" or not any(p.order_id and p.captured_at for p in case.attempts))]
    for payment in case.attempts:
        started = "გადახდის მოთხოვნა ბანკში შეიქმნა" if payment.provider_order_id else "გადახდის დაწყების მოთხოვნა დამუშავდა"
        steps.append({"at": payment.created_at, "label": started, "kind": "step", "checkout": checkout_summary(payment)})
        steps.append({"at": payment.captured_at or payment.updated_at, "label": _payment_result(payment),
                      "kind": "issue" if payment.status in {"failed", "cancelled"} else "step"})
    if (case.paid_at and not any(row.stage == "completed" for row in case.observed)
            and not any(payment.order_id and payment.captured_at for payment in case.attempts)):
        steps.append({"at": case.paid_at, "label": STAGE_LABELS["completed"], "kind": "step"})
    steps.sort(key=lambda step: step["at"])
    return [{**step, "at": step["at"].isoformat()} for step in steps[-MAX_STEPS:]], len(steps) > MAX_STEPS


def _bank_support_snapshot(payment):
    """Use only this attempt's intact, owner-bound submitted checkout values."""
    from commerce.checkout_snapshots import is_checkout_snapshot_intact
    from commerce.services import build_checkout_owner_fingerprint
    identity = _identity(payment, max_items=None)
    snapshot = _dict(payment.checkout_snapshot)
    if (not identity or payment.order_id or payment.captured_at
            or payment.status not in {"pending", "authorized", "failed", "cancelled"}
            or not is_checkout_snapshot_intact(snapshot) or not payment.reservation_id):
        return None
    reservation = payment.reservation
    if reservation.completed_order_id or reservation.source != identity[1]:
        return None
    # Deleted accounts must not be reconstructed from retained payment evidence.
    user_id = snapshot.get("user_id")
    if user_id is not None:
        if type(user_id) is not int or user_id <= 0 or reservation.user_id != user_id:
            return None
        owner = build_checkout_owner_fingerprint(user=SimpleNamespace(pk=user_id))
    else:
        if reservation.user_id is not None or reservation.guest_token is None:
            return None
        owner = build_checkout_owner_fingerprint(guest_token=reservation.guest_token)
    if owner != identity[0]:
        return None
    buyer = _dict(snapshot.get("buyer"))
    values, truncated = {}, []
    for key in ("buyer_type", "first_name", "last_name", "phone", "personal_number", "email",
                "city", "address_line", "note", "company_name", "company_identification_code"):
        value = buyer.get(key)
        if isinstance(value, str):
            values[key] = value[:TEXT_LIMITS[key]]
            if len(value) > TEXT_LIMITS[key]:
                truncated.append(key)
    if type(buyer.get("company_is_vat_registered")) is bool:
        values["company_is_vat_registered"] = buyer["company_is_vat_registered"]
    return present_checkout_snapshot({"values": values, "truncated_fields": truncated}, payment.created_at)


def _support_snapshots(case):
    if case.paid_at:
        return []
    snapshots = [(row.created_at, row.pk, present_checkout_snapshot(row.form_snapshot, row.created_at))
                 for row in case.observed]
    snapshots.extend((payment.created_at, payment.pk, _bank_support_snapshot(payment)) for payment in case.attempts)
    return [snapshot for _, _, snapshot in sorted(snapshots, key=lambda row: (row[0], row[1]), reverse=True)
            if snapshot]


def _support_contact(case, snapshots=None):
    """Keep captured contact useful without presenting cleared values as current."""
    if case.paid_at:
        return []
    snapshots = _support_snapshots(case) if snapshots is None else snapshots
    result = []
    for key in ("phone", "first_name", "last_name"):
        latest = next((field for snapshot in snapshots for field in snapshot["fields"] if field["field"] == key), None)
        for snapshot in snapshots:
            field = next((field for field in snapshot["fields"] if field["field"] == key), None)
            if field and field["value"].strip():
                result.append({**field, "at": snapshot["at"], "previous": latest is not field})
                break
    return result


def _last_issue(case):
    # Independent of the bounded timeline: autosaves cannot hide the last error.
    row = next((row for row in reversed(case.observed) if row.stage in ERROR_STAGES), None)
    issues = ([{"at": row.created_at, "stage": row.stage, "label": STAGE_LABELS[row.stage],
                "form_diagnostics": present_form_diagnostics(row.form_diagnostics) if row.stage == "form_invalid" else None}]
              if row else [])
    issues.extend({"at": payment.captured_at or payment.updated_at, "stage": "bank_result",
                   "label": _payment_result(payment), "form_diagnostics": None}
                  for payment in case.attempts if payment.status in {"failed", "cancelled"})
    if not issues:
        return None
    latest = max(issues, key=lambda issue: issue["at"])
    return {**latest, "at": latest["at"].isoformat()}


def _case_payload(entry, product_id):
    case, result, reason = entry
    steps, limited = _timeline(case)
    item = next(item for item in case.items if item[0] == product_id)
    snapshots = _support_snapshots(case)
    latest_snapshot = next(iter(snapshots), None)
    return {"started_at": case.started_at.isoformat(), "last_activity_at": _last_activity(case).isoformat(),
            "source": SOURCES.get(case.source, "გზა უცნობია"),
            "devices": sorted({row.device_type if row.device_type in DEVICE_TYPES else "unknown"
                               for row in case.observed if row.stage != "completed"}) or ["unknown"],
            "quantity": item[1], "unit_price": item[2], "result": result, "label": RESULT_LABELS[result],
            "reason": reason, "steps": steps, "steps_limited": limited, "payment_attempts": len(case.attempts),
            "form_snapshot": latest_snapshot,
            "contact": _support_contact(case, snapshots), "last_issue": _last_issue(case),
            "saved_updates": sum(row.stage == "form_updated" for row in case.observed),
            "has_checkout_steps": any(row.stage != "completed" for row in case.observed),
            "basket_subtotal": format(sum(Decimal(price) * quantity for _, quantity, price in case.items), ".2f")}


def _apply_saved_completions(cases):
    """Do not revive retained payment PII after success outside this date window."""
    from .checkout_progress import journey_key
    attempts = [(case, payment, journey_key(identity)) for case in cases for payment in case.attempts
                if (identity := _identity(payment, max_items=None))]
    keys = {key for _, _, key in attempts}
    if not keys:
        return
    completed = defaultdict(list)
    for key, cutoff, at in CheckoutProgress.objects.filter(stage="completed", journey_key__in=keys).values_list(
            "journey_key", "closed_at", "completed_at"):
        if cutoff and at:
            completed[key].append((cutoff, at))
    for case, payment, key in attempts:
        for cutoff, at in completed[key]:
            if payment.created_at <= cutoff:
                case.paid_at = max(case.paid_at, at) if case.paid_at else at


def build_checkout_report(period, options):
    lower, upper = period.bounds
    now = timezone.now()
    window = {"created_at__gte": lower - WINDOW, "created_at__lt": min(upper + WINDOW, now)}
    observations = list(CheckoutProgress.objects.filter(**window).exclude(stage="closed_context").order_by("-created_at", "-pk")[:MAX_RECORDS + 1])
    payments = list(PaymentTransaction.objects.filter(**window, provider="bog", action="sale", currency="GEL")
                    .select_related("reservation")
                    .only("created_at", "updated_at", "status", "amount", "currency", "checkout_snapshot", "provider",
                          "action", "provider_order_id", "provider_reference", "order_id", "captured_at",
                          "reservation__user_id", "reservation__guest_token", "reservation__source",
                          "reservation__completed_order_id")
                    .order_by("-created_at", "-pk")[:MAX_RECORDS + 1])
    products = defaultdict(list)
    cases = _cases(observations[:MAX_RECORDS], payments[:MAX_RECORDS])
    _apply_saved_completions(cases)
    for case in cases:
        if lower <= case.started_at < upper:
            result, reason = _outcome(case, now)
            if result in {"paid", "paid_later"}:
                continue
            for product_id in {item[0] for item in case.items}:
                products[product_id].append((case, result, reason))

    query = options["q"].casefold()
    selected = options.get("product_id")
    names = Product.objects.filter(pk__in=products).only("id", "name", "sku", "internal_sku").in_bulk()
    rows = []
    last_activity = {}
    for product_id, cases in products.items():
        product = names.get(product_id)
        name = (product.name or f"პროდუქტი #{product_id}") if product else f"პროდუქტი #{product_id}"
        sku = (product.display_sku or product.sku) if product else ""
        if query and not any(query in (value or "").casefold() for value in (name, sku, product.sku if product else "")):
            continue
        matching_cases = [entry for entry in cases if options["result"] in {"all", entry[1]}]
        matching = len(matching_cases)
        if not matching:
            continue
        counts = {key: sum(entry[1] == key for entry in cases) for key in RESULT_LABELS}
        last_activity[product_id] = max(_last_activity(entry[0]) for entry in matching_cases)
        rows.append({"id": product_id, "name": name, "sku": sku, "started": len(cases), "counts": counts,
                     "last_activity_at": last_activity[product_id].isoformat(),
                     "unfinished": counts["before_bank"] + counts["bank_issue"], "matching": matching})
    rows.sort(key=lambda row: (last_activity[row["id"]], -row["id"]), reverse=True)
    page = Paginator(rows, PAGE_SIZE).get_page(options["page"])
    report = {"period": {"start": str(period.start), "end": str(period.end)}, "products": list(page),
              "page": page.number, "pages": page.paginator.num_pages,
              "limited": max(len(observations), len(payments)) > MAX_RECORDS, "detail": None}
    if selected is not None and any(row["id"] == selected for row in page):
        entries = sorted((entry for entry in products[selected] if options["result"] in {"all", entry[1]}),
                         key=_case_sort_key, reverse=True)
        detail = Paginator(entries, PAGE_SIZE).get_page(options["case_page"])
        report["detail"] = {"id": selected, "page": detail.number, "pages": detail.paginator.num_pages,
                            "cases": [_case_payload(entry, selected) for entry in detail]}
    return report
