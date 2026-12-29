"""Owner notifications for new storefront orders only."""
import logging
from threading import BoundedSemaphore, Thread
from uuid import uuid4

from django.conf import settings
from django.db import connections, transaction
from django.urls import reverse

from accounts.email_delivery import send_transactional_email
from common.models import OutboundTask
from config.sentry_monitoring import report_failure

from .models import Order, OrderPaymentMethod

logger = logging.getLogger(__name__)
_slots = BoundedSemaphore(2)
TASK_TYPE = "order_email"
METHODS = {
    OrderPaymentMethod.CARD: "საბანკო ბარათი",
    OrderPaymentMethod.CREDO: "კრედოს დაფინანსება",
    OrderPaymentMethod.CASH_ON_DELIVERY: "ნაღდი ანგარიშსწორება მიღებისას",
}


def queue_order_notification(order):
    if not settings.ORDER_NOTIFICATION_EMAIL:
        return
    try:
        # Keep the task and order atomic, isolating queue failures in a savepoint.
        with transaction.atomic():
            task, created = OutboundTask.objects.get_or_create(
                unique_key=f"order-email:{order.pk}",
                defaults={
                    "task_type": TASK_TYPE,
                    "payload": {"order_id": order.pk, "delivery_key": str(uuid4())},
                },
            )
            if created:
                transaction.on_commit(lambda: _start_delivery(task.pk), robust=True)
    except Exception as error:
        logger.error("Could not queue new order email for order %s", order.pk)
        report_failure(error, "order_notification")


def _start_delivery(task_id):
    # Busy or restarting web workers leave durable work for the existing schedule.
    if not _slots.acquire(blocking=False):
        return
    try:
        Thread(target=_deliver, args=(task_id,), daemon=True, name="order-email").start()
    except Exception as error:
        _slots.release()
        report_failure(error, "order_notification")


def _deliver(task_id):
    try:
        from common.management.commands.process_outbound_tasks import Command
        Command().process_order_email(task_id)
    except Exception as error:
        report_failure(error, "order_notification")
    finally:
        _slots.release()
        connections.close_all()


def send_order_notification(payload):
    order = Order.objects.prefetch_related("items").get(pk=payload["order_id"])
    lines = [f"ახალი შეკვეთა №{order.order_number}", ""]
    for item in order.items.all():
        lines.extend([
            item.product_name,
            f"SKU: {item.internal_sku or item.sku}",
            f"{item.quantity} × {item.unit_price:.2f} ₾ = {item.line_total:.2f} ₾",
            "",
        ])
    admin_path = reverse("admin:commerce_order_change", args=[order.pk])
    lines.extend([
        f"პროდუქტები: {order.subtotal:.2f} ₾",
        f"მიწოდება: {order.delivery_price:.2f} ₾",
        f"სულ: {order.total:.2f} ₾",
        f"გადახდის მეთოდი: {METHODS[order.payment_method]}",
        "",
        "შეკვეთის გახსნა ადმინ პანელში",
        f"https://api.flexdrive.ge{admin_path}",
    ])
    send_transactional_email(
        subject=f"FlexDrive — ახალი შეკვეთა {order.order_number} · {order.total:.2f} ₾",
        recipients=[settings.ORDER_NOTIFICATION_EMAIL],
        text_content="\n".join(lines),
        idempotency_key=payload["delivery_key"],
    )
