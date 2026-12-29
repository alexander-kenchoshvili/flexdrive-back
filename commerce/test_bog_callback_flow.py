import base64
import json
import uuid
from datetime import timedelta
from decimal import Decimal
from unittest.mock import Mock, patch

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from django.contrib.auth import get_user_model
from django.test import Client, override_settings
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITransactionTestCase

from catalog.models import (
    Category,
    Product,
    ProductStatus,
    ProductSupplierSource,
)

from .bog_callbacks import (
    reconcile_bog_payment,
    verify_bog_callback_signature,
)
from .bog_payments import (
    BogCreateOrderResult,
    BogPaymentDetails,
    BogRefundResult,
    BogTransportError,
    parse_bog_payment_details,
)
from .bog_refunds import request_bog_full_refund
from .card_payments import _snapshot_hash
from .delivery_quotes import build_delivery_quote
from .models import (
    BuyNowSession,
    Cart,
    CartItem,
    CheckoutAttempt,
    Order,
    OrderCheckoutSource,
    OrderPaymentMethod,
    OrderPaymentStatus,
    PaymentTransaction,
    PaymentTransactionStatus,
    StockReservation,
    StockReservationStatus,
    SupplierStockHold,
)
CALLBACK_TEST_SETTINGS = {
    "CASH_ON_DELIVERY_ENABLED": True,
    "BOG_PAYMENTS_ENABLED": True,
    "BOG_CLIENT_ID": "test-client",
    "BOG_CLIENT_SECRET": "test-secret",
    "BOG_CALLBACK_PUBLIC_URL": (
        "https://flexdrive-back.example/api/commerce/payments/bog/callback/"
    ),
    "BOG_FRONTEND_SUCCESS_URL": (
        "https://flexdrive-front.example/checkout/payment/success"
    ),
    "BOG_FRONTEND_FAIL_URL": (
        "https://flexdrive-front.example/checkout/payment/fail"
    ),
    "BOG_ORDER_TTL_MINUTES": 15,
    "BOG_STOCK_RESERVATION_TTL_SECONDS": 1020,
    "BOG_CALLBACK_MAX_BODY_BYTES": 256 * 1024,
}


class BogCallbackFlowTests(APITransactionTestCase):
    serialized_rollback = True

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
        )
        cls.public_key_pem = (
            cls.private_key.public_key()
            .public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo,
            )
            .decode("ascii")
        )

    def setUp(self):
        self.settings_override = override_settings(
            **CALLBACK_TEST_SETTINGS,
            BOG_CALLBACK_PUBLIC_KEY=self.public_key_pem,
        )
        self.settings_override.enable()
        self.addCleanup(self.settings_override.disable)
        self.stock_reserve_patcher = patch(
            "catalog.models.CUSTOMER_STOCK_RESERVE_QTY",
            0,
        )
        self.stock_reserve_patcher.start()
        self.addCleanup(self.stock_reserve_patcher.stop)

        self.user = get_user_model().objects.create_user(
            username="callback-buyer@example.com",
            email="callback-buyer@example.com",
            password="Password123!",
            is_active=True,
        )
        self.category = Category.objects.create(
            name="Callback Brakes",
            slug="callback-brakes",
            sort_order=1,
        )
        from .test_wingo import reference_client, sample
        from .wingo_references import refresh_wingo_references
        from .models import WingoLocality
        from .delivery_quotes import resolve_delivery_location
        # Keep established bank/stock amounts while switching the active courier.
        # These are valid personal test tariffs, not the live Wingo account prices.
        self.courier_data = sample()
        for row, amount in zip(self.courier_data["tariffs"], (10, 12, 16)):
            row["standardTbilisi"] = amount
            row["isCustom"] = True
        self.courier_data["tariffs"][0]["standardRegion"] = 12
        refresh_wingo_references(client=reference_client(self.courier_data))
        mapping = WingoLocality.objects.get(external_id="oayK3wTbTlSTuvTHkTHc")
        self.delivery_region = resolve_delivery_location(mapping.region_id, mapping.pk)
        self.delivery_city = self.delivery_region
        self.product = Product.objects.create(
            category=self.category,
            name="Callback brake disc",
            slug="callback-brake-disc",
            sku="CBD-100",
            internal_sku="FD-03-0001",
            short_description="Brake disc",
            description="Brake disc",
            price=Decimal("90.00"),
            stock_qty=3,
            shipping_weight_kg=Decimal("1.000"),
            shipping_length_cm=Decimal("20.00"),
            shipping_width_cm=Decimal("15.00"),
            shipping_height_cm=Decimal("10.00"),
            status=ProductStatus.PUBLISHED,
        )
        self.client.force_authenticate(user=self.user)
        self.recaptcha_patcher = patch(
            "commerce.views.validate_recaptcha",
            return_value=True,
        )
        self.recaptcha_patcher.start()
        self.addCleanup(self.recaptcha_patcher.stop)

        self.provider_client = Mock()
        self.provider_patcher = patch(
            "commerce.card_payments.BogPaymentsClient.from_settings",
            return_value=self.provider_client,
        )
        self.provider_patcher.start()
        self.addCleanup(self.provider_patcher.stop)

    def _checkout_payload(
        self,
        *,
        source=OrderCheckoutSource.CART,
        items=None,
    ):
        if items is None:
            items = (
                Cart.objects.get(user=self.user)
                .items.select_related("product")
                .order_by("id")
            )
        quote = build_delivery_quote(
            source=source,
            items=items,
            region=self.delivery_region,
            city=self.delivery_city,
        )
        return {
            "first_name": "Nino",
            "personal_number": "00000000001",
            "last_name": "Beridze",
            "email": "nino@example.com",
            "phone": "555123456",
            "city": getattr(self, "actual_destination", "Tbilisi"),
            "delivery_region_id": self.delivery_region.region_id,
            "delivery_city_id": self.delivery_city.external_id,
            "delivery_quote_token": quote["quote_token"],
            "address_line": "Saburtalo 1",
            "note": "",
            "terms_accepted": True,
            "payment_method": OrderPaymentMethod.CARD,
            "recaptcha_token": "test-token",
        }

    def _provider_result(self, order_id):
        return BogCreateOrderResult(
            order_id=order_id,
            redirect_url=f"https://payment.bog.ge/?order_id={order_id}",
            details_url=(
                "https://api.bog.ge/payments/v1/receipt/"
                f"{order_id}"
            ),
            provider_reference={"id": order_id},
        )

    def _start_cart_payment(
        self,
        *,
        quantity=1,
        order_id="bog-callback-order-1",
        provider_error=None,
    ):
        cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(
            cart=cart,
            product=self.product,
            quantity=quantity,
            unit_price_snapshot=self.product.price,
        )
        if provider_error is None:
            self.provider_client.create_order.return_value = (
                self._provider_result(order_id)
            )
        else:
            self.provider_client.create_order.side_effect = provider_error
        response = self.client.post(
            reverse("commerce-cart-card-payment-start"),
            self._checkout_payload(),
            format="json",
            HTTP_IDEMPOTENCY_KEY=str(uuid.uuid4()),
        )
        return cart, response, PaymentTransaction.objects.get()

    def _start_buy_now_payment(self, *, quantity=1, order_id="bog-buy-now-1"):
        session = BuyNowSession.objects.create(
            user=self.user,
            product=self.product,
            unit_price_snapshot=self.product.price,
            quantity=quantity,
        )
        self.provider_client.create_order.return_value = self._provider_result(
            order_id
        )
        response = self.client.post(
            reverse("commerce-buy-now-card-payment-start"),
            self._checkout_payload(
                source=OrderCheckoutSource.BUY_NOW,
                items=[session],
            ),
            format="json",
            HTTP_IDEMPOTENCY_KEY=str(uuid.uuid4()),
        )
        return session, response, PaymentTransaction.objects.get()

    def _callback_payload(
        self,
        payment,
        *,
        callback_status="completed",
        order_id=None,
        amount=None,
        currency="GEL",
        payment_method="card",
        payment_option="direct_debit",
        transaction_id=None,
        capture="automatic",
    ):
        amount = Decimal(amount if amount is not None else payment.amount)
        transaction_id = (
            transaction_id
            if transaction_id is not None
            else f"transaction-{payment.public_token}"
        )
        return {
            "event": "order_payment",
            "zoned_request_time": "2026-06-23T12:00:00.000000Z",
            "body": {
                "order_id": order_id or payment.provider_order_id,
                "industry": "ecommerce",
                "capture": capture,
                "external_order_id": f"FD-{payment.public_token}",
                "order_status": {
                    "key": callback_status,
                    "value": callback_status,
                },
                "buyer": {
                    "full_name": "Nino Beridze",
                    "email": "nino@example.com",
                    "phone_number": "555123456",
                },
                "purchase_units": {
                    "request_amount": f"{amount:.2f}",
                    "transfer_amount": (
                        f"{amount:.2f}"
                        if callback_status == "completed"
                        else "0.00"
                    ),
                    "refund_amount": "0.00",
                    "currency_code": currency,
                },
                "payment_detail": {
                    "transfer_method": {
                        "key": payment_method,
                        "value": "Card",
                    },
                    "payment_option": payment_option,
                    "transaction_id": (
                        transaction_id
                        if callback_status == "completed"
                        else ""
                    ),
                    "payer_identifier": "548888xxxxxx9893",
                    "card_expiry_date": "03/30",
                    "auth_code": "123456",
                    "code": "100",
                },
            },
        }

    def _signed_callback_request(self, payload, *, raw_body=None, signature=None):
        raw_body = raw_body or json.dumps(
            payload,
            ensure_ascii=False,
            separators=(",", ":"),
        ).encode("utf-8")
        if signature is None:
            signature = base64.b64encode(
                self.private_key.sign(
                    raw_body,
                    padding.PKCS1v15(),
                    hashes.SHA256(),
                )
            ).decode("ascii")
        return self.client.generic(
            "POST",
            reverse("commerce-bog-payment-callback"),
            raw_body,
            content_type="application/json",
            HTTP_CALLBACK_SIGNATURE=signature,
        )

    def test_bank_confirmation_preserves_buffer_after_runtime_price_change(self):
        with self.settings(WINGO_DELIVERY_BUFFER_GEL=Decimal("2.50")):
            _, response, payment = self._start_cart_payment()
        self.assertEqual(response.status_code, 201, response.data)
        frozen = payment.checkout_snapshot["delivery"]
        self.assertEqual(frozen["delivery_margin"], "2.50")
        self.assertEqual(Decimal(frozen["customer_delivery_price"]), Decimal(frozen["carrier_delivery_cost"]) + Decimal("2.50"))
        with self.settings(WINGO_DELIVERY_BUFFER_GEL=Decimal("9.00")):
            completed = self._signed_callback_request(self._callback_payload(payment))
        self.assertEqual(completed.status_code, 200, completed.data)
        payment.refresh_from_db()
        self.assertEqual(payment.order.delivery_margin, Decimal("2.50"))
        self.assertEqual(payment.order.delivery_price, Decimal(frozen["customer_delivery_price"]))
        self.assertEqual(payment.order.carrier_delivery_cost, Decimal(frozen["carrier_delivery_cost"]))
        self.assertEqual(payment.order.total, payment.amount)

    def test_crossmotors_stock_exception_and_later_reset_keep_paid_callback_idempotent(self):
        self.stock_reserve_patcher.stop()
        self.product.supplier_source = "cross_motors"
        self.product.supplier_stock_qty = 3
        self.product.crossmotors_safety_reserve_disabled = True
        self.product.save()
        _, response, payment = self._start_cart_payment()
        self.assertEqual(response.status_code, 201, response.data)
        Product.objects.filter(pk=self.product.pk).update(crossmotors_safety_reserve_disabled=False)
        for _ in range(2):
            response = self._signed_callback_request(self._callback_payload(payment))
            self.assertEqual(response.status_code, 200, response.data)
        payment.refresh_from_db()
        self.product.refresh_from_db()
        self.assertIsNotNone(payment.order_id)
        self.assertEqual(payment.status, "paid")
        self.assertEqual(self.product.stock_qty, 2)
        self.assertEqual(self.product.customer_available_stock_qty, 0)
        self.assertEqual(payment.order.items.get().inventory.external_quantity, 1)
        self.assertEqual(payment.order.items.get().supplier_stock_hold.quantity, 1)
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(self.provider_client.create_order.call_count, 1)

    def test_fast_service_and_amount_survive_a_late_bank_confirmation_without_requote(self):
        from .models import WingoReferenceData
        from .test_wingo_services import moment
        original = self._checkout_payload

        def fast_payload(**kwargs):
            payload = original(**kwargs)
            items = kwargs.get("items") or Cart.objects.get(user=self.user).items.select_related("product").all()
            quote = build_delivery_quote(source=kwargs.get("source", "cart"), items=items,
                region=self.delivery_region, city=self.delivery_city, service_slug="fast")
            payload.update(delivery_service_slug="fast", delivery_quote_token=quote["quote_token"])
            return payload

        with patch("django.utils.timezone.now", return_value=moment()), patch.object(self, "_checkout_payload", side_effect=fast_payload):
            _, response, payment = self._start_cart_payment()
        self.assertEqual(response.status_code, 201, response.data)
        frozen = payment.checkout_snapshot["delivery"]
        self.assertEqual((frozen["service_slug"], frozen["delivery_type_id"]), ("fast", 2))
        WingoReferenceData.objects.all().delete()
        with patch("django.utils.timezone.now", return_value=moment(hour=14)):
            completed = self._signed_callback_request(self._callback_payload(payment))
        self.assertEqual(completed.status_code, 200, completed.data)
        payment.refresh_from_db()
        order = payment.order
        self.assertEqual((order.delivery_service_slug, order.delivery_provider_data["delivery_type_id"]), ("fast", 2))
        self.assertEqual(order.delivery_price, Decimal(frozen["customer_delivery_price"]))
        self.assertEqual(order.total, payment.amount)
        self.assertEqual(order.delivery_provider_data["schedule"], frozen["schedule"])

    def test_company_vat_status_validation_and_fingerprint(self):
        from .serializers import CheckoutSerializer
        from .services import build_checkout_request_fingerprint

        cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=cart, product=self.product, quantity=1, unit_price_snapshot=self.product.price)
        payload = {
            **self._checkout_payload(), "payment_method": "cash_on_delivery", "buyer_type": "legal_entity",
            "company_name": "Test LLC", "company_identification_code": "123456789",
        }
        for value in (None, "invalid"):
            serializer = CheckoutSerializer(data={**payload, "company_is_vat_registered": value})
            self.assertFalse(serializer.is_valid())
            self.assertIn("company_is_vat_registered", serializer.errors)
        fingerprints = []
        for value in (True, False):
            serializer = CheckoutSerializer(data={**payload, "company_is_vat_registered": value})
            self.assertTrue(serializer.is_valid(), serializer.errors)
            self.assertIs(serializer.validated_data["company_is_vat_registered"], value)
            fingerprints.append(build_checkout_request_fingerprint(source="cart", validated_data=serializer.validated_data))
        self.assertNotEqual(*fingerprints)
        serializer = CheckoutSerializer(data={**payload, "buyer_type": "individual", "company_is_vat_registered": True})
        self.assertTrue(serializer.is_valid(), serializer.errors)
        self.assertIsNone(serializer.validated_data["company_is_vat_registered"])

    def test_individual_personal_number_validation_and_fingerprint(self):
        from .serializers import CheckoutSerializer
        from .services import build_checkout_request_fingerprint

        cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=cart, product=self.product, quantity=1, unit_price_snapshot=self.product.price)
        payload = {**self._checkout_payload(), "payment_method": "cash_on_delivery"}
        for number in ("", "123", "0000000000A", "００００００００００１", None):
            serializer = CheckoutSerializer(data={**payload, "personal_number": number})
            self.assertFalse(serializer.is_valid())
            self.assertIn("personal_number", serializer.errors)
        missing = {key: value for key, value in payload.items() if key != "personal_number"}
        serializer = CheckoutSerializer(data=missing)
        self.assertFalse(serializer.is_valid())
        self.assertIn("personal_number", serializer.errors)
        valid = CheckoutSerializer(data=payload)
        self.assertTrue(valid.is_valid(), valid.errors)
        self.assertEqual(valid.validated_data["personal_number"], "00000000001")
        data = valid.validated_data
        first = build_checkout_request_fingerprint(source="cart", validated_data=data)
        self.assertNotEqual(first, build_checkout_request_fingerprint(
            source="cart", validated_data={**data, "personal_number": "00000000002"}))
        old = {key: value for key, value in data.items() if key != "personal_number"}
        self.assertEqual(build_checkout_request_fingerprint(source="cart", validated_data=old),
                         build_checkout_request_fingerprint(source="cart", validated_data={**old, "personal_number": ""}))
        legal = CheckoutSerializer(data={**payload, "buyer_type": "legal_entity", "company_name": "Test LLC",
            "company_identification_code": "123456789", "company_is_vat_registered": False})
        self.assertTrue(legal.is_valid(), legal.errors)
        self.assertEqual(legal.validated_data["personal_number"], "")

    def _assert_personal_number_payment(self, source, *, legacy=False):
        _, response, payment = (self._start_cart_payment() if source == "cart" else self._start_buy_now_payment())
        self.assertEqual(response.status_code, 201, response.data)
        number = "00000000001"
        self.assertEqual(payment.checkout_snapshot["buyer"]["personal_number"], number)
        self.assertNotIn(number, str(self.provider_client.create_order.call_args))
        self.assertNotIn(number, str(response.data))
        if legacy:
            snapshot = payment.checkout_snapshot
            snapshot["buyer"].pop("personal_number")
            snapshot.pop("integrity_hash")
            snapshot["integrity_hash"] = _snapshot_hash(snapshot)
            PaymentTransaction.objects.filter(pk=payment.pk).update(checkout_snapshot=snapshot)
        completed = self._signed_callback_request(self._callback_payload(payment))
        self.assertEqual(completed.status_code, 200, completed.data)
        order = Order.objects.get()
        self.assertEqual(order.personal_number, "" if legacy else number)
        from .serializers import OrderSummarySerializer, PublicOrderSummarySerializer, OrderLookupSummarySerializer
        from .receipts import build_receipt_snapshot, get_receipt_eligibility
        for serializer in (OrderSummarySerializer, PublicOrderSummarySerializer, OrderLookupSummarySerializer):
            self.assertNotIn("personal_number", serializer(order).data)
        self.assertNotIn(number, str(completed.data))
        # A normal receipt is not a transport waybill; keep its existing data contract.
        self.assertNotIn("personal_number", str(build_receipt_snapshot(order, get_receipt_eligibility(order))))

    def test_personal_number_survives_cart_bank_confirmation_privately(self):
        self._assert_personal_number_payment("cart")

    def test_personal_number_survives_buy_now_bank_confirmation_privately(self):
        self._assert_personal_number_payment("buy_now")

    def test_legacy_in_flight_bank_snapshot_without_personal_number_still_completes(self):
        self._assert_personal_number_payment("cart", legacy=True)

    def _assert_guest_personal_number_checkout(self, source):
        from .services import CART_TOKEN_COOKIE_NAME, BUY_NOW_TOKEN_COOKIE_NAME
        token = uuid.uuid4()
        self.client.force_authenticate(user=None)
        if source == "cart":
            cart = Cart.objects.create(guest_token=token)
            CartItem.objects.create(cart=cart, product=self.product, quantity=1, unit_price_snapshot=self.product.price)
            items = cart.items.select_related("product").all()
            self.client.cookies[CART_TOKEN_COOKIE_NAME] = str(token)
            endpoint = "commerce-order-checkout"
        else:
            session = BuyNowSession.objects.create(guest_token=token, product=self.product, quantity=1,
                                                   unit_price_snapshot=self.product.price)
            items = [session]
            self.client.cookies[BUY_NOW_TOKEN_COOKIE_NAME] = str(token)
            endpoint = "commerce-buy-now-checkout"
        payload = {**self._checkout_payload(source=source, items=items), "payment_method": "cash_on_delivery"}
        response = self.client.post(reverse(endpoint), payload, format="json", HTTP_IDEMPOTENCY_KEY=str(uuid.uuid4()))
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(Order.objects.get().personal_number, "00000000001")
        self.assertNotIn("personal_number", response.data)

    def test_guest_cart_checkout_saves_personal_number_privately(self):
        self._assert_guest_personal_number_checkout("cart")

    def test_guest_buy_now_checkout_saves_personal_number_privately(self):
        self._assert_guest_personal_number_checkout("buy_now")

    def _assert_guest_company_vat_checkout(self, source, answer):
        from .services import CART_TOKEN_COOKIE_NAME, BUY_NOW_TOKEN_COOKIE_NAME
        token = uuid.uuid4()
        self.client.force_authenticate(user=None)
        if source == "cart":
            cart = Cart.objects.create(guest_token=token)
            CartItem.objects.create(cart=cart, product=self.product, quantity=1, unit_price_snapshot=self.product.price)
            items = cart.items.select_related("product").all()
            self.client.cookies[CART_TOKEN_COOKIE_NAME] = str(token)
            endpoint = "commerce-order-checkout"
        else:
            session = BuyNowSession.objects.create(guest_token=token, product=self.product, quantity=1, unit_price_snapshot=self.product.price)
            items = [session]
            self.client.cookies[BUY_NOW_TOKEN_COOKIE_NAME] = str(token)
            endpoint = "commerce-buy-now-checkout"
        payload = {
            **self._checkout_payload(source=source, items=items),
            "payment_method": "cash_on_delivery", "buyer_type": "legal_entity",
            "company_name": "Guest LLC", "company_identification_code": "123456789",
            "company_is_vat_registered": answer,
        }
        response = self.client.post(reverse(endpoint), payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        order = Order.objects.get()
        self.assertIsNone(order.user_id)
        self.assertIs(order.company_is_vat_registered, answer)
        self.assertIs(response.data["company_is_vat_registered"], answer)

    def test_guest_cart_company_vat_yes(self):
        self._assert_guest_company_vat_checkout("cart", True)

    def test_guest_buy_now_company_vat_no(self):
        self._assert_guest_company_vat_checkout("buy_now", False)

    def _assert_company_vat_payment(self, value):
        original_payload = self._checkout_payload
        def legal_payload(*args, **kwargs):
            return {
                **original_payload(*args, **kwargs),
                "buyer_type": "legal_entity", "company_name": "VAT Test LLC",
                "company_identification_code": "123456789",
                "company_is_vat_registered": value,
            }
        with patch.object(self, "_checkout_payload", side_effect=legal_payload):
            _, start_response, payment = self._start_cart_payment()
        self.assertEqual(start_response.status_code, status.HTTP_201_CREATED)
        self.assertIs(payment.checkout_snapshot["buyer"]["company_is_vat_registered"], value)
        response = self._signed_callback_request(self._callback_payload(payment))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIs(Order.objects.get().company_is_vat_registered, value)

    def test_company_vat_yes_survives_payment_callback(self):
        self._assert_company_vat_payment(True)

    def test_company_vat_no_survives_payment_callback(self):
        self._assert_company_vat_payment(False)

    def _assert_regional_destination_survives_payment(self, source):
        from .delivery_quotes import resolve_delivery_location
        from .models import WingoLocality
        mapping = WingoLocality.objects.get(external_id="TPJtXj8vtQefzbiRytWY")
        self.delivery_region = self.delivery_city = resolve_delivery_location(mapping.region_id, mapping.pk)
        self.actual_destination = "ბათუმი"
        start = self._start_cart_payment if source == "cart" else self._start_buy_now_payment
        _, response, payment = start()
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(payment.checkout_snapshot["buyer"]["city"], "ბათუმი")
        self.assertEqual(self._signed_callback_request(self._callback_payload(payment)).status_code, 200)
        order = Order.objects.get()
        self.assertEqual((order.city, order.delivery_city_name), ("ბათუმი", "ბათუმი"))
        self.assertEqual((order.delivery_provider, order.delivery_service_slug), ("wingo", "standard"))

    def test_cart_regional_destination_survives_bank_snapshot(self):
        self._assert_regional_destination_survives_payment("cart")

    def test_buy_now_regional_destination_survives_bank_snapshot(self):
        self._assert_regional_destination_survives_payment("buy_now")

    def test_valid_completed_callback_creates_paid_order_once(self):
        self.product.internal_sku = "FD-03-0001"
        self.product.save(update_fields=["internal_sku"])
        cart, start_response, payment = self._start_cart_payment(quantity=2)
        self.product.internal_sku = "FD-03-9999"
        self.product.save(update_fields=["internal_sku"])

        response = self._signed_callback_request(
            self._callback_payload(payment)
        )

        payment.refresh_from_db()
        reservation = payment.reservation
        reservation.refresh_from_db()
        self.product.refresh_from_db()
        order = Order.objects.get()
        self.assertEqual(start_response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["result"], "completed")
        self.assertEqual(payment.status, PaymentTransactionStatus.PAID)
        self.assertEqual(payment.order, order)
        self.assertEqual(order.payment_status, OrderPaymentStatus.PAID)
        self.assertEqual(order.payment_method, OrderPaymentMethod.CARD)
        self.assertEqual(order.total, Decimal("190.00"))
        self.assertEqual(order.delivery_price, Decimal("10.00"))
        self.assertEqual(payment.amount, Decimal("190.00"))
        self.assertEqual(
            self.provider_client.create_order.call_args.kwargs["delivery_amount"],
            "10.00",
        )
        self.assertEqual(order.items.get().quantity, 2)
        self.assertEqual(order.items.get().internal_sku, "FD-03-0001")
        self.assertEqual(order.items.get().sku, self.product.sku)
        self.assertEqual(self.product.stock_qty, 1)
        self.assertEqual(reservation.status, StockReservationStatus.COMPLETED)
        self.assertEqual(reservation.completed_order, order)
        self.assertEqual(cart.items.count(), 0)
        self.assertEqual(
            CheckoutAttempt.objects.get(key=payment.idempotency_key).order,
            order,
        )
        self.assertEqual(
            payment.provider_reference["details"]["buyer"],
            "[REDACTED]",
        )
        self.assertNotIn(
            "548888xxxxxx9893",
            str(payment.provider_reference),
        )

    def test_weight_based_delivery_survives_payment_snapshot_and_tariff_change(self):
        self.product.shipping_weight_kg = Decimal("11.000")
        self.product.save(update_fields=["shipping_weight_kg"])
        _, start_response, payment = self._start_buy_now_payment()
        self.assertEqual(start_response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(payment.amount, Decimal("106.00"))
        self.assertEqual(payment.checkout_snapshot["totals"]["delivery"], "16.00")
        self.assertEqual(self.provider_client.create_order.call_args.kwargs["delivery_amount"], "16.00")
        self.product.shipping_weight_kg = Decimal("1.000")
        self.product.save(update_fields=["shipping_weight_kg"])
        from .test_wingo import reference_client
        from .wingo_references import refresh_wingo_references
        self.courier_data["tariffs"][2]["standardTbilisi"] = 18
        refresh_wingo_references(client=reference_client(self.courier_data))
        response = self._signed_callback_request(self._callback_payload(payment))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        payment.refresh_from_db()
        self.assertEqual(payment.order.delivery_provider, "wingo")
        self.assertEqual(payment.order.delivery_price, Decimal("16.00"))
        self.assertEqual(payment.order.shipping_weight_kg, Decimal("11.00"))
        self.assertEqual(payment.order.delivery_service_slug, "standard")
        self.assertEqual(payment.order.total, Decimal("106.00"))

    def _seed_owned_unit(self):
        from .models import OrderItem, ReturnDisposition
        from .returns import prepare_order_return
        self.user.is_staff = True
        self.user.save(update_fields=["is_staff"])
        source = Order.objects.create(
            order_number="OWNED-ORIGIN", payment_status="paid",
            subtotal=Decimal("90"), total=Decimal("90"),
        )
        OrderItem.objects.create(
            order=source, product=self.product, product_name=self.product.name,
            sku=self.product.sku, quantity=1, unit_price=Decimal("90"), line_total=Decimal("90"),
            purchase_unit_gross=Decimal("30"), purchase_cost_source="catalog_supplier_price",
            purchase_cost_recorded_at=timezone.now(),
        )
        prepare_order_return(order=source, disposition=ReturnDisposition.ON_HAND, actor=self.user)
        self.product.stock_qty = 0
        self.product.save(update_fields=["stock_qty"])
        self.product.refresh_from_db()
        return source

    def test_owned_cart_payment_reserves_and_consumes_one_unit_once(self):
        from .models import OwnedStockAllocation
        self._seed_owned_unit()
        _, start, payment = self._start_cart_payment(quantity=1)
        self.assertEqual(start.status_code, 201, start.data)
        self.product.refresh_from_db()
        self.assertEqual(self.product.owned_stock_qty, 1)
        from .services import get_available_stock_quantity
        self.assertEqual(get_available_stock_quantity(product=self.product), 0)
        payload = self._callback_payload(payment)
        for _ in range(2):
            response = self._signed_callback_request(payload)
            self.assertEqual(response.status_code, 200, response.data)
        payment.refresh_from_db()
        self.assertEqual(payment.order.items.get().inventory.purchase_total_gross, Decimal("30"))
        self.product.refresh_from_db()
        self.assertEqual((self.product.owned_stock_qty, self.product.stock_qty), (0, 0))
        self.assertEqual(OwnedStockAllocation.objects.count(), 1)

    def test_owned_buy_now_payment_uses_same_allocation(self):
        self._seed_owned_unit()
        _, start, payment = self._start_buy_now_payment(quantity=1)
        self.assertEqual(start.status_code, 201, start.data)
        response = self._signed_callback_request(self._callback_payload(payment))
        self.assertEqual(response.status_code, 200, response.data)
        payment.refresh_from_db()
        self.assertEqual(payment.order.items.get().inventory.external_quantity, 0)
        self.product.refresh_from_db()
        self.assertEqual(self.product.owned_stock_qty, 0)

    def test_owned_inventory_mismatch_records_paid_incident_without_partial_order(self):
        source = self._seed_owned_unit()
        Product.objects.filter(pk=self.product.pk).update(owned_stock_qty=2)
        _, start, payment = self._start_cart_payment(quantity=2)
        self.assertEqual(start.status_code, 201, start.data)
        response = self._signed_callback_request(self._callback_payload(payment))
        self.assertEqual(response.status_code, 200, response.data)
        self.assertEqual(response.data["result"], "paid_fulfillment_blocked")
        payment.refresh_from_db()
        self.assertEqual(payment.status, PaymentTransactionStatus.PAID)
        self.assertEqual(payment.error_code, "paid_inventory_allocation_failed")
        self.assertFalse(Order.objects.exclude(pk=source.pk).exists())

    def test_owned_direct_cart_checkout_uses_own_inventory(self):
        source = self._seed_owned_unit()
        cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=cart, product=self.product, quantity=1, unit_price_snapshot=self.product.price)
        payload = self._checkout_payload()
        payload["payment_method"] = OrderPaymentMethod.CASH_ON_DELIVERY
        response = self.client.post(reverse("commerce-order-checkout"), payload, format="json")
        self.assertEqual(response.status_code, 201, response.data)
        order = Order.objects.exclude(pk=source.pk).get()
        self.assertEqual(order.items.get().inventory.external_quantity, 0)
        self.product.refresh_from_db()
        self.assertEqual(self.product.owned_stock_qty, 0)

    def test_owned_direct_buy_now_checkout_uses_own_inventory(self):
        source = self._seed_owned_unit()
        session = BuyNowSession.objects.create(user=self.user, product=self.product, quantity=1, unit_price_snapshot=self.product.price)
        payload = self._checkout_payload(source=OrderCheckoutSource.BUY_NOW, items=[session])
        payload["payment_method"] = OrderPaymentMethod.CASH_ON_DELIVERY
        response = self.client.post(reverse("commerce-buy-now-checkout"), payload, format="json")
        self.assertEqual(response.status_code, 201, response.data)
        order = Order.objects.exclude(pk=source.pk).get()
        self.assertEqual(order.items.get().inventory.purchase_total_gross, Decimal("30"))
        self.product.refresh_from_db()
        self.assertEqual(self.product.owned_stock_qty, 0)

    @override_settings(ORDER_NOTIFICATION_EMAIL="owner@example.test")
    @patch("commerce.order_notifications._start_delivery")
    def test_duplicate_completed_callback_does_not_duplicate_order_or_stock(self, notify):
        _, _, payment = self._start_cart_payment(quantity=1)
        notify.assert_not_called()
        payload = self._callback_payload(payment)

        first = self._signed_callback_request(payload)
        second = self._signed_callback_request(payload)

        self.product.refresh_from_db()
        self.assertEqual(first.status_code, status.HTTP_200_OK)
        self.assertEqual(second.status_code, status.HTTP_200_OK)
        self.assertEqual(second.data["result"], "already_completed")
        notify.assert_called_once()
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(Order.objects.get().items.count(), 1)
        self.assertEqual(self.product.stock_qty, 2)

    def test_completed_callback_creates_one_supplier_hold_for_cross_motors_item(self):
        self.product.stock_qty = 10
        self.product.supplier_source = ProductSupplierSource.CROSS_MOTORS
        self.product.supplier_stock_qty = 10
        self.product.supplier_stock_synced_at = timezone.now()
        self.product.save(
            update_fields=[
                "stock_qty",
                "supplier_source",
                "supplier_stock_qty",
                "supplier_stock_synced_at",
                "updated_at",
            ]
        )
        _, _, payment = self._start_cart_payment(quantity=2)
        payload = self._callback_payload(payment)

        first = self._signed_callback_request(payload)
        second = self._signed_callback_request(payload)

        self.product.refresh_from_db()
        payment.refresh_from_db()
        hold = SupplierStockHold.objects.get()
        self.assertEqual(first.status_code, status.HTTP_200_OK)
        self.assertEqual(second.data["result"], "already_completed")
        self.assertEqual(self.product.stock_qty, 8)
        self.assertEqual(hold.quantity, 2)
        self.assertEqual(hold.order_item.order, payment.order)
        self.assertEqual(SupplierStockHold.objects.count(), 1)

    def test_callback_without_signature_changes_nothing(self):
        _, _, payment = self._start_cart_payment()
        raw_body = json.dumps(self._callback_payload(payment)).encode("utf-8")

        response = self._signed_callback_request(
            self._callback_payload(payment),
            raw_body=raw_body,
            signature="",
        )

        payment.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(
            response.data["code"],
            "bog_callback_signature_missing",
        )
        self.assertEqual(payment.status, PaymentTransactionStatus.PENDING)
        self.assertEqual(Order.objects.count(), 0)

    def test_signature_is_verified_against_exact_raw_body(self):
        _, _, payment = self._start_cart_payment()
        payload = self._callback_payload(payment)
        signed_body = json.dumps(payload, separators=(",", ":")).encode()
        signature = base64.b64encode(
            self.private_key.sign(
                signed_body,
                padding.PKCS1v15(),
                hashes.SHA256(),
            )
        ).decode()
        changed_body = signed_body.replace(
            b'"request_amount":"100.00"',
            b'"request_amount":"101.00"',
        )

        response = self._signed_callback_request(
            payload,
            raw_body=changed_body,
            signature=signature,
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(
            response.data["code"],
            "bog_callback_signature_invalid",
        )
        self.assertEqual(Order.objects.count(), 0)

    def test_signed_amount_mismatch_is_rejected_without_state_change(self):
        _, _, payment = self._start_cart_payment()

        response = self._signed_callback_request(
            self._callback_payload(payment, amount="91.00")
        )

        payment.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(
            response.data["code"],
            "bog_callback_amount_mismatch",
        )
        self.assertEqual(payment.status, PaymentTransactionStatus.PENDING)
        self.assertEqual(Order.objects.count(), 0)

    def test_signed_non_card_method_is_rejected(self):
        _, _, payment = self._start_cart_payment()

        response = self._signed_callback_request(
            self._callback_payload(payment, payment_method="google_pay")
        )

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(
            response.data["code"],
            "bog_callback_payment_method_mismatch",
        )
        self.assertEqual(Order.objects.count(), 0)

    def test_signed_capture_mode_mismatch_is_rejected(self):
        _, _, payment = self._start_cart_payment()

        response = self._signed_callback_request(
            self._callback_payload(payment, capture="manual")
        )

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(
            response.data["code"],
            "bog_callback_capture_mismatch",
        )
        self.assertEqual(Order.objects.count(), 0)

    def test_signed_recurrent_payment_option_is_rejected(self):
        _, _, payment = self._start_cart_payment()

        response = self._signed_callback_request(
            self._callback_payload(payment, payment_option="recurrent")
        )

        self.assertEqual(response.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(
            response.data["code"],
            "bog_callback_payment_option_mismatch",
        )
        self.assertEqual(Order.objects.count(), 0)

    def test_rejected_callback_releases_reservation_without_order(self):
        cart, _, payment = self._start_cart_payment(quantity=2)

        response = self._signed_callback_request(
            self._callback_payload(payment, callback_status="rejected")
        )

        payment.refresh_from_db()
        reservation = payment.reservation
        reservation.refresh_from_db()
        self.product.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["result"], "rejected")
        self.assertEqual(payment.status, PaymentTransactionStatus.FAILED)
        self.assertEqual(reservation.status, StockReservationStatus.RELEASED)
        self.assertEqual(self.product.stock_qty, 3)
        self.assertEqual(cart.items.count(), 1)
        self.assertEqual(Order.objects.count(), 0)

    def test_late_rejected_callback_cannot_regress_paid_order(self):
        _, _, payment = self._start_cart_payment()
        completed = self._signed_callback_request(
            self._callback_payload(payment)
        )

        rejected = self._signed_callback_request(
            self._callback_payload(payment, callback_status="rejected")
        )

        payment.refresh_from_db()
        order = Order.objects.get()
        self.assertEqual(completed.status_code, status.HTTP_200_OK)
        self.assertEqual(rejected.status_code, status.HTTP_200_OK)
        self.assertEqual(rejected.data["result"], "late_rejection_ignored")
        self.assertEqual(payment.status, PaymentTransactionStatus.PAID)
        self.assertEqual(order.payment_status, OrderPaymentStatus.PAID)

    def test_processing_callback_keeps_attempt_pending(self):
        _, _, payment = self._start_cart_payment()

        response = self._signed_callback_request(
            self._callback_payload(payment, callback_status="processing")
        )

        payment.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["result"], "pending")
        self.assertEqual(payment.status, PaymentTransactionStatus.PENDING)
        self.assertEqual(payment.error_code, "")
        self.assertEqual(Order.objects.count(), 0)

    def test_unknown_status_stays_pending_for_reconciliation(self):
        _, _, payment = self._start_cart_payment()

        response = self._signed_callback_request(
            self._callback_payload(payment, callback_status="new_future_status")
        )

        payment.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["result"], "reconciliation_required")
        self.assertEqual(payment.status, PaymentTransactionStatus.PENDING)
        self.assertEqual(
            payment.error_code,
            "bog_unknown_status_requires_reconciliation",
        )
        self.assertEqual(Order.objects.count(), 0)

    def test_incomplete_refund_status_requires_reconciliation(self):
        _, _, payment = self._start_cart_payment()
        self._signed_callback_request(self._callback_payload(payment))
        payment.refresh_from_db()

        response = self._signed_callback_request(
            self._callback_payload(payment, callback_status="refunded")
        )

        payment.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data["result"],
            "refund_reconciliation_required",
        )
        self.assertEqual(payment.status, PaymentTransactionStatus.PAID)
        refund = PaymentTransaction.objects.get(
            action="refund",
        )
        self.assertEqual(refund.status, PaymentTransactionStatus.REFUND_PENDING)
        self.assertEqual(refund.error_code, "bog_refund_amount_mismatch")
        self.assertEqual(Order.objects.count(), 1)

    def test_refund_callback_before_local_paid_state_is_flagged_not_crashed(self):
        _, _, payment = self._start_cart_payment(quantity=1)
        payload = self._callback_payload(
            payment,
            callback_status="refunded",
        )
        payload["body"]["purchase_units"]["refund_amount"] = (
            f"{payment.amount:.2f}"
        )
        payload["body"]["actions"] = [
            {
                "action_id": "out-of-order-refund-action",
                "action": "refund",
                "status": "completed",
                "code": "100",
                "amount": f"{payment.amount:.2f}",
            }
        ]

        response = self._signed_callback_request(payload)

        payment.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data["result"],
            "refund_reconciliation_required",
        )
        self.assertEqual(payment.status, PaymentTransactionStatus.PENDING)
        self.assertEqual(
            payment.error_code,
            "bog_refund_requires_manual_reconciliation",
        )
        self.assertEqual(Order.objects.count(), 0)

    def test_signed_full_refund_callback_finalizes_refund_and_stock_once(self):
        _, _, payment = self._start_cart_payment(quantity=1)
        self._signed_callback_request(self._callback_payload(payment))
        payment.refresh_from_db()
        order = payment.order
        refund_client = Mock()
        refund_client.refund_full.return_value = BogRefundResult(
            key="request_received",
            message="received",
            action_id="bog-refund-callback-action-1",
            provider_reference={
                "key": "request_received",
                "action_id": "bog-refund-callback-action-1",
            },
        )
        request_bog_full_refund(order=order, client=refund_client)

        payload = self._callback_payload(
            payment,
            callback_status="refunded",
        )
        payload["body"]["purchase_units"]["refund_amount"] = (
            f"{payment.amount:.2f}"
        )
        payload["body"]["actions"] = [
            {
                "action_id": "bog-refund-callback-action-1",
                "action": "refund",
                "status": "completed",
                "code": "100",
                "amount": f"{payment.amount:.2f}",
            }
        ]
        first = self._signed_callback_request(payload)
        second = self._signed_callback_request(payload)

        refund = PaymentTransaction.objects.get(action="refund")
        order.refresh_from_db()
        self.product.refresh_from_db()
        self.assertEqual(first.data["result"], "refunded_and_cancelled")
        self.assertEqual(second.data["result"], "already_refunded")
        self.assertEqual(refund.status, PaymentTransactionStatus.REFUNDED)
        self.assertEqual(order.payment_status, OrderPaymentStatus.REFUNDED)
        self.assertEqual(order.status, "cancelled")
        self.assertEqual(self.product.stock_qty, 3)

    def test_signed_partial_refund_callback_completes_whole_return_without_double_receipt(self):
        from .models import OwnedStockLot
        from .returns import prepare_order_return, receive_order_return
        from .refund_terms import build_settlement
        _, _, payment = self._start_cart_payment(quantity=1)
        self._signed_callback_request(self._callback_payload(payment))
        payment.refresh_from_db()
        order = payment.order
        order.status = "delivered"
        order.save(update_fields=["status"])
        actor = get_user_model().objects.create_user(username="partial-return-staff", is_staff=True, is_active=True)
        case = prepare_order_return(order=order, disposition="from_customer", actor=actor,
            wingo_return_tracking_number="999-2000001")
        receive_order_return(return_case=case, actor=actor,
            inspection={line.pk: {"saleable": 1, "unsaleable": 0} for line in case.lines.all()})
        bank = Mock()
        bank.refund_partial.return_value = BogRefundResult(key="request_received", message="received",
            action_id="partial-callback-1", provider_reference={})
        terms = build_settlement(total=order.total, cost=Decimal(10), payer="customer", agreed=True, reason="შეთანხმებულია")
        refund = request_bog_full_refund(order=order, client=bank, requested_by=actor,
            disposition="from_customer", settlement=terms)
        payload = self._callback_payload(payment, callback_status="refunded_partially")
        payload["body"]["purchase_units"]["refund_amount"] = f"{refund.amount:.2f}"
        payload["body"]["actions"] = [{"action_id": "partial-callback-1", "action": "partial_refund",
            "status": "completed", "code": "100", "amount": f"{refund.amount:.2f}"}]
        first = self._signed_callback_request(payload)
        second = self._signed_callback_request(payload)
        self.assertEqual(first.data["result"], "refunded_and_cancelled")
        self.assertEqual(second.data["result"], "already_refunded")
        order.refresh_from_db()
        self.assertEqual((order.status, order.payment_status, order.total), ("cancelled", "partially_refunded", payment.amount))
        self.assertEqual(OwnedStockLot.objects.filter(return_line__return_case=case).get().quantity, 1)

    def test_callback_can_recover_provider_order_after_start_timeout(self):
        _, start_response, payment = self._start_cart_payment(
            provider_error=BogTransportError(
                code="bog_create_order_transport_error",
                retryable=True,
                outcome_unknown=True,
            )
        )
        self.assertEqual(
            start_response.status_code,
            status.HTTP_503_SERVICE_UNAVAILABLE,
        )
        self.assertEqual(payment.provider_order_id, "")
        recovered_order_id = "bog-recovered-order"

        response = self._signed_callback_request(
            self._callback_payload(
                payment,
                order_id=recovered_order_id,
            )
        )

        payment.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(payment.provider_order_id, recovered_order_id)
        self.assertEqual(payment.status, PaymentTransactionStatus.PAID)
        self.assertEqual(Order.objects.count(), 1)

    def test_authenticated_payment_details_reconciliation_uses_same_finalizer(self):
        _, _, payment = self._start_cart_payment()
        details_client = Mock()
        details_client.get_payment_details.return_value = BogPaymentDetails(
            order_id=payment.provider_order_id,
            industry="ecommerce",
            status="completed",
            external_order_id=f"FD-{payment.public_token}",
            capture="automatic",
            request_amount=payment.amount,
            transfer_amount=payment.amount,
            refund_amount=Decimal("0.00"),
            currency="GEL",
            payment_method="card",
            payment_option="direct_debit",
            transaction_id="details-transaction-1",
            response_code="100",
            reject_reason="",
            provider_reference={
                "order_id": payment.provider_order_id,
            },
        )

        result = reconcile_bog_payment(payment, client=details_client)

        payment.refresh_from_db()
        self.assertEqual(result.result, "completed")
        self.assertEqual(payment.status, PaymentTransactionStatus.PAID)
        self.assertEqual(
            payment.provider_reference["source"],
            "payment_details",
        )
        self.assertEqual(Order.objects.count(), 1)

    def test_scheduled_reconciliation_and_late_callback_finalize_only_once(self):
        from .payment_reconciliation import reconcile_scheduled_payment

        _, _, payment = self._start_cart_payment()
        now = timezone.now()
        PaymentTransaction.objects.filter(pk=payment.pk).update(
            created_at=now - timedelta(minutes=20),
        )
        details_client = Mock()
        details_client.get_payment_details.return_value = parse_bog_payment_details(
            self._callback_payload(payment)["body"],
        )
        options = dict(
            created_before=now - timedelta(minutes=10),
            attempted_before=now - timedelta(minutes=15), client=details_client,
        )
        self.assertEqual(reconcile_scheduled_payment(payment.pk, **options), "resolved")
        self.assertEqual(reconcile_scheduled_payment(payment.pk, **options), "skipped")
        response = self._signed_callback_request(self._callback_payload(payment))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        payment.refresh_from_db()
        self.product.refresh_from_db()
        self.assertEqual(payment.status, PaymentTransactionStatus.PAID)
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(self.product.stock_qty, 2)

        details_client.get_payment_details.assert_called_once_with(payment.provider_order_id)

    def test_pre_sku_migration_payment_snapshot_can_still_finalize(self):
        # Old in-flight payments have no FlexDrive code in their signed snapshot.
        _, _, payment = self._start_cart_payment(quantity=1)
        snapshot = payment.checkout_snapshot
        snapshot.pop("integrity_hash")
        for item in snapshot["items"]:
            item.pop("internal_sku")
        snapshot["integrity_hash"] = _snapshot_hash(snapshot)
        PaymentTransaction.objects.filter(pk=payment.pk).update(checkout_snapshot=snapshot)
        self.product.internal_sku = "FD-03-0001"
        self.product.save(update_fields=["internal_sku"])
        response = self._signed_callback_request(self._callback_payload(payment))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["result"], "completed")
        item = Order.objects.get().items.get()
        self.assertEqual(item.internal_sku, "")
        self.assertEqual(item.display_sku, self.product.sku)

    def test_cod_cart_snapshots_flexdrive_code(self):
        self.product.internal_sku = "FD-03-0001"
        self.product.save(update_fields=["internal_sku"])
        cart = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=cart, product=self.product, quantity=1, unit_price_snapshot=self.product.price)
        payload = self._checkout_payload()
        payload["payment_method"] = OrderPaymentMethod.CASH_ON_DELIVERY
        response = self.client.post(reverse("commerce-order-checkout"), payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        item = Order.objects.get().items.get()
        self.assertEqual(item.sku, self.product.sku)
        self.assertEqual(item.internal_sku, "FD-03-0001")
        self.assertEqual(response.data["items"][0]["display_sku"], "FD-03-0001")
        self.provider_client.create_order.assert_not_called()

    def test_cod_buy_now_snapshots_flexdrive_code(self):
        self.product.internal_sku = "FD-03-0001"
        self.product.save(update_fields=["internal_sku"])
        session = BuyNowSession.objects.create(user=self.user, product=self.product, quantity=1, unit_price_snapshot=self.product.price)
        payload = self._checkout_payload(source=OrderCheckoutSource.BUY_NOW, items=[session])
        payload["payment_method"] = OrderPaymentMethod.CASH_ON_DELIVERY
        response = self.client.post(reverse("commerce-buy-now-checkout"), payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED, response.data)
        item = Order.objects.get().items.get()
        self.assertEqual(item.sku, self.product.sku)
        self.assertEqual(item.internal_sku, "FD-03-0001")
        self.assertEqual(response.data["items"][0]["display_sku"], "FD-03-0001")
        self.provider_client.create_order.assert_not_called()

    def test_scheduled_paid_payment_with_unavailable_stock_requires_review(self):
        from .payment_reconciliation import reconcile_scheduled_payment

        _, _, payment = self._start_cart_payment(quantity=2)
        now = timezone.now()
        PaymentTransaction.objects.filter(pk=payment.pk).update(
            created_at=now - timedelta(minutes=20),
        )
        StockReservation.objects.filter(pk=payment.reservation_id).update(
            status=StockReservationStatus.EXPIRED,
            expires_at=now - timedelta(seconds=1),
        )
        Product.objects.filter(pk=self.product.pk).update(stock_qty=0)
        details_client = Mock()
        details_client.get_payment_details.return_value = parse_bog_payment_details(
            self._callback_payload(payment)["body"],
        )
        result = reconcile_scheduled_payment(
            payment.pk, created_before=now - timedelta(minutes=10),
            attempted_before=now - timedelta(minutes=15), client=details_client,
        )
        payment.refresh_from_db()
        self.product.refresh_from_db()
        self.assertEqual(result, "review")
        self.assertEqual(payment.status, PaymentTransactionStatus.PAID)
        self.assertEqual(payment.reconciliation_issue, "paid_without_order")
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(self.product.stock_qty, 0)
        details_client.refund.assert_not_called()

    def test_expired_reservation_can_finalize_after_fresh_stock_check(self):
        _, _, payment = self._start_cart_payment(quantity=2)
        StockReservation.objects.filter(pk=payment.reservation_id).update(
            status=StockReservationStatus.EXPIRED,
            expires_at=timezone.now() - timedelta(seconds=1),
        )

        response = self._signed_callback_request(
            self._callback_payload(payment)
        )

        payment.refresh_from_db()
        self.product.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(payment.status, PaymentTransactionStatus.PAID)
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(self.product.stock_qty, 1)

    def test_paid_callback_never_drives_stock_negative(self):
        _, _, payment = self._start_cart_payment(quantity=2)
        Product.objects.filter(pk=self.product.pk).update(stock_qty=1)

        response = self._signed_callback_request(
            self._callback_payload(payment)
        )

        payment.refresh_from_db()
        reservation = payment.reservation
        reservation.refresh_from_db()
        self.product.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["result"], "paid_fulfillment_blocked")
        self.assertEqual(payment.status, PaymentTransactionStatus.PAID)
        self.assertEqual(payment.error_code, "paid_stock_unavailable")
        self.assertEqual(reservation.status, StockReservationStatus.RELEASED)
        self.assertEqual(self.product.stock_qty, 1)
        self.assertEqual(Order.objects.count(), 0)

    def test_late_success_for_older_attempt_does_not_override_newer_attempt(self):
        _, _, first_payment = self._start_cart_payment(
            order_id="bog-old-order"
        )
        rejected = self._signed_callback_request(
            self._callback_payload(
                first_payment,
                callback_status="rejected",
            )
        )
        self.assertEqual(rejected.status_code, status.HTTP_200_OK)

        CartItem.objects.update_or_create(
            cart=Cart.objects.get(user=self.user),
            product=self.product,
            defaults={
                "quantity": 1,
                "unit_price_snapshot": self.product.price,
            },
        )
        self.provider_client.create_order.side_effect = None
        self.provider_client.create_order.return_value = self._provider_result(
            "bog-new-order"
        )
        new_response = self.client.post(
            reverse("commerce-cart-card-payment-start"),
            self._checkout_payload(),
            format="json",
            HTTP_IDEMPOTENCY_KEY=str(uuid.uuid4()),
        )
        newer_payment = PaymentTransaction.objects.exclude(
            pk=first_payment.pk
        ).get()

        late_success = self._signed_callback_request(
            self._callback_payload(
                first_payment,
                callback_status="completed",
            )
        )

        first_payment.refresh_from_db()
        newer_payment.refresh_from_db()
        self.assertEqual(new_response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(late_success.status_code, status.HTTP_200_OK)
        self.assertEqual(
            late_success.data["result"],
            "paid_fulfillment_blocked",
        )
        self.assertEqual(
            first_payment.error_code,
            "paid_older_attempt_requires_refund",
        )
        self.assertEqual(first_payment.status, PaymentTransactionStatus.PAID)
        self.assertEqual(newer_payment.status, PaymentTransactionStatus.PENDING)
        self.assertEqual(Order.objects.count(), 0)

    def test_duplicate_provider_transaction_id_is_rejected(self):
        _, _, first_payment = self._start_cart_payment(
            order_id="bog-first-order"
        )
        shared_transaction_id = "shared-provider-transaction"
        first_response = self._signed_callback_request(
            self._callback_payload(
                first_payment,
                transaction_id=shared_transaction_id,
            )
        )
        self.assertEqual(first_response.status_code, status.HTTP_200_OK)

        cart = Cart.objects.get(user=self.user)
        CartItem.objects.create(
            cart=cart,
            product=self.product,
            quantity=1,
            unit_price_snapshot=self.product.price,
        )
        self.provider_client.create_order.return_value = self._provider_result(
            "bog-second-order"
        )
        self.client.post(
            reverse("commerce-cart-card-payment-start"),
            self._checkout_payload(),
            format="json",
            HTTP_IDEMPOTENCY_KEY=str(uuid.uuid4()),
        )
        second_payment = PaymentTransaction.objects.exclude(
            pk=first_payment.pk
        ).get()

        second_response = self._signed_callback_request(
            self._callback_payload(
                second_payment,
                transaction_id=shared_transaction_id,
            )
        )

        second_payment.refresh_from_db()
        self.assertEqual(second_response.status_code, status.HTTP_409_CONFLICT)
        self.assertEqual(
            second_response.data["code"],
            "bog_callback_transaction_id_duplicate",
        )
        self.assertEqual(
            second_payment.status,
            PaymentTransactionStatus.PENDING,
        )
        self.assertEqual(Order.objects.count(), 1)

    def test_tampered_snapshot_blocks_order_but_records_paid_payment(self):
        _, _, payment = self._start_cart_payment()
        changed_snapshot = {
            **payment.checkout_snapshot,
            "buyer": {
                **payment.checkout_snapshot["buyer"],
                "city": "Changed city",
            },
        }
        PaymentTransaction.objects.filter(pk=payment.pk).update(
            checkout_snapshot=changed_snapshot
        )

        response = self._signed_callback_request(
            self._callback_payload(payment)
        )

        payment.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["result"], "paid_fulfillment_blocked")
        self.assertEqual(
            payment.error_code,
            "paid_snapshot_integrity_failed",
        )
        self.assertEqual(payment.status, PaymentTransactionStatus.PAID)
        self.assertEqual(Order.objects.count(), 0)

    def test_paid_cart_consumes_only_paid_quantity_from_changed_cart(self):
        cart, _, payment = self._start_cart_payment(quantity=1)
        cart_item = cart.items.get()
        cart_item.quantity = 3
        cart_item.save(update_fields=["quantity", "updated_at"])

        response = self._signed_callback_request(
            self._callback_payload(payment)
        )

        cart_item.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(cart_item.quantity, 2)
        self.assertEqual(Order.objects.get().items.get().quantity, 1)

    def test_completed_buy_now_callback_removes_unchanged_session(self):
        session, _, payment = self._start_buy_now_payment(quantity=1)

        response = self._signed_callback_request(
            self._callback_payload(payment)
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(BuyNowSession.objects.filter(pk=session.pk).exists())
        self.assertEqual(Order.objects.count(), 1)

    def test_public_payment_status_contains_created_order_token(self):
        _, _, payment = self._start_cart_payment()
        self._signed_callback_request(self._callback_payload(payment))
        payment.refresh_from_db()

        response = self.client.get(
            reverse(
                "commerce-card-payment-status",
                kwargs={"public_token": payment.public_token},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            str(response.data["order_public_token"]),
            str(payment.order.public_token),
        )
        self.assertEqual(response.data["order_number"], payment.order.order_number)
        self.assertEqual(response.data["status"], PaymentTransactionStatus.PAID)

    def test_callback_is_the_only_commerce_post_exempt_from_csrf(self):
        _, _, payment = self._start_cart_payment()
        payload = self._callback_payload(payment)
        raw_body = json.dumps(payload, separators=(",", ":")).encode()
        signature = base64.b64encode(
            self.private_key.sign(
                raw_body,
                padding.PKCS1v15(),
                hashes.SHA256(),
            )
        ).decode()
        csrf_client = Client(enforce_csrf_checks=True)

        callback_response = csrf_client.post(
            reverse("commerce-bog-payment-callback"),
            raw_body,
            content_type="application/json",
            HTTP_CALLBACK_SIGNATURE=signature,
        )
        cart_response = csrf_client.post(
            reverse("commerce-cart-item-list"),
            json.dumps({"product_id": self.product.pk, "quantity": 1}),
            content_type="application/json",
        )

        self.assertEqual(callback_response.status_code, status.HTTP_200_OK)
        self.assertEqual(cart_response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(
            cart_response.json()["code"],
            "csrf_failed",
        )

    @override_settings(BOG_CALLBACK_MAX_BODY_BYTES=10)
    def test_oversized_callback_is_rejected_before_signature_processing(self):
        response = self.client.generic(
            "POST",
            reverse("commerce-bog-payment-callback"),
            b'{"more":"than ten bytes"}',
            content_type="application/json",
            HTTP_CALLBACK_SIGNATURE="not-used",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
        )
        self.assertEqual(
            response.data["code"],
            "bog_callback_body_too_large",
        )

    def test_signature_helper_rejects_invalid_base64(self):
        with self.assertRaisesMessage(
            Exception,
            "Callback signature is invalid.",
        ):
            verify_bog_callback_signature(
                b'{"event":"order_payment"}',
                "not valid base64!",
                public_key_pem=self.public_key_pem,
            )

    def test_signed_json_with_duplicate_keys_is_rejected(self):
        _, _, payment = self._start_cart_payment()
        body = self._callback_payload(payment)["body"]
        raw_body = (
            '{"event":"order_payment","event":"order_payment",'
            '"zoned_request_time":"2026-06-23T12:00:00Z",'
            f'"body":{json.dumps(body, separators=(",", ":"))}'
            "}"
        ).encode("utf-8")

        response = self._signed_callback_request(
            {},
            raw_body=raw_body,
        )

        payment.refresh_from_db()
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(
            response.data["code"],
            "bog_callback_invalid_json",
        )
        self.assertEqual(payment.status, PaymentTransactionStatus.PENDING)
        self.assertEqual(Order.objects.count(), 0)

    def _set_accounting_cost(self, amount="15.00"):
        Product.objects.filter(pk=self.product.pk).update(supplier_price=Decimal(amount))
        self.product.refresh_from_db()

    def test_accounting_cart_cost_frozen_before_payment_and_retries(self):
        self._set_accounting_cost()
        _, response, payment = self._start_cart_payment()
        self.assertEqual(response.status_code, 201)
        block = payment.checkout_snapshot["items"][0]["accounting"]
        self.assertEqual(block["purchase_unit_gross"], "15.00")
        self.assertNotIn("accounting", self.provider_client.create_order.call_args.kwargs["basket"][0])
        self.assertNotIn("purchase_unit_gross", str(response.data))
        self._set_accounting_cost("22")
        payload = self._callback_payload(payment)
        self.assertEqual(self._signed_callback_request(payload).status_code, 200)
        self.assertEqual(self._signed_callback_request(payload).status_code, 200)
        item = Order.objects.get().items.get()
        self.assertEqual(item.purchase_unit_gross, Decimal("15"))
        self.assertEqual(item.purchase_cost_recorded_at.isoformat(), block["recorded_at"])
        self.assertEqual(item.purchase_cost_source, "catalog_supplier_price")
        from .serializers import OrderItemSerializer, OrderLookupItemSerializer
        from .receipts import build_receipt_snapshot, ReceiptEligibility
        for serializer in (OrderItemSerializer, OrderLookupItemSerializer):
            self.assertNotIn("purchase_unit_gross", serializer(item).data)
        receipt = build_receipt_snapshot(item.order, ReceiptEligibility(is_preview=True, payment=None))
        self.assertNotIn("purchase_unit_gross", receipt["items"][0])

    def test_accounting_buy_now_cost_frozen_before_payment(self):
        self._set_accounting_cost()
        _, response, payment = self._start_buy_now_payment()
        self.assertEqual(response.status_code, 201)
        self._set_accounting_cost("22")
        self.assertEqual(self._signed_callback_request(self._callback_payload(payment)).status_code, 200)
        self.assertEqual(Order.objects.get().items.get().purchase_unit_gross, Decimal("15"))

    def test_accounting_old_snapshot_finalizes_without_inventing_cost(self):
        self._set_accounting_cost()
        _, _, payment = self._start_cart_payment()
        snapshot = payment.checkout_snapshot
        snapshot["items"][0].pop("accounting")
        snapshot.pop("integrity_hash")
        snapshot["integrity_hash"] = _snapshot_hash(snapshot)
        PaymentTransaction.objects.filter(pk=payment.pk).update(checkout_snapshot=snapshot)
        self.assertEqual(self._signed_callback_request(self._callback_payload(payment)).status_code, 200)
        item = Order.objects.get().items.get()
        self.assertIsNone(item.purchase_unit_gross)
        self.assertEqual(item.purchase_cost_source, "")

    def test_accounting_unknown_cost_does_not_block_payment(self):
        _, _, payment = self._start_cart_payment()
        self.assertEqual(self._signed_callback_request(self._callback_payload(payment)).status_code, 200)
        item = Order.objects.get().items.get()
        self.assertIsNone(item.purchase_unit_gross)
        self.assertEqual(item.purchase_cost_source, "unavailable")

    def test_accounting_malformed_snapshot_requires_review(self):
        self._set_accounting_cost()
        _, _, payment = self._start_cart_payment()
        snapshot = payment.checkout_snapshot
        snapshot["items"][0]["accounting"]["purchase_unit_gross"] = "-15.00"
        snapshot.pop("integrity_hash")
        snapshot["integrity_hash"] = _snapshot_hash(snapshot)
        PaymentTransaction.objects.filter(pk=payment.pk).update(checkout_snapshot=snapshot)
        response = self._signed_callback_request(self._callback_payload(payment))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Order.objects.exists())
        payment.refresh_from_db()
        self.assertEqual(payment.error_code, "paid_snapshot_item_invalid")

    def test_accounting_guest_direct_cart_snapshot(self):
        self._set_accounting_cost()
        self._assert_guest_company_vat_checkout("cart", True)
        self.assertEqual(Order.objects.get().items.get().purchase_unit_gross, Decimal("15"))

    def test_accounting_guest_direct_buy_now_snapshot(self):
        self._set_accounting_cost()
        self._assert_guest_company_vat_checkout("buy_now", False)
        self.assertEqual(Order.objects.get().items.get().purchase_unit_gross, Decimal("15"))

    def test_accounting_snapshot_cannot_be_overwritten_by_stale_save_or_update(self):
        from django.core.exceptions import ValidationError
        self._set_accounting_cost()
        _, _, payment = self._start_cart_payment()
        self._signed_callback_request(self._callback_payload(payment))
        item = Order.objects.get().items.get()
        item.purchase_unit_gross = Decimal("999")
        item.purchase_cost_source = "wrong"
        item.save()
        item.refresh_from_db()
        self.assertEqual(item.purchase_unit_gross, Decimal("15"))
        self.assertEqual(item.purchase_cost_source, "catalog_supplier_price")
        with self.assertRaises(ValidationError):
            type(item).objects.filter(pk=item.pk).update(purchase_unit_gross=999)
