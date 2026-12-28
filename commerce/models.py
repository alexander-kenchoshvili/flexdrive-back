import uuid
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, RegexValidator
from django.db import models, transaction
from django.db.models import Q
from django.utils import timezone

from catalog.models import Product, TimeStampedModel
from .accounting_snapshots import COST_FIELDS
from .credo_status import CredoStatus


class WingoReferenceData(models.Model):
    """Private, complete reference snapshot; independent of active checkout."""

    class AccountMode(models.TextChoices):
        TEST = "test", "სატესტო"
        PRODUCTION = "production", "სამუშაო"

    id = models.PositiveSmallIntegerField(primary_key=True, default=1, editable=False)
    account_mode = models.CharField("ანგარიშის რეჟიმი", max_length=16, choices=AccountMode.choices, editable=False)
    api_base_url = models.URLField("მონაცემების წყარო", max_length=500, editable=False)
    regions = models.JSONField(default=list, editable=False)
    localities = models.JSONField(default=list, editable=False)
    weight_ranges = models.JSONField(default=list, editable=False)
    delivery_types = models.JSONField(default=list, editable=False)
    tariffs = models.JSONField(default=list, editable=False)
    revision = models.CharField(max_length=64, editable=False)
    synced_at = models.DateTimeField("ბოლო წარმატებული განახლება", editable=False)

    class Meta:
        verbose_name = "Wingo ტარიფები"
        verbose_name_plural = "Wingo ტარიფები"
        constraints = [models.CheckConstraint(condition=Q(id=1), name="wingo_reference_singleton")]

    def __str__(self):
        return f"Wingo — {self.get_account_mode_display()}"


class WingoRegion(models.Model):
    """Stable local IDs; current names and availability live in the snapshot."""

    id = models.AutoField(primary_key=True)
    external_id = models.CharField(max_length=200, unique=True)


class WingoLocality(models.Model):
    id = models.AutoField(primary_key=True)
    external_id = models.CharField(max_length=200, unique=True)
    region = models.ForeignKey(WingoRegion, on_delete=models.PROTECT, related_name="localities")


class WingoShipment(models.Model):
    """Private outbound attempt. Frozen request survives an ambiguous HTTP result."""

    class State(models.TextChoices):
        NOT_SENT = "not_sent", "არ არის გაგზავნილი"
        SUBMITTING = "submitting", "იგზავნება — გადაამოწმეთ შედეგი"
        CREATED = "created", "გზავნილი შექმნილია"
        FAILED = "failed", "მოთხოვნა უარყოფილია"
        UNKNOWN = "unknown", "შედეგი გაურკვეველია — გადაამოწმეთ"

    order = models.OneToOneField("Order", on_delete=models.PROTECT, related_name="wingo_shipment")
    state = models.CharField(max_length=24, choices=State.choices, default=State.NOT_SENT, db_index=True)
    provider_order_id = models.CharField(max_length=200, unique=True, null=True, blank=True)
    tracking_number = models.CharField(max_length=200, unique=True, null=True, blank=True)
    parcel_count = models.PositiveSmallIntegerField(default=1)
    booked_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    carrier_status = models.PositiveSmallIntegerField(null=True, blank=True)
    carrier_updated_at = models.DateTimeField(null=True, blank=True)
    cancellation_verified_at = models.DateTimeField(null=True, editable=False)
    tracking_history = models.JSONField(default=list, blank=True, editable=False)
    tracking_checked_at = models.DateTimeField(null=True, blank=True)
    tracking_attempted_at = models.DateTimeField(null=True, blank=True)
    tracking_error = models.TextField(blank=True, default="")
    tracking_token = models.UUIDField(null=True, editable=False)
    tracking_lock_until = models.DateTimeField(null=True, editable=False)
    webhook_received_at = models.DateTimeField(null=True, editable=False)
    webhook_checked_at = models.DateTimeField(null=True, editable=False)
    request_payload = models.JSONField(default=dict, editable=False)
    account_mode = models.CharField(max_length=16, editable=False)
    api_base_url = models.URLField(max_length=500, editable=False)
    operation_token = models.UUIDField(null=True, editable=False)
    attempted_at = models.DateTimeField(null=True, blank=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    last_error = models.TextField(blank=True, default="")

    class Meta:
        verbose_name = "Wingo გზავნილი"
        verbose_name_plural = "Wingo გზავნილები"
        default_permissions = ()
        constraints = [
            models.CheckConstraint(condition=Q(parcel_count__gte=1, parcel_count__lte=1000),
                                   name="wingo_valid_parcels"),
            models.CheckConstraint(condition=Q(booked_price__isnull=True) | Q(booked_price__gte=0),
                                   name="wingo_nonnegative_price"),
            models.CheckConstraint(condition=~Q(state="created") | (
                Q(provider_order_id__isnull=False, tracking_number__isnull=False, submitted_at__isnull=False)
                & ~Q(provider_order_id="") & ~Q(tracking_number="")), name="wingo_created_identity"),
        ]


class EasywaySyncReport(models.Model):
    class Status(models.TextChoices):
        SUCCESS = "success", "წარმატებული"
        REVIEW = "review", "საჭიროა ყურადღება"
        FAILED = "failed", "შეცდომა"

    class Source(models.TextChoices):
        SCHEDULED = "scheduled", "პერიოდული შემოწმება"
        MANUAL = "manual", "ხელით შემოწმება"

    started_at = models.DateTimeField("დაწყება")
    finished_at = models.DateTimeField("დასრულება")
    source = models.CharField("წყარო", max_length=16, choices=Source.choices)
    status = models.CharField("შედეგი", max_length=16, choices=Status.choices, db_index=True)
    summary = models.TextField("შეჯამება")
    details = models.JSONField(default=dict, editable=False)

    class Meta:
        ordering = ("-started_at", "-pk")
        verbose_name = "EasyWay სინქრონიზაციის ანგარიში"
        verbose_name_plural = "EasyWay სინქრონიზაციის ანგარიშები"

    def __str__(self):
        return f"EasyWay - {self.get_status_display()} - {self.started_at:%Y-%m-%d %H:%M}"


class ProtectedFinancialQuerySet(models.QuerySet):
    def delete(self):
        raise ValidationError(
            "Hard deletion is disabled for financial records."
        )

    def hard_delete(self):
        return super().delete()


class ProtectedFinancialManager(models.Manager.from_queryset(ProtectedFinancialQuerySet)):
    pass


class OrderPaymentMethod(models.TextChoices):
    CASH_ON_DELIVERY = "cash_on_delivery", "Cash on delivery"
    CARD = "card", "Card"
    CREDO = "credo", "კრედოს დაფინანსება"
    BANK_TRANSFER = "bank_transfer", "საბანკო გადარიცხვა"


class OrderPaymentStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    AUTHORIZED = "authorized", "Authorized"
    PAID = "paid", "Paid"
    FAILED = "failed", "Failed"
    CANCELLED = "cancelled", "Cancelled"
    REFUND_PENDING = "refund_pending", "Refund pending"
    REFUNDED = "refunded", "Refunded"
    PARTIALLY_REFUNDED = "partially_refunded", "თანხა ნაწილობრივ დაბრუნებულია"


class OrderCheckoutSource(models.TextChoices):
    CART = "cart", "Cart"
    BUY_NOW = "buy_now", "Buy now"
    MANUAL = "manual", "ადმინიდან დამატებული"


ONLINE_CHECKOUT_SOURCES = (OrderCheckoutSource.CART, OrderCheckoutSource.BUY_NOW)


class OrderBuyerType(models.TextChoices):
    INDIVIDUAL = "individual", "Individual"
    LEGAL_ENTITY = "legal_entity", "Legal entity"


class StockReservationStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    COMPLETED = "completed", "Completed"
    EXPIRED = "expired", "Expired"
    RELEASED = "released", "Released"


class SupplierStockHoldStatus(models.TextChoices):
    ACTIVE = "active", "მოქმედი"
    EXPIRED = "expired", "ვადაგასული"
    MANUALLY_RELEASED = "manually_released", "ხელით მოხსნილი"
    ORDER_CANCELLED = "order_cancelled", "შეკვეთა გაუქმდა"


class PaymentProvider(models.TextChoices):
    MOCK = "mock", "Mock"
    MANUAL = "manual", "Manual"
    BOG = "bog", "Bank of Georgia"
    CREDO = "credo", "Credo Bank"


class PaymentTransactionAction(models.TextChoices):
    AUTHORIZE = "authorize", "Authorize"
    CAPTURE = "capture", "Capture"
    SALE = "sale", "Sale"
    CANCEL = "cancel", "Cancel"
    REFUND = "refund", "Refund"


class PaymentTransactionStatus(models.TextChoices):
    PENDING = "pending", "Pending"
    AUTHORIZED = "authorized", "Authorized"
    PAID = "paid", "Paid"
    FAILED = "failed", "Failed"
    CANCELLED = "cancelled", "Cancelled"
    REFUND_PENDING = "refund_pending", "Refund pending"
    REFUNDED = "refunded", "Refunded"


class OrderStatus(models.TextChoices):
    NEW = "new", "New"
    CONFIRMED = "confirmed", "Confirmed"
    PROCESSING = "processing", "Processing"
    SHIPPED = "shipped", "Shipped"
    DELIVERED = "delivered", "Delivered"
    CANCELLED = "cancelled", "Cancelled"


class EasywayShipmentState(models.TextChoices):
    NOT_SENT = "not_sent", "Not sent"
    SUBMITTING = "submitting", "Sending - verify before retry"
    CREATED = "created", "Created"
    FAILED = "failed", "Rejected - retry allowed"
    UNKNOWN = "unknown", "Unknown - manual check required"
    CANCELLING = "cancelling", "Cancelling - verify before retry"
    CANCELLED = "cancelled", "Cancelled"
    CANCEL_FAILED = "cancel_failed", "Cancellation rejected"
    CANCEL_UNKNOWN = "cancel_unknown", "Cancellation unknown - manual check required"


class EasywayRegion(TimeStampedModel):
    external_id = models.PositiveIntegerField(unique=True)
    name = models.CharField(max_length=120)
    is_active = models.BooleanField(default=True, db_index=True)
    is_internal_delivery = models.BooleanField(default=False, db_index=True)
    last_synced_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ("name", "external_id")
        indexes = [
            models.Index(fields=["is_active", "name"]),
        ]

    def __str__(self):
        return self.name


class EasywayCity(TimeStampedModel):
    region = models.ForeignKey(
        EasywayRegion,
        related_name="cities",
        on_delete=models.PROTECT,
    )
    external_id = models.PositiveIntegerField(unique=True)
    name = models.CharField(max_length=160)
    is_active = models.BooleanField(default=True, db_index=True)
    last_synced_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ("region__name", "name", "external_id")
        indexes = [
            models.Index(fields=["region", "is_active", "name"]),
        ]

    def __str__(self):
        return f"{self.region.name} - {self.name}"


class Cart(TimeStampedModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="carts",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    guest_token = models.UUIDField(unique=True, null=True, blank=True, db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        ordering = ("-updated_at", "-id")
        constraints = [
            models.UniqueConstraint(
                fields=["user"],
                condition=Q(user__isnull=False, is_active=True),
                name="commerce_one_active_cart_per_user",
            )
        ]

    def __str__(self):
        owner = self.user_id or self.guest_token or "anonymous"
        return f"Cart {self.pk} ({owner})"

    def _iter_items(self):
        prefetched = getattr(self, "_prefetched_objects_cache", {}).get("items")
        if prefetched is not None:
            return prefetched
        return self.items.select_related("product").all()

    @property
    def item_count(self):
        return sum(item.quantity for item in self._iter_items())

    @property
    def subtotal(self):
        return sum((item.line_total for item in self._iter_items()), Decimal("0.00"))

    @property
    def total(self):
        return self.subtotal

    @property
    def price_change_count(self):
        return sum(1 for item in self._iter_items() if item.price_changed)

    @property
    def has_price_changes(self):
        return self.price_change_count > 0


class CartItem(TimeStampedModel):
    cart = models.ForeignKey(
        Cart,
        related_name="items",
        on_delete=models.CASCADE,
    )
    product = models.ForeignKey(
        Product,
        related_name="cart_items",
        on_delete=models.PROTECT,
    )
    unit_price_snapshot = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    class Meta:
        ordering = ("created_at", "id")
        constraints = [
            models.UniqueConstraint(
                fields=["cart", "product"],
                name="commerce_unique_product_per_cart",
            ),
            models.CheckConstraint(
                condition=Q(unit_price_snapshot__gte=Decimal("0.00")),
                name="commerce_cart_item_price_nonnegative",
            ),
            models.CheckConstraint(
                condition=Q(quantity__gte=1),
                name="commerce_cart_item_quantity_positive",
            ),
        ]

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"

    def save(self, *args, **kwargs):
        if self.unit_price_snapshot is None and self.product_id:
            self.unit_price_snapshot = self.product.price
        super().save(*args, **kwargs)

    @property
    def line_total(self):
        return self.product.price * self.quantity

    @property
    def price_changed(self):
        return self.unit_price_snapshot != self.product.price

    @property
    def price_change_direction(self):
        if self.product.price > self.unit_price_snapshot:
            return "increase"
        if self.product.price < self.unit_price_snapshot:
            return "decrease"
        return "same"


class BuyNowSession(TimeStampedModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="buy_now_sessions",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    guest_token = models.UUIDField(null=True, blank=True, db_index=True)
    product = models.ForeignKey(
        Product,
        related_name="buy_now_sessions",
        on_delete=models.PROTECT,
    )
    unit_price_snapshot = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    class Meta:
        ordering = ("-updated_at", "-id")
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(user__isnull=False, guest_token__isnull=True)
                    | Q(user__isnull=True, guest_token__isnull=False)
                ),
                name="commerce_buy_now_session_requires_single_owner",
            ),
            models.UniqueConstraint(
                fields=["user"],
                condition=Q(user__isnull=False),
                name="commerce_one_buy_now_session_per_user",
            ),
            models.UniqueConstraint(
                fields=["guest_token"],
                condition=Q(guest_token__isnull=False),
                name="commerce_one_buy_now_session_per_guest",
            ),
            models.CheckConstraint(
                condition=Q(unit_price_snapshot__gte=Decimal("0.00")),
                name="commerce_buy_now_price_nonnegative",
            ),
            models.CheckConstraint(
                condition=Q(quantity__gte=1),
                name="commerce_buy_now_quantity_positive",
            ),
        ]

    def __str__(self):
        owner = self.user_id or self.guest_token or "anonymous"
        return f"Buy now {self.pk} ({owner})"

    def save(self, *args, **kwargs):
        if self.unit_price_snapshot is None and self.product_id:
            self.unit_price_snapshot = self.product.price
        super().save(*args, **kwargs)

    @property
    def line_total(self):
        return self.product.price * self.quantity

    @property
    def subtotal(self):
        return self.line_total

    @property
    def total(self):
        return self.line_total

    @property
    def price_changed(self):
        return self.unit_price_snapshot != self.product.price

    @property
    def price_change_direction(self):
        if self.product.price > self.unit_price_snapshot:
            return "increase"
        if self.product.price < self.unit_price_snapshot:
            return "decrease"
        return "same"


class WishlistItem(TimeStampedModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="wishlist_items",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
    )
    guest_token = models.UUIDField(null=True, blank=True, db_index=True)
    product = models.ForeignKey(
        Product,
        related_name="wishlist_items",
        on_delete=models.CASCADE,
    )

    class Meta:
        ordering = ("-created_at", "-id")
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(user__isnull=False, guest_token__isnull=True)
                    | Q(user__isnull=True, guest_token__isnull=False)
                ),
                name="commerce_wishlist_item_requires_single_owner",
            ),
            models.UniqueConstraint(
                fields=["user", "product"],
                condition=Q(user__isnull=False),
                name="commerce_unique_product_per_user_wishlist",
            ),
            models.UniqueConstraint(
                fields=["guest_token", "product"],
                condition=Q(guest_token__isnull=False),
                name="commerce_unique_product_per_guest_wishlist",
            ),
        ]
        indexes = [
            models.Index(fields=["user", "created_at"]),
            models.Index(fields=["guest_token", "created_at"], name="commerce_wi_guest_t_44b927_idx"),
        ]

    def __str__(self):
        owner = self.user_id or self.guest_token or "anonymous"
        return f"{owner}:{self.product_id}"


class Order(TimeStampedModel):
    objects = ProtectedFinancialManager()

    show_in_warehouse = models.BooleanField(
        "საწყობისთვის ჩვენება", default=False, db_default=False,
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="orders",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    public_token = models.UUIDField(default=uuid.uuid4, unique=True, db_index=True, editable=False)
    order_number = models.CharField(max_length=32, unique=True, blank=True, db_index=True)
    buyer_type = models.CharField(
        max_length=20,
        choices=OrderBuyerType.choices,
        default=OrderBuyerType.INDIVIDUAL,
        db_index=True,
    )
    company_name = models.CharField(max_length=255, blank=True, default="")
    company_identification_code = models.CharField(max_length=32, blank=True, default="")
    personal_number = models.CharField(
        "Personal number — პირადი ნომერი", max_length=11, blank=True, default="",
        validators=[RegexValidator(r"\A[0-9]{11}\Z", "შეიყვანე 11-ნიშნა პირადი ნომერი.")],
        help_text="ფიზიკური პირის ნომერი ტრანსპორტირების ზედნადების მოსამზადებლად; ძველ შეკვეთებზე შეიძლება ცარიელი იყოს.",
    )
    company_is_vat_registered = models.BooleanField(
        "დღგ-ის გადამხდელი (მყიდველის მითითებით)",
        null=True, blank=True, default=None,
        help_text="მყიდველის პასუხი შეკვეთის გაფორმებისას; სტატუსი ავტომატურად არ მოწმდება.",
    )
    checkout_source = models.CharField(
        max_length=20,
        choices=OrderCheckoutSource.choices,
        default=OrderCheckoutSource.CART,
        db_index=True,
    )
    payment_method = models.CharField(
        max_length=32,
        choices=OrderPaymentMethod.choices,
        default=OrderPaymentMethod.CASH_ON_DELIVERY,
    )
    payment_status = models.CharField(
        max_length=32,
        choices=OrderPaymentStatus.choices,
        default=OrderPaymentStatus.PENDING,
        db_index=True,
    )
    status = models.CharField(
        max_length=20,
        choices=OrderStatus.choices,
        default=OrderStatus.NEW,
        db_index=True,
    )
    stock_restored_at = models.DateTimeField(null=True, blank=True)
    stock_already_adjusted = models.BooleanField(
        "მარაგი შეკვეთის შექმნამდე დაკლებული იყო",
        default=False, db_default=False, editable=False,
    )
    subtotal = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    email = models.EmailField(blank=True, default="")
    phone = models.CharField(max_length=50)
    city = models.CharField(max_length=120)
    address_line = models.CharField(max_length=255)
    delivery_provider = models.CharField(max_length=20, blank=True, default="")
    delivery_region_id = models.PositiveIntegerField(null=True, blank=True)
    delivery_region_name = models.CharField(max_length=120, blank=True, default="")
    delivery_city_id = models.PositiveIntegerField(null=True, blank=True)
    delivery_city_name = models.CharField(max_length=120, blank=True, default="")
    carrier_delivery_cost = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    delivery_margin = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    delivery_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    shipping_weight_kg = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    shipping_length_cm = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    shipping_width_cm = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    shipping_height_cm = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )
    delivery_package_id = models.PositiveIntegerField(null=True, blank=True)
    delivery_service_slug = models.CharField(max_length=80, blank=True, default="")
    delivery_tariff_revision = models.CharField(max_length=64, blank=True, default="")
    delivery_provider_data = models.JSONField(default=dict, editable=False)
    easyway_shipment_state = models.CharField(
        max_length=20,
        choices=EasywayShipmentState.choices,
        default=EasywayShipmentState.NOT_SENT,
        db_index=True,
    )
    easyway_order_id = models.PositiveBigIntegerField(
        null=True,
        blank=True,
        unique=True,
    )
    easyway_last_error = models.TextField(blank=True, default="")
    easyway_last_attempt_at = models.DateTimeField(null=True, blank=True)
    easyway_submitted_at = models.DateTimeField(null=True, blank=True)
    easyway_tracking_status = models.CharField(max_length=80, blank=True, default="")
    easyway_tracking_at = models.DateTimeField(null=True, blank=True)
    easyway_tracking_history = models.JSONField(default=list, blank=True)
    easyway_tracking_checked_at = models.DateTimeField(null=True, blank=True)
    easyway_tracking_attempted_at = models.DateTimeField(null=True, blank=True)
    easyway_tracking_error = models.TextField(blank=True, default="")
    easyway_tracking_token = models.UUIDField(null=True, blank=True, editable=False)
    easyway_tracking_lock_until = models.DateTimeField(null=True, blank=True, editable=False)
    note = models.TextField(blank=True)
    terms_accepted_at = models.DateTimeField(null=True, blank=True)
    terms_version = models.CharField(max_length=80, blank=True, default="")
    terms_content_hash = models.CharField(max_length=64, blank=True, default="")
    terms_content_snapshot = models.JSONField(default=dict, blank=True)
    terms_url = models.CharField(max_length=500, blank=True, default="")
    terms_ip_address = models.GenericIPAddressField(null=True, blank=True)
    terms_user_agent = models.TextField(blank=True, default="")
    marketing_consent = models.BooleanField(default=False)
    marketing_context = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ("-created_at", "-id")
        permissions = (("view_accounting_report", "Can view and export accounting reports"),)
        constraints = [
            models.CheckConstraint(
                condition=Q(subtotal__gte=Decimal("0.00")),
                name="commerce_order_subtotal_nonnegative",
            ),
            models.CheckConstraint(
                condition=Q(total__gte=Decimal("0.00")),
                name="commerce_order_total_nonnegative",
            ),
        ]
        indexes = [
            models.Index(fields=["status", "created_at"]),
            models.Index(fields=["payment_method", "created_at"]),
            models.Index(fields=["payment_status", "created_at"]),
        ]

    def __str__(self):
        return self.order_number or f"Order {self.pk}"

    def delete(self, *args, allow_hard_delete=False, **kwargs):
        if not allow_hard_delete:
            raise ValidationError(
                "Hard deletion is disabled for orders. Cancel the order instead."
            )
        return super().delete(*args, **kwargs)


class CheckoutAttempt(TimeStampedModel):
    key = models.UUIDField(unique=True, db_index=True, editable=False)
    source = models.CharField(
        max_length=20,
        choices=[(source.value, source.label) for source in ONLINE_CHECKOUT_SOURCES],
    )
    owner_fingerprint = models.CharField(max_length=64)
    request_fingerprint = models.CharField(max_length=64)
    order = models.OneToOneField(
        Order,
        related_name="checkout_attempt",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )

    class Meta:
        ordering = ("-created_at", "-id")

    def __str__(self):
        return f"{self.source}:{self.key}"


class OrderItemQuerySet(ProtectedFinancialQuerySet):
    def update(self, **kwargs):
        if set(kwargs).intersection(COST_FIELDS):
            raise ValidationError("Historical purchase facts cannot be overwritten.")
        return super().update(**kwargs)


class OrderItem(TimeStampedModel):
    objects = models.Manager.from_queryset(OrderItemQuerySet)()

    order = models.ForeignKey(
        Order,
        related_name="items",
        on_delete=models.PROTECT,
    )
    product = models.ForeignKey(
        Product,
        related_name="order_items",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    product_name = models.CharField(max_length=255)
    sku = models.CharField(max_length=64)
    internal_sku = models.CharField("FlexDrive SKU at checkout", max_length=64, blank=True)
    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    line_total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    primary_image_snapshot = models.JSONField(default=dict, blank=True)
    purchase_unit_gross = models.DecimalField(
        "შესაძენი ერთეულის ფასი დღგ-ით (ისტორიული)",
        max_digits=10, decimal_places=2, null=True, blank=True, editable=False,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    purchase_cost_source = models.CharField(
        "შესაძენი ფასის წყარო",
        max_length=32, blank=True, default="", db_default="", editable=False,
        choices=(("catalog_supplier_price", "მომწოდებლის ფასი კატალოგიდან"),
                 ("unavailable", "მონაცემი არ არის")),
    )
    purchase_cost_recorded_at = models.DateTimeField(
        "შესაძენი ფასის დაფიქსირების დრო", null=True, blank=True, editable=False,
    )

    class Meta:
        ordering = ("id",)
        constraints = [
            models.CheckConstraint(
                condition=Q(purchase_unit_gross__isnull=True) | Q(purchase_unit_gross__gte=0),
                name="commerce_item_purchase_nonnegative",
            ),
            models.CheckConstraint(
                condition=Q(unit_price__gte=Decimal("0.00")),
                name="commerce_order_item_price_nonnegative",
            ),
            models.CheckConstraint(
                condition=Q(line_total__gte=Decimal("0.00")),
                name="commerce_order_item_total_nonnegative",
            ),
            models.CheckConstraint(
                condition=Q(quantity__gte=1),
                name="commerce_order_item_quantity_positive",
            ),
        ]

    @property
    def display_sku(self):
        # Historical orders retain their original identifier, even if the product changes.
        return self.internal_sku or self.sku

    def __str__(self):
        return f"{self.product_name} x {self.quantity}"

    def save(self, *args, **kwargs):
        if not self._state.adding:
            # A stale admin/model instance cannot replace historical facts.
            using = kwargs.get("using") or self._state.db
            saved = type(self).objects.using(using).filter(pk=self.pk).values(*COST_FIELDS).first()
            if saved is not None:
                for name, value in saved.items():
                    setattr(self, name, value)
        return super().save(*args, **kwargs)

    def delete(self, *args, allow_hard_delete=False, **kwargs):
        if not allow_hard_delete:
            raise ValidationError(
                "Hard deletion is disabled for order items."
            )
        return super().delete(*args, **kwargs)


class SupplierStockHold(TimeStampedModel):
    order_item = models.OneToOneField(
        OrderItem,
        verbose_name="შეკვეთის პროდუქტი",
        related_name="supplier_stock_hold",
        on_delete=models.PROTECT,
    )
    product = models.ForeignKey(
        Product,
        verbose_name="პროდუქტი",
        related_name="supplier_stock_holds",
        on_delete=models.PROTECT,
    )
    quantity = models.PositiveIntegerField(
        "რაოდენობა",
        validators=[MinValueValidator(1)],
    )
    supplier_stock_at_sale = models.PositiveIntegerField(
        "Cross Motors-ის ნაშთი გაყიდვისას",
        null=True,
        blank=True,
    )
    status = models.CharField(
        "მდგომარეობა",
        max_length=32,
        choices=SupplierStockHoldStatus.choices,
        default=SupplierStockHoldStatus.ACTIVE,
        db_index=True,
    )
    expires_at = models.DateTimeField("მოქმედებს თარიღამდე", db_index=True)
    released_at = models.DateTimeField(
        "მოხსნის დრო",
        null=True,
        blank=True,
    )
    released_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        verbose_name="ვინ მოხსნა",
        related_name="released_supplier_stock_holds",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    release_note = models.CharField(
        "მოხსნის მიზეზი",
        max_length=500,
        blank=True,
        default="",
    )

    class Meta:
        ordering = ("-created_at", "-id")
        verbose_name = "Cross Motors-ის დროებითი ჩამოკლება"
        verbose_name_plural = "Cross Motors-ის დროებითი ჩამოკლებები"
        constraints = [
            models.CheckConstraint(
                condition=Q(quantity__gte=1),
                name="commerce_supplier_hold_quantity_positive",
            ),
        ]
        indexes = [
            models.Index(fields=["status", "expires_at"]),
            models.Index(fields=["product", "status"]),
        ]

    def __str__(self):
        return (
            f"{self.order_item.order.order_number}: "
            f"{self.product.sku} x {self.quantity}"
        )

    @property
    def is_active(self):
        return (
            self.status == SupplierStockHoldStatus.ACTIVE
            and self.expires_at > timezone.now()
        )


class StockReservation(TimeStampedModel):
    token = models.UUIDField(default=uuid.uuid4, unique=True, db_index=True, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="stock_reservations",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    guest_token = models.UUIDField(null=True, blank=True, db_index=True)
    source = models.CharField(
        max_length=20,
        choices=[(source.value, source.label) for source in ONLINE_CHECKOUT_SOURCES],
        default=OrderCheckoutSource.CART,
        db_index=True,
    )
    status = models.CharField(
        max_length=20,
        choices=StockReservationStatus.choices,
        default=StockReservationStatus.ACTIVE,
        db_index=True,
    )
    expires_at = models.DateTimeField(db_index=True)
    completed_order = models.ForeignKey(
        Order,
        related_name="stock_reservations",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )
    completed_at = models.DateTimeField(null=True, blank=True)
    released_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ("-created_at", "-id")
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(user__isnull=False, guest_token__isnull=True)
                    | Q(user__isnull=True, guest_token__isnull=False)
                    | Q(
                        user__isnull=True,
                        guest_token__isnull=True,
                        status__in=(
                            StockReservationStatus.COMPLETED,
                            StockReservationStatus.EXPIRED,
                            StockReservationStatus.RELEASED,
                        ),
                    )
                ),
                name="commerce_stock_reservation_requires_single_owner",
            )
        ]
        indexes = [
            models.Index(fields=["status", "expires_at"]),
            models.Index(fields=["source", "status"]),
            models.Index(fields=["user", "status"]),
            models.Index(fields=["guest_token", "status"], name="commerce_sr_gst_st_idx"),
        ]

    def __str__(self):
        return f"Reservation {self.token} ({self.status})"

    @property
    def is_active(self):
        return self.status == StockReservationStatus.ACTIVE and self.expires_at > timezone.now()


class StockReservationItem(TimeStampedModel):
    reservation = models.ForeignKey(
        StockReservation,
        related_name="items",
        on_delete=models.CASCADE,
    )
    product = models.ForeignKey(
        Product,
        related_name="stock_reservation_items",
        on_delete=models.PROTECT,
    )
    unit_price_snapshot = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    class Meta:
        ordering = ("id",)
        constraints = [
            models.UniqueConstraint(
                fields=["reservation", "product"],
                name="commerce_unique_product_per_stock_reservation",
            ),
            models.CheckConstraint(
                condition=Q(unit_price_snapshot__gte=Decimal("0.00")),
                name="commerce_reservation_item_price_nonnegative",
            ),
            models.CheckConstraint(
                condition=Q(quantity__gte=1),
                name="commerce_reservation_item_quantity_positive",
            ),
        ]

    def __str__(self):
        return f"{self.product_id} x {self.quantity}"

    @property
    def line_total(self):
        return self.unit_price_snapshot * self.quantity


class CredoApplication(TimeStampedModel):
    """Private financing lifecycle, separate from cash receipt transactions.

    Bank response PII is never copied here; checkout_snapshot is our own private
    checkout evidence and follows the account-erasure policy. Cash settlement
    and customer-facing availability are separate from this lifecycle record.
    """

    class Offer(models.TextChoices):
        DAYAVI = "dayavi", "დაყავი"
        INSTALLMENT = "installment", "კრედოს განვადება"

    class SubmissionState(models.TextChoices):
        PREPARED = "prepared", "მომზადებულია"
        SUBMITTING = "submitting", "იგზავნება"
        SUBMITTED = "submitted", "გაგზავნილია ბანკში"
        UNKNOWN = "unknown", "შექმნის შედეგი გადასამოწმებელია"
        FAILED = "failed", "შექმნა ვერ შესრულდა"

    objects = ProtectedFinancialManager()
    public_token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    checkout_attempt = models.OneToOneField(
        CheckoutAttempt, on_delete=models.PROTECT, related_name="credo_application",
    )
    reservation = models.OneToOneField(
        StockReservation, on_delete=models.PROTECT, related_name="credo_application",
    )
    order = models.OneToOneField(
        Order, on_delete=models.PROTECT, related_name="credo_application", null=True, blank=True,
    )
    merchant_id = models.CharField(max_length=64, validators=[RegexValidator(r"\A[0-9]+\Z")])
    order_code = models.CharField(
        max_length=50, unique=True, validators=[RegexValidator(r"\A[A-Za-z0-9_]{1,50}\Z")],
    )
    requested_offer = models.CharField(max_length=16, choices=Offer.choices)
    requested_amount = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))],
    )
    currency = models.CharField(max_length=3, default="GEL")
    checkout_snapshot = models.JSONField(default=dict, blank=True)
    snapshot_digest = models.CharField(
        max_length=64, blank=True, validators=[RegexValidator(r"\A[0-9a-f]{64}\Z")],
    )
    submission_state = models.CharField(
        max_length=16, choices=SubmissionState.choices, default=SubmissionState.PREPARED,
    )
    redirect_url = models.URLField(max_length=500, blank=True)
    bank_status = models.SmallIntegerField(
        null=True, blank=True, choices=[(code.value, code.name) for code in CredoStatus],
    )
    last_observed_status = models.IntegerField(null=True, blank=True)
    needs_review = models.BooleanField(default=False)
    last_issue = models.CharField(max_length=80, blank=True)
    is_test = models.BooleanField(default=False, editable=False)
    start_attempted_at = models.DateTimeField(null=True, blank=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    signed_at = models.DateTimeField(null=True, blank=True)
    funding_completed_at = models.DateTimeField(null=True, blank=True)
    merchant_fee_rate = models.DecimalField(max_digits=5, decimal_places=4, default=Decimal("0.0300"), editable=False)
    purchase_queued_at = models.DateTimeField(null=True, blank=True, editable=False)
    bank_checked_at = models.DateTimeField(null=True, blank=True)
    bank_check_attempted_at = models.DateTimeField(null=True, blank=True)
    bank_check_lock_until = models.DateTimeField(null=True, blank=True)
    bank_check_token = models.UUIDField(null=True, editable=False)
    status_alert_started_at = models.DateTimeField(null=True, editable=False)
    daily_status_due_at = models.DateTimeField(null=True, editable=False)

    class Meta:
        ordering = ("-created_at", "-id")
        constraints = [
            models.CheckConstraint(condition=Q(requested_amount__gt=0), name="credo_requested_amount_positive"),
            models.CheckConstraint(condition=Q(currency="GEL"), name="credo_currency_gel"),
            models.CheckConstraint(
                condition=Q(requested_offer__in=("dayavi", "installment")), name="credo_requested_offer_valid",
            ),
            models.CheckConstraint(
                condition=Q(submission_state__in=("prepared", "submitting", "submitted", "unknown", "failed")),
                name="credo_submission_state_valid",
            ),
            models.CheckConstraint(
                condition=Q(bank_status__isnull=True) | Q(bank_status__in=[code.value for code in CredoStatus]),
                name="credo_effective_status_known",
            ),
        ]
        indexes = [
            models.Index(fields=["submission_state", "created_at"], name="credo_submission_created_idx"),
            models.Index(fields=["bank_status", "bank_check_attempted_at"], name="credo_status_check_idx"),
        ]

    def clean(self):
        super().clean()
        if not isinstance(self.checkout_snapshot, dict):
            raise ValidationError({"checkout_snapshot": "Checkout evidence must be an object."})
        if self.checkout_attempt_id and self.reservation_id:
            if self.checkout_attempt.source != self.reservation.source:
                raise ValidationError("Financing attempt and reservation must have the same checkout source.")
        if self.order_id and self.checkout_attempt_id:
            if self.checkout_attempt.order_id != self.order_id:
                raise ValidationError("Financing order must match the checkout attempt order.")

    def __str__(self):
        return f"Credo — {self.order_code}"

    def delete(self, *args, **kwargs):
        raise ValidationError("Hard deletion is disabled for financing applications.")


class PaymentTransaction(TimeStampedModel):
    objects = ProtectedFinancialManager()

    public_token = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
    )
    idempotency_key = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
    )
    order = models.ForeignKey(
        Order,
        related_name="payment_transactions",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )
    reservation = models.ForeignKey(
        StockReservation,
        related_name="payment_transactions",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )
    provider = models.CharField(
        max_length=32,
        choices=PaymentProvider.choices,
        default=PaymentProvider.MOCK,
        db_index=True,
    )
    payment_method = models.CharField(
        max_length=32,
        choices=OrderPaymentMethod.choices,
        default=OrderPaymentMethod.CARD,
    )
    action = models.CharField(
        max_length=32,
        choices=PaymentTransactionAction.choices,
        default=PaymentTransactionAction.AUTHORIZE,
        db_index=True,
    )
    status = models.CharField(
        max_length=32,
        choices=PaymentTransactionStatus.choices,
        default=PaymentTransactionStatus.PENDING,
        db_index=True,
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    currency = models.CharField(max_length=3, default="GEL")
    provider_order_id = models.CharField(max_length=120, blank=True, db_index=True)
    provider_transaction_id = models.CharField(max_length=120, blank=True, db_index=True)
    provider_action_id = models.CharField(max_length=120, blank=True, db_index=True)
    provider_reference = models.JSONField(default=dict, blank=True)
    checkout_snapshot = models.JSONField(default=dict, blank=True)
    redirect_url = models.URLField(max_length=500, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True, db_index=True)
    error_code = models.CharField(max_length=80, blank=True)
    error_message = models.TextField(blank=True)
    authorized_at = models.DateTimeField(null=True, blank=True)
    captured_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    refunded_at = models.DateTimeField(null=True, blank=True)

    # Operational monitoring only; these fields do not determine payment status.
    reconciliation_attempted_at = models.DateTimeField(null=True, blank=True)
    reconciliation_lock_until = models.DateTimeField(null=True, blank=True)
    reconciliation_token = models.UUIDField(null=True, blank=True, editable=False)
    reconciliation_issue = models.CharField(max_length=80, blank=True, default="")
    reconciliation_notified_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ("-created_at", "-id")
        constraints = [
            models.CheckConstraint(
                condition=Q(order__isnull=False) | Q(reservation__isnull=False),
                name="commerce_payment_requires_target",
            ),
            models.UniqueConstraint(
                fields=["provider", "provider_transaction_id"],
                condition=~Q(provider_transaction_id=""),
                name="commerce_unique_provider_transaction_id",
            ),
            models.UniqueConstraint(
                fields=["provider", "provider_action_id"],
                condition=~Q(provider_action_id=""),
                name="commerce_unique_provider_action_id",
            ),
            models.CheckConstraint(
                condition=Q(amount__gt=Decimal("0.00")),
                name="commerce_payment_amount_positive",
            ),
        ]
        indexes = [
            models.Index(fields=["provider", "status", "created_at"]),
            models.Index(
                fields=["provider", "provider_order_id"],
                name="commerce_pay_prov_order_idx",
            ),
            models.Index(fields=["order", "status"]),
            models.Index(fields=["reservation", "status"]),
        ]

    def __str__(self):
        provider = "საქართველოს ბანკი" if self.provider == PaymentProvider.BOG else self.get_provider_display()
        action = {
            "authorize": "ავტორიზაცია", "capture": "თანხის ჩამოჭრა", "sale": "გადახდა",
            "cancel": "გაუქმება", "refund": "თანხის დაბრუნება",
        }.get(self.action, self.get_action_display())
        status = {
            "pending": "მოლოდინში", "authorized": "ავტორიზებულია", "paid": "გადახდილია",
            "failed": "წარუმატებელია", "cancelled": "გაუქმებულია",
            "refund_pending": "დაბრუნება მოლოდინშია", "refunded": "დაბრუნებულია",
        }.get(self.status, self.get_status_display())
        if self.order_id:
            target = f"შეკვეთა {self.order.order_number}"
        elif self.reservation_id:
            target = f"ჯავშანი #{self.reservation_id}"
        else:
            target = "შეკვეთასთან / ჯავშანთან დაუკავშირებელია"
        return f"{provider} — {action} — {status} — {target}"

    def delete(self, *args, allow_hard_delete=False, **kwargs):
        if not allow_hard_delete:
            raise ValidationError(
                "Hard deletion is disabled for payment transactions."
            )
        return super().delete(*args, **kwargs)


class CredoStatementSettlementQuerySet(ProtectedFinancialQuerySet):
    def update(self, **kwargs):
        if any(key not in {"confirmed_by", "confirmed_by_id"} or value is not None for key, value in kwargs.items()):
            raise ValidationError("Confirmed Credo statement allocations cannot be edited.")
        return super().update(**kwargs)


class CredoStatementSettlement(TimeStampedModel):
    """Immutable per-application statement allocation; bank status alone is insufficient."""

    objects = CredoStatementSettlementQuerySet.as_manager()
    application = models.OneToOneField(CredoApplication, on_delete=models.PROTECT, related_name="statement_settlement")
    payment = models.OneToOneField(PaymentTransaction, on_delete=models.PROTECT, related_name="credo_settlement")
    gross_amount = models.DecimalField(max_digits=12, decimal_places=2)
    fee_amount = models.DecimalField(max_digits=12, decimal_places=2)
    net_amount = models.DecimalField(max_digits=12, decimal_places=2)
    received_on = models.DateField()
    statement_reference = models.CharField(max_length=120)
    confirmed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="credo_settlements_confirmed")

    class Meta:
        ordering = ("-received_on", "-pk")
        constraints = [
            models.CheckConstraint(condition=Q(gross_amount__gt=0), name="credo_settlement_gross_positive"),
            models.CheckConstraint(condition=Q(fee_amount__gte=0), name="credo_settlement_fee_nonnegative"),
            models.CheckConstraint(condition=Q(net_amount__gt=0), name="credo_settlement_net_positive"),
            models.CheckConstraint(condition=Q(gross_amount=models.F("fee_amount") + models.F("net_amount")), name="credo_settlement_balanced"),
        ]

    def save(self, *args, **kwargs):
        if self.pk:
            raise ValidationError("Confirmed Credo statement allocations cannot be edited.")
        return super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Confirmed Credo statement allocations cannot be deleted.")

    def __str__(self):
        return f"Credo statement — {self.application.order_code}"


class OrderReceipt(TimeStampedModel):
    """Immutable data snapshot used to reproduce an issued order receipt."""

    objects = ProtectedFinancialManager()

    order = models.OneToOneField(
        Order,
        related_name="receipt",
        on_delete=models.PROTECT,
    )
    public_token = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
    )
    template_version = models.CharField(max_length=32)
    document_snapshot = models.JSONField(default=dict)
    content_hash = models.CharField(max_length=64, db_index=True)
    issued_at = models.DateTimeField(default=timezone.now, db_index=True)

    class Meta:
        ordering = ("-issued_at", "-id")

    def __str__(self):
        return f"Receipt {self.order.order_number} ({self.template_version})"

    def delete(self, *args, allow_hard_delete=False, **kwargs):
        if not allow_hard_delete:
            raise ValidationError(
                "Hard deletion is disabled for order receipts."
            )
        return super().delete(*args, **kwargs)


class ReturnDisposition(models.TextChoices):
    NOT_PURCHASED = "not_purchased", "მომწოდებლისგან ჯერ არ შემიძენია"
    ON_HAND = "on_hand", "უკვე შეძენილია და ჩემთანაა"
    FROM_CUSTOMER = "from_customer", "მომხმარებლისგან უკან ველოდები"


class ReturnReceiptStatus(models.TextChoices):
    NOT_REQUIRED = "not_required", "ნივთის მიღება საჭირო არ არის"
    AWAITING = "awaiting", "ნივთის დაბრუნებას ველოდებით"
    RECEIVED = "received", "მიღებულია და შემოწმებულია"


class ReturnHistoryQuerySet(models.QuerySet):
    def delete(self):
        raise ValidationError("დაბრუნებისა და მარაგის ისტორიის წაშლა დაუშვებელია.")


class ReturnHistoryModel(TimeStampedModel):
    objects = models.Manager.from_queryset(ReturnHistoryQuerySet)()

    class Meta:
        abstract = True

    def delete(self, *args, **kwargs):
        raise ValidationError("დაბრუნებისა და მარაგის ისტორიის წაშლა დაუშვებელია.")


class OrderReturn(ReturnHistoryModel):
    """Physical return facts. Payment state remains in PaymentTransaction."""

    order = models.OneToOneField(
        Order, on_delete=models.PROTECT, related_name="return_case", verbose_name="შეკვეთა",
    )
    disposition = models.CharField("ნივთების მდგომარეობა", max_length=24, choices=ReturnDisposition.choices)
    receipt_status = models.CharField(
        "მიღების მდგომარეობა", max_length=24, choices=ReturnReceiptStatus.choices,
        default=ReturnReceiptStatus.AWAITING, db_index=True,
    )
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
        related_name="requested_order_returns", verbose_name="დააფიქსირა",
    )
    received_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="received_order_returns", verbose_name="მიიღო და შეამოწმა",
    )
    received_at = models.DateTimeField("მიღებისა და შემოწმების დრო", null=True, blank=True)
    wingo_return_tracking_number = models.CharField(
        "Wingo-ს უკუგზავნილის ნომერი", max_length=200, unique=True, null=True, blank=True, editable=False,
    )

    class Meta:
        verbose_name = "დაბრუნება"
        verbose_name_plural = "დასაბრუნებელი ნივთები"
        ordering = ("-created_at", "-pk")
        default_permissions = ("view", "change")
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(disposition="not_purchased", receipt_status="not_required", received_at__isnull=True)
                    | Q(disposition="from_customer", receipt_status="awaiting", received_at__isnull=True)
                    | Q(disposition__in=["on_hand", "from_customer"], receipt_status="received", received_at__isnull=False)
                ),
                name="commerce_return_receipt_state",
            ),
        ]

    def __str__(self):
        return f"{self.order.order_number} — {self.get_receipt_status_display()}"


class OrderReturnLine(ReturnHistoryModel):
    return_case = models.ForeignKey(
        OrderReturn, on_delete=models.PROTECT, related_name="lines", verbose_name="დაბრუნება",
    )
    order_item = models.OneToOneField(
        OrderItem, on_delete=models.PROTECT, related_name="return_line", verbose_name="შეკვეთის პროდუქტი",
    )
    expected_quantity = models.PositiveIntegerField("მოსალოდნელი რაოდენობა", validators=[MinValueValidator(1)])
    saleable_quantity = models.PositiveIntegerField("გასაყიდად ვარგისი", default=0)
    unsaleable_quantity = models.PositiveIntegerField("გასაყიდად უვარგისი", default=0)
    inspected_at = models.DateTimeField("შემოწმების დრო", null=True, blank=True)

    class Meta:
        verbose_name = "დაბრუნების პროდუქტი"
        verbose_name_plural = "დაბრუნების პროდუქტები"
        default_permissions = ("view",)
        constraints = [
            models.CheckConstraint(condition=Q(expected_quantity__gte=1), name="commerce_return_qty_positive"),
            models.CheckConstraint(
                condition=(
                    Q(inspected_at__isnull=True, saleable_quantity=0, unsaleable_quantity=0)
                    | (Q(inspected_at__isnull=False)
                       & Q(expected_quantity=models.F("saleable_quantity") + models.F("unsaleable_quantity")))
                ),
                name="commerce_return_full_inspection",
            ),
        ]

    def clean(self):
        super().clean()
        if self.order_item_id and self.return_case_id:
            if self.order_item.order_id != self.return_case.order_id:
                raise ValidationError("პროდუქტი ამ შეკვეთას არ ეკუთვნის.")
            if self.expected_quantity != self.order_item.quantity:
                raise ValidationError("საჭიროა შეკვეთის პროდუქტის სრული რაოდენობა.")

    def __str__(self):
        return f"{self.order_item.product_name} × {self.expected_quantity}"


class OwnedStockLotQuerySet(ReturnHistoryQuerySet):
    def update(self, **kwargs):
        raise ValidationError("მარაგის მიღების ისტორიული ჩანაწერის შეცვლა დაუშვებელია.")

    def bulk_create(self, *args, **kwargs):
        raise ValidationError("მარაგის მიღება აღრიცხეთ მიღების მოქმედებით.")


class OwnedStockLot(ReturnHistoryModel):
    """Immutable receipt; sale allocations determine the available balance."""

    objects = models.Manager.from_queryset(OwnedStockLotQuerySet)()
    return_line = models.ForeignKey(
        OrderReturnLine, on_delete=models.PROTECT, related_name="stock_lots", verbose_name="მიღების წყარო",
    )
    batch_number = models.PositiveIntegerField("პარტიის ნომერი", default=1, validators=[MinValueValidator(1)])
    product = models.ForeignKey(
        Product, on_delete=models.PROTECT, related_name="owned_stock_lots", verbose_name="პროდუქტი",
    )
    quantity = models.PositiveIntegerField("მიღებული რაოდენობა", validators=[MinValueValidator(1)])
    purchase_unit_gross = models.DecimalField(
        "ისტორიული შესყიდვის ფასი დღგ-ით", max_digits=10, decimal_places=2,
        null=True, blank=True, validators=[MinValueValidator(Decimal("0.00"))],
    )
    purchase_cost_recorded_at = models.DateTimeField("ფასის დაფიქსირების დრო", null=True, blank=True)
    source_lot = models.ForeignKey(
        "self", on_delete=models.PROTECT, null=True, blank=True,
        related_name="subsequent_receipts", verbose_name="წინა მიღების პარტია",
    )

    class Meta:
        verbose_name = "FlexDrive-ის მარაგის მიღება"
        verbose_name_plural = "FlexDrive-ის მარაგი"
        ordering = ("created_at", "pk")
        default_permissions = ("view",)
        constraints = [
            models.UniqueConstraint(fields=["return_line", "batch_number"], name="commerce_owned_lot_receipt_unique"),
            models.CheckConstraint(condition=Q(quantity__gte=1), name="commerce_owned_lot_qty_positive"),
            models.CheckConstraint(condition=Q(batch_number__gte=1), name="commerce_owned_lot_batch_positive"),
            models.CheckConstraint(
                condition=Q(purchase_unit_gross__isnull=True) | Q(purchase_unit_gross__gte=0),
                name="commerce_owned_lot_cost_nonnegative",
            ),
        ]

    def clean(self):
        super().clean()
        if self.return_line_id:
            line = self.return_line
            if self.product_id != line.order_item.product_id:
                raise ValidationError("მარაგის პროდუქტი დაბრუნებულ პროდუქტს არ ემთხვევა.")
            if not line.inspected_at or self.quantity > line.saleable_quantity:
                raise ValidationError("მარაგში დასამატებელი რაოდენობა მიღებულ ვარგის რაოდენობას აჭარბებს.")
            already_received = line.stock_lots.exclude(pk=self.pk).aggregate(total=models.Sum("quantity"))["total"] or 0
            if already_received + self.quantity > line.saleable_quantity:
                raise ValidationError("ამ დაბრუნების ვარგისი რაოდენობა უკვე აღრიცხულია მარაგში.")

    @transaction.atomic
    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("მარაგის მიღების ისტორიული ჩანაწერის შეცვლა დაუშვებელია.")
        # Global inventory writer order: product, then lot/receipt rows.
        product = Product.objects.select_for_update().get(pk=self.product_id)
        # Serialize all receipt batches for one line before checking their sum.
        if self.return_line_id:
            self.return_line = OrderReturnLine.objects.select_for_update().get(pk=self.return_line_id)
        self.full_clean()
        result = super().save(*args, **kwargs)
        changes = {"owned_stock_qty": models.F("owned_stock_qty") + self.quantity}
        if product.status == "archived" and product.supplier_missing and product.internal_sku:
            changes["status"] = "published"
        Product.objects.filter(pk=product.pk).update(**changes)
        from .inventory import inventory_changed
        inventory_changed()
        return result

    def __str__(self):
        return f"{self.product.internal_sku or self.product.name} × {self.quantity}"


class OrderItemInventory(ReturnHistoryModel):
    """Actual source and total historical cost fixed when the sale consumes stock."""

    objects = models.Manager.from_queryset(OwnedStockLotQuerySet)()
    order_item = models.OneToOneField(OrderItem, on_delete=models.PROTECT, related_name="inventory")
    external_quantity = models.PositiveIntegerField("გარე მარაგიდან რაოდენობა")
    external_source = models.CharField("გარე მარაგის წყარო", max_length=32)
    purchase_total_gross = models.DecimalField(
        "ისტორიული შესყიდვის ჯამი დღგ-ით", max_digits=16, decimal_places=2, null=True,
    )

    class Meta:
        default_permissions = ("view",)
        constraints = [models.CheckConstraint(
            condition=Q(purchase_total_gross__isnull=True) | Q(purchase_total_gross__gte=0),
            name="commerce_inventory_cost_nonnegative",
        )]

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("გაყიდვის მარაგის ისტორიის შეცვლა დაუშვებელია.")
        return super().save(*args, **kwargs)


class OwnedStockAllocationQuerySet(ReturnHistoryQuerySet):
    def update(self, **kwargs):
        if set(kwargs) != {"restored_at"} or kwargs["restored_at"] is None:
            raise ValidationError("მარაგის ჩამოკლების ისტორიის შეცვლა დაუშვებელია.")
        return super().update(**kwargs)


class OwnedStockAllocation(ReturnHistoryModel):
    objects = models.Manager.from_queryset(OwnedStockAllocationQuerySet)()
    lot = models.ForeignKey(OwnedStockLot, on_delete=models.PROTECT, related_name="allocations")
    inventory = models.ForeignKey(OrderItemInventory, on_delete=models.PROTECT, related_name="allocations")
    quantity = models.PositiveIntegerField("გაყიდული რაოდენობა", validators=[MinValueValidator(1)])
    restored_at = models.DateTimeField("გაუქმებისას აღდგენის დრო", null=True, blank=True)

    class Meta:
        default_permissions = ("view",)
        constraints = [
            models.UniqueConstraint(fields=["inventory", "lot"], name="commerce_inventory_lot_unique"),
            models.CheckConstraint(condition=Q(quantity__gte=1), name="commerce_allocation_qty_positive"),
        ]

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError("მარაგის ჩამოკლების ისტორიის შეცვლა დაუშვებელია.")
        return super().save(*args, **kwargs)
