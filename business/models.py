from django.conf import settings
from django.db import models

from .checkout_device import DEVICE_CHOICES


class StoreActivity(models.Model):
    event_id = models.UUIDField(primary_key=True)
    occurred = models.DateTimeField(auto_now_add=True, db_index=True)
    visitor = models.CharField(max_length=64)
    visit = models.UUIDField()
    member = models.BooleanField()
    stage = models.CharField(max_length=20)
    source = models.CharField(max_length=24)
    path_type = models.CharField(max_length=12)


class DashboardAccess(models.Model):
    """Permission anchor only; no business table or report data is created."""

    class Meta:
        managed = False
        default_permissions = ()
        permissions = [("view_dashboard", "ბიზნესპანელის ნახვა")]
        verbose_name = "ბიზნესპანელის წვდომა"
        verbose_name_plural = "ბიზნესპანელის წვდომა"


class VehicleInterest(models.Model):
    """Consented vehicle interest, not VINs, owners or customer profiles."""
    day = models.DateField(db_index=True)
    session_digest = models.CharField(max_length=64)
    vehicle_key = models.CharField(max_length=64)
    make = models.CharField(max_length=120)
    model = models.CharField(max_length=120)
    year = models.PositiveSmallIntegerField(null=True)
    variant = models.CharField(max_length=100, blank=True)
    via_vin = models.BooleanField(default=False)
    had_no_results = models.BooleanField(default=False)
    missing_catalog = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=("day", "session_digest", "vehicle_key"), name="business_unique_vehicle_interest")]
        indexes = [models.Index(fields=("day", "make", "model", "year"), name="business_vehicle_period")]


class CheckoutProgress(models.Model):
    """Owner-bound checkout support history; legacy analytics observations remain."""

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    basket_key = models.CharField(max_length=64, db_index=True)
    event_key = models.CharField(max_length=64, unique=True)
    source = models.CharField(max_length=8)
    stage = models.CharField(max_length=24)
    items = models.JSONField()
    delivery_amount = models.DecimalField(max_digits=12, decimal_places=2, null=True)
    delivery_service = models.CharField(max_length=8, blank=True)
    device_type = models.CharField(max_length=8, choices=DEVICE_CHOICES, default="unknown")
    form_diagnostics = models.JSONField(blank=True, default=dict)
    form_snapshot = models.JSONField(blank=True, default=dict)
    form_owner = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.CASCADE, related_name="+")
    completed_at = models.DateTimeField(null=True, blank=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    context_id = models.UUIDField(null=True, blank=True, db_index=True)
    journey_key = models.CharField(max_length=64, blank=True, default="", db_index=True)


class CartAddition(models.Model):
    """Consented successful additions, not visitors or abandoned revenue."""
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    event_key = models.CharField(max_length=64, unique=True)
    cart_key = models.CharField(max_length=64)
    cart = models.ForeignKey("commerce.Cart", null=True, on_delete=models.SET_NULL)
    product = models.ForeignKey("catalog.Product", null=True, on_delete=models.SET_NULL)
    source_item_id = models.PositiveBigIntegerField()
    name = models.CharField(max_length=500)
    sku = models.CharField(max_length=100, blank=True)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        indexes = [models.Index(fields=["cart_key", "created_at"], name="business_cart_add_context")]
        constraints = [models.CheckConstraint(condition=models.Q(quantity__gte=1), name="business_cart_add_positive")]
