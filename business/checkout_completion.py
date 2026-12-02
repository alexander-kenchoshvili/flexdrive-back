"""Trusted checkout completion closes support history and erases its PII copies."""

import logging
import re
from types import SimpleNamespace

from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from .models import CheckoutProgress


INTERNAL_STAGES = {"completed", "closed_context"}


def snapshot_identity(snapshot):
    # Reuse the exact canonical owner/source/reference/items contract of this report.
    from .payment_attempts import _dict, _identity
    totals = _dict(_dict(snapshot).get("totals"))
    return _identity(SimpleNamespace(provider="bog", action="sale", currency="GEL", amount=totals.get("total"), checkout_snapshot=snapshot), max_items=None)


def schedule_completion(identity, *, order_id, started_at, completed_at):
    if not identity:
        return
    # A diagnostic storage outage must never roll back a successful purchase.
    def finish():
        try:
            close_checkout_support(identity, order_id=order_id, started_at=started_at, completed_at=completed_at)
        except Exception:
            logging.getLogger(__name__).error("checkout_support_completion_unavailable")
    transaction.on_commit(finish)


@transaction.atomic
def close_checkout_support(identity, *, order_id, started_at, completed_at):
    from commerce.models import BuyNowSession, Cart
    from .checkout_progress import basket_key, journey_key, _digest
    owner, source, reference, items, currency = identity
    if (not re.fullmatch(r"[a-f0-9]{64}", owner) or source not in {"cart", "buy_now"}
            or not items or currency != "GEL" or not order_id or completed_at is None):
        return
    # Match collector locking, so an in-flight snapshot cannot outlive erasure.
    model = Cart if source == "cart" else BuyNowSession
    model.objects.select_for_update().filter(pk=reference).first()
    key = basket_key(identity)
    journey = journey_key(identity)
    closed_at = timezone.now()
    event = _digest("business.checkout.completed.v1", (key, order_id))
    row, created = CheckoutProgress.objects.get_or_create(event_key=event, defaults={
        "basket_key": key, "source": source, "stage": "completed", "items": items, "completed_at": max(completed_at, closed_at),
        "closed_at": closed_at,
        "journey_key": journey,
    })
    if created:
        CheckoutProgress.objects.filter(pk=row.pk).update(created_at=min(started_at, completed_at))
    existing = CheckoutProgress.objects.filter(Q(basket_key=key) | Q(journey_key=journey), created_at__lte=row.closed_at)
    closed_contexts = CheckoutProgress.objects.filter(stage="closed_context", context_id__isnull=False).values("context_id")
    contexts = list(existing.exclude(context_id=None).exclude(stage__in=INTERNAL_STAGES)
                    .exclude(context_id__in=closed_contexts).values_list("context_id", flat=True).distinct())
    # Only the same owner/source/reference/product set shares revisions. Mark
    # each prior observation so every bounded report case keeps its outcome.
    existing.exclude(stage__in=INTERNAL_STAGES).filter(completed_at=None).update(completed_at=row.completed_at)
    for context in contexts:
        CheckoutProgress.objects.get_or_create(event_key=_digest("business.checkout.closed_context.v1", (event, str(context))), defaults={
            "basket_key": key, "source": source, "stage": "closed_context", "items": [],
            "context_id": context, "completed_at": completed_at,
        })
    existing.exclude(form_snapshot={}).update(form_snapshot={}, form_owner=None)


def schedule_direct_completion(*, order, source, reference, rows, owner_fingerprint, started_at):
    items = tuple(sorted((product, quantity, format(price, ".2f")) for product, quantity, price in rows))
    schedule_completion((owner_fingerprint, source, reference, items, "GEL"), order_id=order.pk,
                        started_at=started_at, completed_at=order.created_at)
