import uuid
from types import SimpleNamespace
from unittest.mock import Mock, patch

from django.urls import reverse
from django.test import override_settings
from rest_framework.exceptions import ValidationError
from rest_framework.test import APIClient

from .models import Cart, CartItem, CredoApplication, Order, PaymentTransaction, StockReservation
from .bog_payments import BogCreateOrderResult
from .credo_payments import CredoCreateOrderResult
from .services import CART_TOKEN_COOKIE_NAME, add_product_to_cart
from .test_credo_checkout import CredoCheckoutFixture


class LazyCartTests(CredoCheckoutFixture):
    def setUp(self):
        super().setUp()
        self.item.delete()
        self.cart.delete()
        self.client = APIClient()
        self.url = reverse("commerce-cart")
        self.add_url = reverse("commerce-cart-item-list")

    def add(self, quantity=1, **overrides):
        return self.client.post(self.add_url, {
            "product_id": self.product.pk, "quantity": quantity, **overrides,
        }, format="json")

    def assert_virtual_empty(self, response):
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, {
            "id": None, "item_count": 0, "subtotal": "0.00", "total": "0.00",
            "has_price_changes": False, "price_change_count": 0,
            "price_change_message": None, "items": [],
        })
        self.assertFalse(Cart.objects.exists())

    def test_repeated_guest_reads_return_zero_without_rows_or_new_cookies(self):
        for _ in range(12):
            response = self.client.get(self.url)
            self.assert_virtual_empty(response)
            self.assertNotIn(CART_TOKEN_COOKIE_NAME, response.cookies)
            self.assertEqual(response["Cache-Control"], "no-store")
        self.assertFalse(CartItem.objects.exists())
        self.assertFalse(Order.objects.exists())
        self.purchase_event.assert_not_called()

    def test_repeated_authenticated_reads_do_not_create_an_empty_account_cart(self):
        self.client.force_authenticate(self.user)
        for _ in range(5):
            self.assert_virtual_empty(self.client.get(self.url))

    def test_cart_buy_now_and_wishlist_expose_only_published_product_copy(self):
        category = self.product.category
        category.catalog_translations = {"en": {"published": True, "name": "Lighting"}}
        category.save(update_fields=["catalog_translations"])
        self.product.catalog_translations = {
            "en": {"published": True, "name": "Reflector", "short_description": "Rear reflector"},
            "ru": {"published": False, "name": "Черновик"},
        }
        self.product.save(update_fields=["catalog_translations"])

        cart = self.add()
        self.assertEqual(cart.status_code, 200)
        buy_now = self.client.post(
            reverse("commerce-buy-now-session"),
            {"product_id": self.product.pk, "quantity": 1},
            format="json",
        )
        self.assertEqual(buy_now.status_code, 200)
        self.client.force_authenticate(self.user)
        wishlist = self.client.post(
            reverse("commerce-wishlist-item-list"), {"product_id": self.product.pk}, format="json",
        )
        self.assertIn(wishlist.status_code, (200, 201))

        expected = {"name": "Reflector", "category": "Lighting", "product_localized": True}
        for item in (cart.data["items"][0], buy_now.data):
            self.assertEqual(item["name"], self.product.name)
            self.assertEqual(item["localized_labels"], {"en": expected})
        saved = wishlist.data["results"][0]
        self.assertEqual(saved["name"], self.product.name)
        self.assertEqual(saved["localized_labels"], {
            "en": {**expected, "short_description": "Rear reflector"},
        })

    def test_stale_invalid_or_inactive_guest_cookie_cannot_create_or_expose_a_cart(self):
        for token in ("invalid", str(uuid.uuid4())):
            self.client.cookies[CART_TOKEN_COOKIE_NAME] = token
            response = self.client.get(self.url)
            self.assert_virtual_empty(response)
            self.assertEqual(response.cookies[CART_TOKEN_COOKIE_NAME].value, "")
        inactive = Cart.objects.create(guest_token=uuid.uuid4(), is_active=False)
        CartItem.objects.create(cart=inactive, product=self.product, quantity=1)
        self.client.cookies[CART_TOKEN_COOKIE_NAME] = str(inactive.guest_token)
        response = self.client.get(self.url)
        self.assertIsNone(response.data["id"])
        self.assertEqual(response.data["items"], [])
        self.assertEqual(Cart.objects.count(), 1)

    def test_first_successful_add_creates_one_cart_and_reuses_it_for_later_mutations(self):
        self.assert_virtual_empty(self.client.get(self.url))
        first = self.add(2)
        self.assertEqual(first.status_code, 200)
        self.assertEqual(Cart.objects.count(), 1)
        self.assertEqual(CartItem.objects.count(), 1)
        self.assertIsInstance(first.data["id"], int)
        token = first.cookies[CART_TOKEN_COOKIE_NAME].value
        self.assertEqual(str(Cart.objects.get().guest_token), token)
        self.client.cookies[CART_TOKEN_COOKIE_NAME] = token
        second = self.add(3)
        self.assertEqual(second.data["id"], first.data["id"])
        self.assertEqual(second.data["item_count"], 5)
        item_id = second.data["items"][0]["id"]
        updated = self.client.patch(reverse("commerce-cart-item-detail", args=[item_id]), {"quantity": 4}, format="json")
        self.assertEqual(updated.data["item_count"], 4)
        removed = self.client.delete(reverse("commerce-cart-item-detail", args=[item_id]))
        self.assertEqual(removed.data["id"], first.data["id"])
        self.assertEqual(removed.data["items"], [])
        self.assertEqual(self.client.get(self.url).data["id"], first.data["id"])
        self.assertEqual(Cart.objects.count(), 1)

    def test_validation_and_stock_failures_never_leave_a_cart_or_cookie(self):
        for values in (
            {}, {"product_id": self.product.pk}, {"product_id": self.product.pk, "quantity": 0},
            {"product_id": self.product.pk, "quantity": -1}, {"product_id": -1, "quantity": 1},
            {"product_id": self.product.pk, "quantity": 1000},
        ):
            response = self.client.post(self.add_url, values, format="json")
            self.assertEqual(response.status_code, 400, response.data)
            self.assertFalse(Cart.objects.exists())
            self.assertFalse(CartItem.objects.exists())
            self.assertNotIn(CART_TOKEN_COOKIE_NAME, response.cookies)

    def test_unavailable_product_does_not_create_account_or_guest_cart(self):
        for owner in (None, self.user):
            self.client.force_authenticate(owner)
            for values in ({"stock_qty": 0}, {"status": "draft"}, {"price": 0}):
                original = {key: getattr(self.product, key) for key in values}
                for key, value in values.items():
                    setattr(self.product, key, value)
                self.product.save(update_fields=list(values))
                response = self.add()
                self.assertEqual(response.status_code, 400, response.data)
                self.assertFalse(Cart.objects.exists())
                for key, value in original.items():
                    setattr(self.product, key, value)
                self.product.save(update_fields=list(original))

    def test_failure_after_item_write_rolls_back_cart_and_item_together(self):
        def fail_after_write(**kwargs):
            add_product_to_cart(**kwargs)
            raise ValidationError({"quantity": "simulated failure after item write"})
        with patch("commerce.views.add_product_to_cart", side_effect=fail_after_write):
            self.assertEqual(self.add().status_code, 400)
        self.assertFalse(Cart.objects.exists())
        self.assertFalse(CartItem.objects.exists())

    def test_first_account_add_creates_and_reuses_only_one_active_cart(self):
        self.client.force_authenticate(self.user)
        first, second = self.add(), self.add()
        self.assertEqual(first.status_code, 200)
        self.assertEqual(second.data["id"], first.data["id"])
        self.assertEqual(Cart.objects.filter(user=self.user, is_active=True).count(), 1)
        self.assertNotIn(CART_TOKEN_COOKIE_NAME, first.cookies)

    def test_guest_merge_without_account_cart_requires_real_saved_items_and_only_runs_once(self):
        added = self.add(2)
        guest = Cart.objects.get(pk=added.data["id"])
        self.client.force_authenticate(self.user)
        for _ in range(2):
            self.client.cookies[CART_TOKEN_COOKIE_NAME] = str(guest.guest_token)
            response = self.client.get(self.url)
            self.assertEqual(response.data["item_count"], 2)
        target = Cart.objects.get(user=self.user, is_active=True)
        self.assertNotEqual(target.pk, guest.pk)
        self.assertEqual(Cart.objects.count(), 2)
        guest.refresh_from_db()
        self.assertFalse(guest.is_active)

    def test_guest_merge_into_existing_account_cart_preserves_identity_and_quantities(self):
        guest_response = self.add(2)
        token = guest_response.cookies[CART_TOKEN_COOKIE_NAME].value
        target = Cart.objects.create(user=self.user)
        CartItem.objects.create(cart=target, product=self.product, quantity=3)
        self.client.force_authenticate(self.user)
        for _ in range(2):
            self.client.cookies[CART_TOKEN_COOKIE_NAME] = token
            response = self.client.get(self.url)
            self.assertEqual(response.data["id"], target.pk)
            self.assertEqual(response.data["item_count"], 5)

    def test_an_empty_guest_cart_does_not_create_a_new_empty_account_cart_on_login(self):
        guest = Cart.objects.create(guest_token=uuid.uuid4())
        self.client.cookies[CART_TOKEN_COOKIE_NAME] = str(guest.guest_token)
        self.client.force_authenticate(self.user)
        response = self.client.get(self.url)
        self.assertIsNone(response.data["id"])
        self.assertEqual(response.data["items"], [])
        self.assertEqual(Cart.objects.count(), 1)
        self.assertEqual(response.cookies[CART_TOKEN_COOKIE_NAME].value, "")

    def test_failed_add_also_rolls_back_login_merge_and_new_account_cart(self):
        guest = self.add(2)
        token = guest.cookies[CART_TOKEN_COOKIE_NAME].value
        self.client.cookies[CART_TOKEN_COOKIE_NAME] = token
        self.client.force_authenticate(self.user)
        self.assertEqual(self.add(1000).status_code, 400)
        self.assertEqual(Cart.objects.count(), 1)
        original = Cart.objects.get(guest_token=token)
        self.assertTrue(original.is_active)
        self.assertEqual(original.items.get().quantity, 2)
        self.assertIsNone(original.user_id)

    def test_non_add_mutations_cannot_create_a_cart(self):
        self.assert_virtual_empty(self.client.post(reverse("commerce-cart-confirm-prices")))
        item_url = reverse("commerce-cart-item-detail", args=[12345])
        self.assertEqual(self.client.patch(item_url, {"quantity": 1}, format="json").status_code, 400)
        self.assertEqual(self.client.delete(item_url).status_code, 400)
        self.assertFalse(Cart.objects.exists())

    def checkout_payload(self, method):
        return {**self.data, "payment_method": method, "delivery_quote_token": "test-quote", "recaptcha_token": "test"}

    def saved_guest_cart(self):
        self.assert_virtual_empty(self.client.get(self.url))
        added = self.add()
        self.client.cookies[CART_TOKEN_COOKIE_NAME] = added.cookies[CART_TOKEN_COOKIE_NAME].value
        return added.data["id"]

    @override_settings(CASH_ON_DELIVERY_ENABLED=True)
    def test_lazy_first_add_preserves_cod_checkout_and_idempotent_replay_after_cart_is_emptied(self):
        cart_id = self.saved_guest_cart()
        key = str(uuid.uuid4())
        with patch("commerce.views.validate_recaptcha", return_value=True), patch(
            "commerce.views.build_terms_acceptance_snapshot", return_value=self.terms,
        ), patch("commerce.serializers.resolve_delivery_location", return_value=SimpleNamespace(name="Tbilisi")), patch(
            "commerce.services.resolve_checkout_delivery", return_value=self.quote,
        ):
            response = self.client.post(reverse("commerce-order-checkout"), self.checkout_payload("cash_on_delivery"),
                                        format="json", HTTP_IDEMPOTENCY_KEY=key)
            self.assertEqual(response.status_code, 201, response.data)
            replay = self.client.post(reverse("commerce-order-checkout"), self.checkout_payload("cash_on_delivery"),
                                      format="json", HTTP_IDEMPOTENCY_KEY=key)
        self.assertEqual(replay.status_code, 200, replay.data)
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(Cart.objects.count(), 1)
        self.assertEqual(self.client.get(self.url).data["id"], cart_id)
        self.assertEqual(CartItem.objects.count(), 0)

    def test_lazy_first_add_preserves_bog_start_and_replay_without_a_second_bank_create(self):
        cart_id = self.saved_guest_cart()
        bank = Mock()
        bank.create_order.return_value = BogCreateOrderResult(
            order_id="lazy-cart-bog", redirect_url="https://payment.bog.ge/?order_id=lazy-cart-bog",
            details_url="https://api.bog.ge/payments/v1/receipt/lazy-cart-bog", provider_reference={},
        )
        key = str(uuid.uuid4())
        with patch("commerce.views.validate_recaptcha", return_value=True), patch(
            "commerce.views.build_terms_acceptance_snapshot", return_value=self.terms,
        ), patch("commerce.serializers.resolve_delivery_location", return_value=SimpleNamespace(name="Tbilisi")), patch(
            "commerce.card_payments.BogPaymentsClient.from_settings", return_value=bank,
        ):
            response = self.client.post(reverse("commerce-cart-card-payment-start"), self.checkout_payload("card"),
                                        format="json", HTTP_IDEMPOTENCY_KEY=key)
            self.assertEqual(response.status_code, 201, response.data)
            replay = self.client.post(reverse("commerce-cart-card-payment-start"), self.checkout_payload("card"),
                                      format="json", HTTP_IDEMPOTENCY_KEY=key)
        self.assertEqual(replay.status_code, 200, replay.data)
        bank.create_order.assert_called_once()
        self.assertEqual(Cart.objects.count(), 1)
        self.assertEqual(PaymentTransaction.objects.get().checkout_snapshot["source_reference"]["cart_id"], cart_id)

    def test_lazy_first_add_preserves_credo_start_and_owner_bound_replay(self):
        cart_id = self.saved_guest_cart()
        bank = Mock(merchant_id="999999999999")
        bank.create_order.return_value = CredoCreateOrderResult("https://ganvadeba.credo.ge/installment/lazy-cart")
        key = str(uuid.uuid4())
        payload = {**self.checkout_payload("credo"), "requested_offer": "dayavi"}
        with patch("commerce.credo_views.validate_recaptcha", return_value=True), patch(
            "commerce.credo_views.build_terms_acceptance_snapshot", return_value=self.terms,
        ), patch("commerce.serializers.resolve_delivery_location", return_value=SimpleNamespace(name="Tbilisi")), patch(
            "commerce.credo_views.credo_start_configuration", return_value=(bank, 1200, True),
        ):
            response = self.client.post(reverse("commerce-cart-credo-start"), payload, format="json", HTTP_IDEMPOTENCY_KEY=key)
            self.assertEqual(response.status_code, 201, response.data)
            replay = self.client.post(reverse("commerce-cart-credo-start"), payload, format="json", HTTP_IDEMPOTENCY_KEY=key)
        self.assertEqual(replay.status_code, 200, replay.data)
        self.assertEqual(response.data["application_token"], replay.data["application_token"])
        bank.create_order.assert_called_once()
        self.assertEqual(Cart.objects.count(), 1)
        self.assertEqual(CredoApplication.objects.get().checkout_snapshot["source_reference"]["cart_id"], cart_id)

    def test_empty_checkout_and_payment_start_cannot_create_carts_orders_reservations_or_bank_calls(self):
        bank = Mock(merchant_id="999999999999")
        with patch("commerce.views.validate_recaptcha", return_value=True), patch(
            "commerce.credo_views.validate_recaptcha", return_value=True,
        ), patch("commerce.credo_views.credo_start_configuration", return_value=(bank, 1200, True)):
            for url, payload in (
                ("commerce-order-checkout", {}),
                ("commerce-cart-card-payment-start", {}),
                ("commerce-cart-credo-start", {**self.data, "requested_offer": "dayavi"}),
            ):
                response = self.client.post(reverse(url), payload, format="json", HTTP_IDEMPOTENCY_KEY=str(uuid.uuid4()))
                self.assertEqual(response.status_code, 400, response.data)
                self.assertFalse(Cart.objects.exists())
        self.assertFalse(Order.objects.exists())
        self.assertFalse(PaymentTransaction.objects.exists())
        self.assertFalse(StockReservation.objects.exists())
        self.assertFalse(CredoApplication.objects.exists())
        bank.create_order.assert_not_called()
        bank.get_status.assert_not_called()
