from datetime import timedelta
from time import monotonic

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import F, Q
from django.utils import timezone

from config.sentry_monitoring import report_failure

from commerce.meta_conversions import send_meta_purchase_event
from commerce.models import Order
from commerce import ga_purchase
from commerce.order_notifications import TASK_TYPE as ORDER_EMAIL, send_order_notification
from common.models import OutboundTask
from common.outbox import retry_delay


class Command(BaseCommand):
    help = "Process pending email and third-party outbound tasks."

    def add_arguments(self, parser):
        parser.add_argument("--limit", type=int, default=50)
        parser.add_argument("--credo-only", action="store_true")
        parser.add_argument("--scheduled-only", action="store_true",
                            help="Retry order notifications and purchase tasks only.")
        parser.add_argument("--max-seconds", type=int, default=60)

    def handle(self, *args, **options):
        processed = 0
        started = monotonic()
        for _ in range(max(options["limit"], 0)):
            if monotonic() - started >= max(options["max_seconds"], 1):
                break
            task = self._claim_next_task(credo_only=options["credo_only"], scheduled=options["scheduled_only"])
            if task is None:
                break
            self._process(task)
            processed += 1
        self.stdout.write(f"Processed {processed} outbound task(s).")

    def process_credo_purchase(self, task_id):
        task = self._claim_next_task(task_id=task_id, credo_only=True)
        if task is not None:
            self._process(task)

    def process_order_email(self, task_id):
        task = self._claim_next_task(task_id=task_id, email_only=True)
        if task is not None:
            self._process(task)

    @transaction.atomic
    def _claim_next_task(self, *, task_id=None, credo_only=False, scheduled=False, email_only=False, ga_only=False):
        due = Q(status__in=[OutboundTask.Status.PENDING, OutboundTask.Status.FAILED])
        tasks = OutboundTask.objects.all()
        capi_enabled = bool(settings.META_CAPI_ENABLED and settings.META_PIXEL_ID and settings.META_CAPI_ACCESS_TOKEN)
        if not capi_enabled:
            if credo_only:
                return None
            tasks = tasks.exclude(unique_key__startswith="credo-purchase:")
        credo = Q(task_type="meta_purchase", unique_key__startswith="credo-purchase:")
        email = Q(task_type=ORDER_EMAIL)
        ga = Q(task_type=ga_purchase.TASK)
        if not ga_purchase.configured():
            tasks = tasks.exclude(ga)
        if ga_only:
            tasks = tasks.filter(ga)
        if not settings.ORDER_NOTIFICATION_EMAIL:
            tasks = tasks.exclude(email)
        if credo_only:
            tasks = tasks.filter(credo)
        elif email_only:
            tasks = tasks.filter(email)
        elif scheduled:
            tasks = tasks.filter(credo | email | ga)
        # Recover claimed work after a worker crash.
        lease = timedelta(seconds=max(600, settings.META_CAPI_TIMEOUT_SECONDS + 60))
        due |= (credo | email | ga) & Q(status=OutboundTask.Status.PROCESSING, updated_at__lte=timezone.now() - lease)
        if task_id is not None:
            tasks = tasks.filter(pk=task_id)
        task = (
            tasks.select_for_update(skip_locked=True)
            .filter(due)
            .filter(
                available_at__lte=timezone.now(),
                attempts__lt=F("max_attempts"),
            )
            .order_by("available_at", "id")
            .first()
        )
        if task is None:
            return None
        task.status = OutboundTask.Status.PROCESSING
        task.attempts += 1
        task.save(update_fields=["status", "attempts", "updated_at"])
        return task

    def _process(self, task):
        try:
            self._dispatch(task)
        except Exception as error:
            is_email = task.task_type == ORDER_EMAIL
            report_failure(error, "order_notification" if is_email else "outbound_tasks")
            task.status = OutboundTask.Status.FAILED
            task.last_error = type(error).__name__ if is_email else str(error)[:2000]
            task.available_at = timezone.now() + retry_delay(task.attempts)
            task.save(
                update_fields=[
                    "status",
                    "last_error",
                    "available_at",
                    "updated_at",
                ]
            )
            return

        task.status = OutboundTask.Status.COMPLETED
        task.completed_at = timezone.now()
        task.last_error = ""
        task.save(
            update_fields=["status", "completed_at", "last_error", "updated_at"]
        )

    def _dispatch(self, task):
        if task.task_type == ga_purchase.TASK:
            ga_purchase.send_purchase(task.payload)
            return
        if task.task_type == ORDER_EMAIL:
            send_order_notification(task.payload)
            return
        if task.task_type == "meta_purchase":
            order = Order.objects.prefetch_related("items").get(
                pk=task.payload["order_id"]
            )
            options = {}
            if (task.unique_key or "").startswith("credo-purchase:"):
                from commerce.credo_finance import is_credo_marketing_purchase_eligible
                if not order.marketing_consent or not is_credo_marketing_purchase_eligible(order):
                    # Stop a deferred event if consent/order eligibility changed.
                    return
                options["event_time"] = task.payload["event_time"]
            if not send_meta_purchase_event(order=order, **options):
                raise RuntimeError("Meta Purchase event was not sent.")
            return
        raise ValueError(f"Unsupported outbound task type: {task.task_type}")
