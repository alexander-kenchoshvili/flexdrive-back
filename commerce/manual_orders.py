from datetime import datetime, time
from decimal import Decimal
from uuid import uuid4

from django import forms
from django.contrib.admin.widgets import AutocompleteSelect
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone

from catalog.models import Product

from .accounting_reports import TBILISI
from .accounting_snapshots import build_purchase_snapshot, purchase_snapshot_fields
from .images import build_product_primary_image_snapshot
from .inventory import consume_order_inventory
from .models import (
    Order, OrderCheckoutSource, OrderItem, OrderPaymentMethod, OrderPaymentStatus, OrderStatus,
    PaymentProvider, PaymentTransaction, PaymentTransactionAction, PaymentTransactionStatus,
)
from .services import build_order_number, get_reserved_stock_quantities


def _tbilisi_date():
    return timezone.localdate(timezone=TBILISI)


class ManualOrderForm(forms.Form):
    submission_key = forms.UUIDField(widget=forms.HiddenInput, initial=uuid4)
    first_name = forms.CharField(label="სახელი", max_length=150)
    last_name = forms.CharField(label="გვარი", max_length=150)
    personal_number = forms.RegexField(
        label="პირადი ნომერი", regex=r"\A[0-9]{11}\Z", max_length=11, min_length=11,
        error_messages={"invalid": "შეიყვანე 11-ნიშნა პირადი ნომერი."},
        widget=forms.TextInput(attrs={"inputmode": "numeric", "autocomplete": "off"}),
    )
    phone = forms.CharField(label="ტელეფონი", max_length=50, widget=forms.TextInput(attrs={"type": "tel"}))
    email = forms.EmailField(label="ელფოსტა", required=False)
    product = forms.ModelChoiceField(
        label="პროდუქტი", queryset=Product.objects.all(),
        help_text="მოძებნე დასახელებით ან SKU-თი.",
    )
    quantity = forms.IntegerField(label="რაოდენობა", min_value=1, max_value=2147483647, initial=1)
    unit_price = forms.DecimalField(
        label="ერთეულის გასაყიდი ფასი (₾)", min_value=Decimal("0.01"), max_digits=10, decimal_places=2,
    )
    paid_on = forms.DateField(
        label="თანხის ჩარიცხვის თარიღი", initial=_tbilisi_date, input_formats=["%Y-%m-%d"],
        widget=forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
    )
    bank_reference = forms.CharField(
        label="საბანკო ტრანზაქციის ნომერი", max_length=120, required=False,
        help_text="თუ ამონაწერში ტრანზაქციის უნიკალური ნომერი ჩანს, მიუთითე დუბლირების თავიდან ასაცილებლად.",
    )
    confirmed_payment = forms.BooleanField(label="თანხა კომპანიის ანგარიშზე ჩარიცხულია")
    city = forms.CharField(label="ქალაქი", max_length=120, required=False)
    address_line = forms.CharField(label="მისამართი", max_length=255, required=False)
    status = forms.ChoiceField(
        label="გაგზავნის მდგომარეობა",
        choices=((OrderStatus.PROCESSING, "გასაგზავნია"), (OrderStatus.SHIPPED, "გაგზავნილია"),
                 (OrderStatus.DELIVERED, "ჩაბარებულია")),
        initial=OrderStatus.SHIPPED,
    )
    stock_already_adjusted = forms.BooleanField(
        label="მარაგი უკვე დაკლებულია", required=False,
        help_text="მონიშნე, თუ ამ გაყიდვის რაოდენობა მარაგიდან უკვე ჩამოწერე.",
    )
    note = forms.CharField(label="შენიშვნა", required=False, widget=forms.Textarea(attrs={"rows": 3}))

    def __init__(self, *args, admin_site, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["product"].widget = AutocompleteSelect(OrderItem._meta.get_field("product"), admin_site)
        self.fields["product"].widget.choices = self.fields["product"].choices

    def clean_paid_on(self):
        paid_on = self.cleaned_data["paid_on"]
        if paid_on > _tbilisi_date():
            raise ValidationError("ჩარიცხვის თარიღი მომავალში ვერ იქნება.")
        return paid_on

    def clean(self):
        data = super().clean()
        if data.get("status") == OrderStatus.PROCESSING:
            for field in ("city", "address_line"):
                if not data.get(field):
                    self.add_error(field, "გასაგზავნი შეკვეთისთვის შეავსე ეს ველი.")
        if "unit_price" in data and "quantity" in data:
            if data["unit_price"] * data["quantity"] > Decimal("9999999999.99"):
                self.add_error("unit_price", "შეკვეთის ჯამი დასაშვებ ზღვარს აღემატება.")
        return data


def record_manual_order(data):
    """Store an already received bank transfer without calling a payment provider."""
    key = data["submission_key"]
    existing = PaymentTransaction.objects.filter(
        idempotency_key=key, provider=PaymentProvider.MANUAL,
        payment_method=OrderPaymentMethod.BANK_TRANSFER, order__isnull=False,
    )
    duplicate_reference = PaymentTransaction.objects.filter(
        provider=PaymentProvider.MANUAL, provider_transaction_id=data["bank_reference"],
    )
    reference_error = {"bank_reference": "ამ ნომრით გადარიცხვა უკვე აღრიცხულია."}
    try:
        with transaction.atomic():
            recorded = existing.select_related("order").first()
            if recorded:
                return recorded.order, False
            if data["bank_reference"] and duplicate_reference.exists():
                raise ValidationError(reference_error)
            return _create_manual_order(data), True
    except (IntegrityError, ValidationError):
        # Concurrent retries roll back the extra order and any attempted stock movement.
        recorded = existing.select_related("order").first()
        if recorded:
            return recorded.order, False
        if data["bank_reference"] and duplicate_reference.exists():
            raise ValidationError(reference_error) from None
        raise


def _create_manual_order(data):
    try:
        product = Product.objects.select_for_update().get(pk=data["product"].pk)
    except Product.DoesNotExist:
        raise ValidationError({"product": "არჩეული პროდუქტი ვეღარ მოიძებნა."}) from None
    quantity = data["quantity"]
    adjusted = data["stock_already_adjusted"]
    if not adjusted:
        reserved = get_reserved_stock_quantities(product_ids=[product.pk]).get(product.pk, 0)
        if quantity > product.owned_stock_qty + product.stock_qty - reserved:
            raise ValidationError({"quantity": "არჩეული რაოდენობა თავისუფალ მარაგს აღემატება."})

    total = data["unit_price"] * quantity
    customer = {name: data[name] for name in (
        "first_name", "last_name", "personal_number", "phone", "email", "city", "address_line", "note",
    )}
    order = Order.objects.create(
        **customer, checkout_source=OrderCheckoutSource.MANUAL,
        payment_method=OrderPaymentMethod.BANK_TRANSFER, payment_status=OrderPaymentStatus.PAID,
        status=data["status"], delivery_provider="taxi", subtotal=total, total=total,
        stock_already_adjusted=adjusted, order_number=f"MAN-{uuid4().hex[:28]}",
    )
    order.order_number = build_order_number(order)
    order.save(update_fields=["order_number", "updated_at"])

    # Once stock has already been adjusted, its original cost layer is unknown.
    cost = {"purchase_cost_source": "unavailable"} if adjusted else purchase_snapshot_fields(
        build_purchase_snapshot(product),
    )
    OrderItem.objects.create(
        order=order, product=product, product_name=product.name, sku=product.sku,
        internal_sku=product.internal_sku or "", quantity=quantity,
        unit_price=data["unit_price"], line_total=total,
        primary_image_snapshot=build_product_primary_image_snapshot(product), **cost,
    )
    if not adjusted:
        consume_order_inventory(order=order, allow_safety_reserve=True)

    now = timezone.now()
    paid_at = now if data["paid_on"] == timezone.localdate(now, TBILISI) else datetime.combine(
        data["paid_on"], time.min, TBILISI,
    )
    PaymentTransaction.objects.create(
        order=order, provider=PaymentProvider.MANUAL, payment_method=OrderPaymentMethod.BANK_TRANSFER,
        action=PaymentTransactionAction.SALE, status=PaymentTransactionStatus.PAID, amount=total,
        captured_at=paid_at, idempotency_key=data["submission_key"],
        provider_transaction_id=data["bank_reference"],
    )
    return order
