"""GA4 Measurement Protocol delivery for confirmed online purchases."""
import logging
import re
from threading import BoundedSemaphore, Thread

import requests
from django.conf import settings
from django.db import connections, transaction
from django.utils import timezone

from business.tracking import tracking
from common.models import OutboundTask
from .models import Order

logger = logging.getLogger(__name__)
_slots = BoundedSemaphore(2)
TASK = "ga4_purchase"


def configured():
    return bool(settings.GA4_API_SECRET and re.fullmatch(r"G-[A-Z0-9]+", settings.GA4_MEASUREMENT_ID))


def eligible(order):
    info = tracking(order.marketing_context)
    if (not order.marketing_consent or info.get("internal") or not info.get("client")
            or not order.order_number or order.status == "cancelled" or order.stock_restored_at):
        return False
    if order.payment_method == "credo":
        from .credo_finance import is_credo_marketing_purchase_eligible
        return is_credo_marketing_purchase_eligible(order)
    return order.payment_method == "card" and order.payment_status == "paid"


def enqueue(order):
    if not configured() or not order:
        return
    try:
        with transaction.atomic():
            if not eligible(order):
                return
            task, created = OutboundTask.objects.get_or_create(
                unique_key=f"ga4-purchase:{order.pk}",
                defaults={"task_type": TASK, "payload": {"order_id": order.pk,
                          "time": int(timezone.now().timestamp())}})
            if created:
                transaction.on_commit(lambda: _start(task.pk), robust=True)
    except Exception:
        logger.error("Could not queue GA4 purchase for order %s", order.pk)


def _start(pk):
    if not _slots.acquire(blocking=False):
        return
    try:
        Thread(target=_deliver, args=(pk,), daemon=True, name="ga4-purchase").start()
    except Exception:
        _slots.release()
        logger.warning("GA4 purchase deferred")


def _deliver(pk):
    try:
        from common.management.commands.process_outbound_tasks import Command
        command = Command()
        task = command._claim_next_task(task_id=pk, ga_only=True)
        if task:
            command._process(task)
    finally:
        connections.close_all()
        _slots.release()


def send_purchase(payload):
    order = Order.objects.prefetch_related("items").get(pk=payload["order_id"])
    if not eligible(order):
        return
    if not configured() or timezone.now().timestamp() - payload["time"] > 72 * 3600:
        raise RuntimeError("GA4 configuration missing or event expired")
    info = tracking(order.marketing_context)
    params = {
        "transaction_id": order.order_number, "event_id": f"purchase-{order.order_number}",
        "currency": "GEL", "value": float(order.total), "payment_type": order.payment_method,
        "page_location": "https://flexdrive.ge/checkout/success/",
        "items": [{"item_id": line.internal_sku or str(line.product_id or line.pk), "item_name": line.product_name[:100],
                   "price": float(line.unit_price), "quantity": line.quantity} for line in order.items.all()],
    }
    if info.get("session"):
        params["session_id"] = info["session"]
    body = {"client_id": info["client"], "timestamp_micros": payload["time"] * 1000000,
            "events": [{"name": "purchase", "params": params}]}
    try:
        response = requests.post("https://www.google-analytics.com/mp/collect",
            params={"measurement_id": settings.GA4_MEASUREMENT_ID, "api_secret": settings.GA4_API_SECRET},
            json=body, timeout=(3, 5), allow_redirects=False)
    except requests.RequestException:
        raise RuntimeError("GA4 delivery unavailable") from None
    if not 200 <= response.status_code < 300:
        raise RuntimeError(f"GA4 HTTP {response.status_code}")
