from django.db.models.signals import post_save
from django.dispatch import receiver

from commerce.models import CredoApplication, PaymentTransaction

from .checkout_completion import schedule_completion, snapshot_identity


@receiver(post_save, sender=PaymentTransaction, dispatch_uid="business.checkout.completed_bog")
def completed_bog(sender, instance, raw=False, **kwargs):
    if raw or instance.provider != "bog" or instance.action != "sale" or not instance.order_id or not instance.captured_at:
        return
    schedule_completion(snapshot_identity(instance.checkout_snapshot), order_id=instance.order_id,
                        started_at=instance.created_at, completed_at=instance.captured_at)


@receiver(post_save, sender=CredoApplication, dispatch_uid="business.checkout.completed_credo")
def completed_credo(sender, instance, raw=False, **kwargs):
    if raw or not instance.order_id or not (instance.signed_at or instance.funding_completed_at) or not instance.bank_checked_at:
        return
    schedule_completion(snapshot_identity(instance.checkout_snapshot), order_id=instance.order_id,
                        started_at=instance.created_at, completed_at=instance.signed_at or instance.funding_completed_at)
