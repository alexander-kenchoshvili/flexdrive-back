from datetime import datetime, timedelta
from decimal import Decimal
from uuid import uuid4
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core import signing
from django.urls import reverse
from django.test import RequestFactory, SimpleTestCase
from django.utils import timezone
from rest_framework.test import APIClient, APITestCase

from catalog.models import Category, Product
from commerce.delivery_quote_data import contents_fingerprint, normalize_quote_items
from commerce.models import BuyNowSession, Cart, CartItem, Order, PaymentTransaction, StockReservation
from commerce.services import build_checkout_owner_fingerprint
from commerce.wingo_quotes import QUOTE_SIGNING_SALT

from .authentication import BUSINESS_COOKIE, SESSION_KIND, session_store
from .models import CheckoutProgress
from .checkout_device import checkout_device_type
from .reports import TBILISI


class CheckoutReportTests(APITestCase):
    def setUp(self):
        category = Category.objects.create(name="Parts", slug="parts")
        self.product = Product.objects.create(category=category, name="ფარი", slug="light", sku="SUP-001",
                                              internal_sku="FD-TEST-1", price=60, shipping_weight_kg=1)
        self.token = uuid4()
        self.cart = Cart.objects.create(guest_token=self.token)
        self.item = CartItem.objects.create(cart=self.cart, product=self.product, quantity=1, unit_price_snapshot=60)
        self.client.cookies["cart_token"] = str(self.token)
        self.collect = reverse("business:checkout-progress")
        self.report = reverse("business:checkout")
        self.start = timezone.now().astimezone(TBILISI).replace(hour=10, minute=0, second=0) - timedelta(days=2)

    def observe(self, stage="opened", **fields):
        return self.client.post(self.collect, {"source": "cart", "stage": stage,
            "analytics_consent": True, **fields}, format="json")

    def enable_report(self):
        owner = get_user_model().objects.create_superuser("checkout-owner", "owner@example.test", "test-password")
        session = session_store()
        session.update({"kind": SESSION_KIND, "user_id": owner.pk, "auth_hash": owner.get_session_auth_hash()})
        session.save()
        self.client.cookies[BUSINESS_COOKIE] = session.session_key

    def report_for_product(self, **query):
        day = self.start.astimezone(TBILISI).date().isoformat()
        response = self.client.get(self.report, {"start": day, "end": day, "product_id": self.product.pk, **query})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Cache-Control"], "no-store")
        return response.data

    def completed_case(self):
        # Completion metadata/redaction remains intact internally, but the
        # operational report must never expose any successful case.
        from .checkout_report import _cases, _case_payload, _outcome
        report = self.report_for_product()
        self.assertEqual(report["products"], [])
        self.assertIsNone(report["detail"])
        case = next(case for case in _cases(list(CheckoutProgress.objects.all()), list(PaymentTransaction.objects.all())) if case.paid_at)
        result, reason = _outcome(case, timezone.now())
        return _case_payload((case, result, reason), self.product.pk)

    def payment(self, minute, status="failed", with_provider=True):
        order = (Order.objects.create(order_number=f"CHECKOUT-{minute}", subtotal=60, total=69, payment_status="paid")
                 if status == "paid" else None)
        paid_at = self.start + timedelta(minutes=minute, seconds=20) if order else None
        reservation = StockReservation.objects.create(guest_token=self.token, expires_at=self.start + timedelta(days=1))
        payment = PaymentTransaction.objects.create(order=order, reservation=reservation, provider="bog", action="sale", status=status,
            amount=69, provider_order_id="PRIVATE-BANK" if with_provider else "", captured_at=paid_at,
            provider_reference={"details": {"order_status": {"key": "rejected"}, "payment_detail": {"code": "109"},
                                            "private": "PRIVATE-CARD"}} if status == "failed" and with_provider else {},
            checkout_snapshot={"source": "cart", "owner_fingerprint": build_checkout_owner_fingerprint(guest_token=self.token),
                "source_reference": {"cart_id": self.cart.pk}, "buyer": {"phone": "PRIVATE-PHONE"},
                "items": [{"product_id": self.product.pk, "quantity": 1, "unit_price": "60.00"}],
                "totals": {"subtotal": "60.00", "delivery": "9.00", "total": "69.00", "currency": "GEL"},
                "delivery": {"service_slug": "standard"}})
        created = self.start + timedelta(minutes=minute)
        PaymentTransaction.objects.filter(pk=payment.pk).update(created_at=created, updated_at=created + timedelta(seconds=20))
        return payment

    def test_collection_needs_existing_checkout_consent_and_csrf_and_deduplicates(self):
        strict = APIClient(enforce_csrf_checks=True)
        self.assertEqual(strict.post(self.collect, {"source": "cart", "stage": "opened",
            "analytics_consent": True}, format="json").status_code, 403)
        self.assertEqual(self.observe(analytics_consent=False).status_code, 204)
        self.assertEqual(self.observe(phone="PRIVATE-PHONE").status_code, 400)
        self.assertEqual(self.observe("quoted", quote_token="forged").status_code, 400)
        self.assertFalse(CheckoutProgress.objects.exists())
        self.assertEqual(self.observe().status_code, 204)
        self.assertEqual(self.observe().status_code, 204)
        self.assertEqual(CheckoutProgress.objects.count(), 1)
        self.client.cookies.clear()
        self.assertEqual(self.observe("form_invalid").status_code, 204)
        self.assertEqual(CheckoutProgress.objects.count(), 1)
        self.assertEqual(self.client.get(self.report).status_code, 401)

    def test_buy_now_and_signed_quote_store_only_safe_fields(self):
        session = BuyNowSession.objects.create(guest_token=self.token, product=self.product, unit_price_snapshot=60, quantity=1)
        session = BuyNowSession.objects.select_related("product").get(pk=session.pk)
        self.client.cookies["buy_now_token"] = str(self.token)
        amount = Decimal("9.00")
        payload = {"source": "buy_now", "service_slug": "standard", "customer_delivery_price": str(amount),
                   "contents_fingerprint": contents_fingerprint(normalize_quote_items([session])),
                   "city_name": "PRIVATE-CITY"}
        token = signing.dumps(payload, salt=QUOTE_SIGNING_SALT)
        self.assertEqual(self.observe("quoted", source="buy_now", quote_token=token).status_code, 204)
        row = CheckoutProgress.objects.get()
        self.assertEqual(row.delivery_amount, amount)
        self.assertEqual(row.delivery_service, "standard")
        self.assertEqual(row.items, [[self.product.pk, 1, "60.00"]])
        self.assertNotIn(str(self.token), str(CheckoutProgress.objects.values().get()))
        self.assertNotIn("PRIVATE-CITY", str(CheckoutProgress.objects.values().get()))

    def test_report_groups_retry_then_paid_and_does_not_expose_identity_or_bank_payload(self):
        self.observe()
        CheckoutProgress.objects.update(created_at=self.start)
        failed = self.payment(1)
        self.payment(2)
        self.payment(3, status="paid")
        self.enable_report()
        report = self.report_for_product(q="FD-TEST-1", result="paid_later")
        self.assertEqual(report["products"], [])
        self.assertIsNone(report["detail"])
        case = self.completed_case()
        self.assertEqual(case["result"], "paid_later")
        self.assertEqual(case["payment_attempts"], 3)
        self.assertEqual(case["steps"][0]["label"], "გაფორმების გვერდი გაიხსნა")
        self.assertIn("ბანკმა ტექნიკური შეცდომა დააფიქსირა", [step["label"] for step in case["steps"]])
        self.assertNotIn("PRIVATE", str(report))
        self.assertNotIn(str(self.token), str(report))
        failed.refresh_from_db()
        self.assertEqual(failed.status, "failed")

    def test_report_distinguishes_form_problem_from_missing_bank_reply(self):
        self.observe("form_invalid")
        CheckoutProgress.objects.update(created_at=self.start)
        self.enable_report()
        case = self.report_for_product()["detail"]["cases"][0]
        self.assertEqual(case["result"], "before_bank")
        self.assertEqual(case["reason"], "ფორმა შევსებას ან შესწორებას ითხოვდა")
        self.payment(2, status="pending", with_provider=False)
        case = self.report_for_product()["detail"]["cases"][0]
        self.assertEqual(case["result"], "bank_pending")
        self.assertIn("ბანკის პასუხი ჯერ ვერ დადასტურდა", [step["label"] for step in case["steps"]])

    def test_devices_are_coarse_consented_and_deduplicated_per_device_without_raw_agent(self):
        self.client.credentials(HTTP_USER_AGENT="Mozilla/5.0 (iPhone) PRIVATE-AGENT Mobile/15")
        self.observe(analytics_consent=False)
        self.assertFalse(CheckoutProgress.objects.exists())
        with patch("business.checkout_progress.timezone.now", return_value=self.start):
            self.observe()
            self.observe()
            self.client.credentials(HTTP_USER_AGENT="Mozilla/5.0 (Windows NT 10.0) PRIVATE-DESKTOP")
            self.observe()
        self.assertEqual(list(CheckoutProgress.objects.order_by("pk").values_list("device_type", flat=True)),
                         ["mobile", "desktop"])
        self.assertNotIn("PRIVATE", str(list(CheckoutProgress.objects.values())))
        self.enable_report()
        case = self.report_for_product()["detail"]["cases"][0]
        self.assertEqual(case["devices"], ["desktop", "mobile"])
        self.assertEqual(datetime.fromisoformat(case["started_at"]), self.start)
        self.assertEqual([step["device_type"] for step in case["steps"]], ["mobile", "desktop"])
        self.assertEqual(case["payment_attempts"], 0)

    def test_missing_devices_and_bank_only_cases_remain_unknown(self):
        self.observe()
        CheckoutProgress.objects.update(created_at=self.start)
        self.enable_report()
        case = self.report_for_product()["detail"]["cases"][0]
        self.assertEqual(case["devices"], ["unknown"])
        self.assertEqual(case["steps"][0]["device_type"], "unknown")
        CheckoutProgress.objects.all().delete()
        self.payment(1)
        case = self.report_for_product()["detail"]["cases"][0]
        self.assertEqual(case["devices"], ["unknown"])
        self.assertFalse(case["has_checkout_steps"])
        self.assertNotIn("device_type", case["steps"][0])

    def test_staff_and_client_supplied_device_cannot_create_device_observations(self):
        self.assertEqual(self.observe(device_type="desktop").status_code, 400)
        staff = get_user_model().objects.create_user("staff-checkout", is_staff=True)
        self.client.force_authenticate(staff)
        self.client.credentials(HTTP_USER_AGENT="Mozilla/5.0 (iPhone)")
        self.assertEqual(self.observe().status_code, 204)
        self.assertFalse(CheckoutProgress.objects.exists())

    def test_form_diagnostics_are_fixed_codes_and_distinct_retry_fields_survive_dedup(self):
        diagnostic = {"origin": "browser", "payment_method": "card", "fields": [
            {"field": "phone", "code": "invalid_format"}, {"field": "personal_number", "code": "invalid_format"},
        ]}
        self.assertEqual(self.observe("form_invalid", form_diagnostics=diagnostic).status_code, 204)
        diagnostic["fields"].reverse()
        self.assertEqual(self.observe("form_invalid", form_diagnostics=diagnostic).status_code, 204)
        self.assertEqual(CheckoutProgress.objects.count(), 1)
        for changed in (
            {**diagnostic, "fields": [{"field": "terms_accepted", "code": "acceptance_required"}]},
            {**diagnostic, "origin": "server", "http_status": 400},
            {**diagnostic, "payment_method": "credo_dayavi"},
            {**diagnostic, "fields": [{"field": "phone", "code": "required"}]},
        ):
            self.assertEqual(self.observe("form_invalid", form_diagnostics=changed).status_code, 204)
        self.assertEqual(CheckoutProgress.objects.count(), 5)
        row = CheckoutProgress.objects.first()
        self.assertEqual([issue["field"] for issue in row.form_diagnostics["fields"]], ["personal_number", "phone"])

    def test_form_diagnostics_reject_raw_values_messages_unknown_keys_and_unbounded_lists(self):
        diagnostic = {"origin": "browser", "payment_method": "card", "fields": [{"field": "phone", "code": "invalid_format"}]}
        for changed in (
            {**diagnostic, "value": "PRIVATE-PHONE"}, {**diagnostic, "message": "PRIVATE-MESSAGE"},
            {**diagnostic, "fields": [{"field": "phone", "code": "invalid", "value": "PRIVATE"}]},
            {**diagnostic, "fields": [{"field": "PRIVATE", "code": "invalid"}]},
            {**diagnostic, "fields": [{"field": "phone", "code": "PRIVATE"}]},
            {**diagnostic, "origin": "PRIVATE"}, {**diagnostic, "payment_method": "PRIVATE"},
            {**diagnostic, "fields": []}, {**diagnostic, "fields": diagnostic["fields"] * 18},
            {**diagnostic, "fields": diagnostic["fields"] * 2}, {**diagnostic, "http_status": 400},
            {**diagnostic, "origin": "server", "http_status": 200},
            {**diagnostic, "origin": "server", "http_status": 600},
        ):
            with self.subTest(changed=changed):
                self.assertEqual(self.observe("form_invalid", form_diagnostics=changed).status_code, 400)
        self.assertEqual(self.observe("opened", form_diagnostics=diagnostic).status_code, 400)
        self.assertFalse(CheckoutProgress.objects.exists())

    def test_diagnostic_collection_keeps_consent_owner_staff_and_csrf_guards(self):
        diagnostic = {"origin": "browser", "payment_method": "card", "fields": [{"field": "phone", "code": "required"}]}
        self.assertEqual(self.observe("form_invalid", analytics_consent=False, form_diagnostics=diagnostic).status_code, 204)
        strict = APIClient(enforce_csrf_checks=True)
        strict.cookies["cart_token"] = str(self.token)
        self.assertEqual(strict.post(self.collect, {"source": "cart", "stage": "form_invalid", "analytics_consent": True,
                                                  "form_diagnostics": diagnostic}, format="json").status_code, 403)
        self.client.cookies["cart_token"] = str(uuid4())
        self.assertEqual(self.observe("form_invalid", form_diagnostics=diagnostic).status_code, 204)
        self.client.force_authenticate(get_user_model().objects.create_user("diagnostic-staff", is_staff=True))
        self.assertEqual(self.observe("form_invalid", form_diagnostics=diagnostic).status_code, 204)
        self.assertFalse(CheckoutProgress.objects.exists())

    def test_both_checkout_sources_and_account_owners_can_record_diagnostics(self):
        diagnostic = {"origin": "server", "payment_method": "credo_installment", "http_status": 400,
                      "fields": [{"field": "company_is_vat_registered", "code": "selection_required"}]}
        user = get_user_model().objects.create_user("diagnostic-buyer")
        CartItem.objects.create(cart=Cart.objects.create(user=user), product=self.product, quantity=1, unit_price_snapshot=60)
        BuyNowSession.objects.create(user=user, product=self.product, quantity=1, unit_price_snapshot=60)
        guest_token = uuid4()
        BuyNowSession.objects.create(guest_token=guest_token, product=self.product, quantity=1, unit_price_snapshot=60)
        self.client.cookies["buy_now_token"] = str(guest_token)
        for owner in (None, user):
            self.client.force_authenticate(owner)
            self.client.cookies["cart_token"] = str(self.token)
            self.client.cookies["buy_now_token"] = str(guest_token)
            for source in ("cart", "buy_now"):
                self.assertEqual(self.observe("form_invalid", source=source, form_diagnostics=diagnostic,
                    analytics_consent=False, operational_checkout=True,
                    form_snapshot={"values": {"phone": "555123456", "company_is_vat_registered": False}}).status_code, 204)
        self.assertEqual(CheckoutProgress.objects.count(), 4)
        self.assertEqual(CheckoutProgress.objects.filter(form_owner=user).count(), 2)

    def test_report_presents_safe_field_reasons_origin_method_and_legacy_unknown(self):
        self.observe("form_invalid")
        self.observe("form_invalid", form_diagnostics={"origin": "browser", "payment_method": "card", "fields": [
            {"field": "personal_number", "code": "invalid_format"}, {"field": "terms_accepted", "code": "acceptance_required"},
        ]})
        self.observe("form_invalid", form_diagnostics={"origin": "server", "payment_method": "credo_dayavi", "http_status": 400,
            "fields": [{"field": "email", "code": "invalid_format"}, {"field": "address_line", "code": "too_long"}]})
        CheckoutProgress.objects.update(created_at=self.start)
        self.enable_report()
        case = self.report_for_product()["detail"]["cases"][0]
        old, browser, server = case["steps"]
        self.assertIsNone(old["form_diagnostics"])
        self.assertEqual(old["stage"], "form_invalid")
        self.assertEqual(browser["form_diagnostics"]["fields"][0], {
            "field": "personal_number", "label": "პირადი ნომერი", "reason": "საჭიროა 11-ნიშნა პირადი ნომერი"})
        self.assertEqual(browser["form_diagnostics"]["origin"], "browser")
        self.assertEqual(server["form_diagnostics"]["payment_label"], "კრედოს დაყავი")
        self.assertEqual(server["form_diagnostics"]["http_status"], 400)
        self.assertEqual(case["payment_attempts"], 0)
        self.assertEqual(case["result"], "before_bank")

    def test_malformed_stored_diagnostics_do_not_leak_arbitrary_data(self):
        self.observe("form_invalid")
        CheckoutProgress.objects.update(created_at=self.start, form_diagnostics={
            "origin": "server", "payment_method": "card", "fields": [{"field": "phone", "code": "invalid"}],
            "message": "PRIVATE-ERROR", "phone": "PRIVATE-PHONE"})
        self.enable_report()
        report = self.report_for_product()
        self.assertNotIn("PRIVATE", str(report))
        self.assertIsNone(report["detail"]["cases"][0]["steps"][0]["form_diagnostics"])

    def test_new_diagnostic_errors_preserve_later_verified_payment_outcome(self):
        self.observe("form_invalid", form_diagnostics={"origin": "browser", "payment_method": "card",
            "fields": [{"field": "phone", "code": "required"}]})
        CheckoutProgress.objects.update(created_at=self.start)
        self.payment(2, status="paid")
        self.enable_report()
        case = self.completed_case()
        self.assertEqual(case["result"], "paid_later")
        self.assertEqual(case["payment_attempts"], 1)

    def test_operational_capture_records_partial_and_invalid_values_without_analytics_consent(self):
        snapshot = {"values": {"first_name": "ანა", "last_name": "ტესტი", "phone": "+995 555 12 34 56",
                               "personal_number": "123", "email": "invalid email", "terms_accepted": False},
                    "truncated_fields": []}
        response = self.observe("form_updated", analytics_consent=False, operational_checkout=True, form_snapshot=snapshot)
        self.assertEqual(response.status_code, 204)
        self.assertEqual(response["Cache-Control"], "no-store")
        self.assertEqual(CheckoutProgress.objects.get().form_snapshot["values"], snapshot["values"])
        diagnostic = {"origin": "browser", "payment_method": "card", "fields": [{"field": "personal_number", "code": "invalid_format"}]}
        self.assertEqual(self.observe("form_invalid", analytics_consent=False, operational_checkout=True,
                                      form_snapshot=snapshot, form_diagnostics=diagnostic).status_code, 204)
        self.assertEqual(self.observe("opened", analytics_consent=False, operational_checkout=True).status_code, 204)
        self.assertEqual(CheckoutProgress.objects.count(), 3)

    def test_snapshots_keep_empty_corrections_and_changed_values_within_dedup_window(self):
        for values in ({"phone": "555123456"}, {"phone": "555123457"}, {"phone": ""}):
            self.assertEqual(self.observe("form_updated", operational_checkout=True, form_snapshot={"values": values}).status_code, 204)
        self.observe("form_updated", operational_checkout=True, form_snapshot={"values": {"phone": ""}})
        self.assertEqual(CheckoutProgress.objects.count(), 3)
        CheckoutProgress.objects.update(created_at=self.start)
        self.enable_report()
        snapshot = self.report_for_product()["detail"]["cases"][0]["form_snapshot"]
        self.assertEqual(snapshot["fields"], [{"field": "phone", "label": "ტელეფონის ნომერი", "value": "", "truncated": False}])

    def test_snapshot_is_only_exposed_in_authorized_selected_case_and_error_step(self):
        for stage, phone in (("form_invalid", "555123456"), ("form_updated", "555123457")):
            self.observe(stage, operational_checkout=True, form_snapshot={"values": {
                "first_name": "PRIVATE-NAME", "phone": phone, "personal_number": "00000000001"}})
        CheckoutProgress.objects.update(created_at=self.start)
        day = self.start.date().isoformat()
        self.assertEqual(self.client.get(self.report, {"start": day, "end": day}).status_code, 401)
        self.enable_report()
        listing = self.client.get(self.report, {"start": day, "end": day}).data
        self.assertNotIn("PRIVATE-NAME", str(listing))
        self.assertNotIn("555123456", str(listing))
        case = self.report_for_product()["detail"]["cases"][0]
        self.assertEqual(next(f["value"] for f in case["form_snapshot"]["fields"] if f["field"] == "phone"), "555123457")
        self.assertEqual(next(f["value"] for f in case["steps"][0]["form_snapshot"]["fields"] if f["field"] == "phone"), "555123456")

    def test_capture_without_consent_retains_owner_csrf_and_staff_guards(self):
        values = {"source": "cart", "stage": "form_updated", "analytics_consent": False,
                  "operational_checkout": True, "form_snapshot": {"values": {"phone": "555123456"}}}
        strict = APIClient(enforce_csrf_checks=True)
        strict.cookies["cart_token"] = str(self.token)
        self.assertEqual(strict.post(self.collect, values, format="json").status_code, 403)
        other = APIClient()
        other.cookies["cart_token"] = str(uuid4())
        self.assertEqual(other.post(self.collect, values, format="json").status_code, 204)
        other.force_authenticate(get_user_model().objects.create_user("capture-staff", is_staff=True))
        self.assertEqual(other.post(self.collect, values, format="json").status_code, 204)
        self.assertFalse(CheckoutProgress.objects.exists())

    def test_capture_rejects_unknown_secrets_nested_objects_oversize_and_wrong_stages(self):
        for snapshot in (
            {"values": {"password": "SECRET"}}, {"values": {"phone": {"raw": "PRIVATE"}}},
            {"values": {"phone": "x" * 129}}, {"values": {"note": "x" * 2049}},
            {"values": {"phone": "ok"}, "token": "SECRET"},
            {"values": {"phone": "ok"}, "truncated_fields": ["password"]},
            {"values": {"phone": "ok"}, "truncated_fields": ["phone", "phone"]},
        ):
            with self.subTest(snapshot=snapshot):
                self.assertEqual(self.observe("form_updated", operational_checkout=True, form_snapshot=snapshot).status_code, 400)
        self.assertEqual(self.observe("form_updated", operational_checkout=True).status_code, 400)
        self.assertEqual(self.observe("opened", operational_checkout=True, form_snapshot={"values": {"phone": "555123456"}}).status_code, 400)
        self.assertEqual(self.observe("submitted", form_snapshot={"values": {"phone": "555123456"}}).status_code, 400)
        self.assertEqual(self.observe("submitted", operational_checkout=True, form_owner=123).status_code, 400)
        self.assertFalse(CheckoutProgress.objects.exists())

    def test_account_snapshot_rows_are_erased_on_account_deletion(self):
        user = get_user_model().objects.create_user("capture-account")
        CartItem.objects.create(cart=Cart.objects.create(user=user), product=self.product, quantity=1, unit_price_snapshot=60)
        self.client.force_authenticate(user)
        self.observe("form_updated", operational_checkout=True, form_snapshot={"values": {"phone": "555123456"}})
        self.assertEqual(CheckoutProgress.objects.get().form_owner_id, user.pk)
        user.delete()
        self.assertFalse(CheckoutProgress.objects.exists())

    def test_malformed_snapshot_values_are_not_exposed_and_legacy_details_stay_unknown(self):
        self.observe("form_invalid")
        CheckoutProgress.objects.update(created_at=self.start, form_snapshot={"values": {"password": "PRIVATE-SECRET"}})
        self.enable_report()
        report = self.report_for_product()
        self.assertIsNone(report["detail"]["cases"][0]["form_snapshot"])
        self.assertIsNone(report["detail"]["cases"][0]["steps"][0]["form_snapshot"])
        self.assertNotIn("PRIVATE", str(report))

    def test_snapshot_preserves_boolean_location_and_truncation_presentation(self):
        self.observe("form_updated", operational_checkout=True, form_snapshot={"values": {
            "buyer_type": "legal_entity", "company_name": "Company", "company_is_vat_registered": False,
            "delivery_region_id": 1, "delivery_region_name": "თბილისი", "delivery_city_id": 2,
            "delivery_city_name": "თბილისი", "personal_number": "not-applicable", "note": "long note",
        }, "truncated_fields": ["note"]})
        CheckoutProgress.objects.update(created_at=self.start)
        self.enable_report()
        fields = {f["field"]: f for f in self.report_for_product()["detail"]["cases"][0]["form_snapshot"]["fields"]}
        self.assertEqual(fields["company_is_vat_registered"]["value"], "არა")
        self.assertEqual(fields["delivery_region_id"]["value"], "თბილისი")
        self.assertEqual(fields["delivery_city_id"]["value"], "თბილისი")
        self.assertTrue(fields["note"]["truncated"])
        self.assertNotIn("personal_number", fields)

    def test_return_to_previous_value_survives_dedup_and_exact_request_replay_does_not_duplicate(self):
        last_id = None
        for phone in ("555123456", "555123457", "555123456"):
            last_id = str(uuid4())
            self.assertEqual(self.observe("form_updated", operational_checkout=True, observation_id=last_id,
                form_snapshot={"values": {"phone": phone}}).status_code, 204)
        self.observe("form_updated", operational_checkout=True, observation_id=last_id,
                     form_snapshot={"values": {"phone": "555123456"}})
        self.assertEqual(CheckoutProgress.objects.count(), 3)
        CheckoutProgress.objects.update(created_at=self.start)
        self.enable_report()
        fields = self.report_for_product()["detail"]["cases"][0]["form_snapshot"]["fields"]
        self.assertEqual(fields[0]["value"], "555123456")

    def test_clean_success_erases_support_copies_and_is_absent_from_report(self):
        context = str(uuid4())
        self.observe("form_updated", operational_checkout=True, context_id=context,
                     form_snapshot={"values": {"first_name": "PRIVATE-NAME", "phone": "555123456"}})
        CheckoutProgress.objects.update(created_at=self.start)
        with self.captureOnCommitCallbacks(execute=True):
            payment = self.payment(2, status="paid")
        self.assertFalse(CheckoutProgress.objects.exclude(form_snapshot={}).exists())
        self.assertTrue(CheckoutProgress.objects.filter(stage="completed").exists())
        payment.refresh_from_db()
        self.assertEqual(payment.checkout_snapshot["buyer"]["phone"], "PRIVATE-PHONE")
        self.enable_report()
        self.assertEqual(self.report_for_product()["products"], [])

    def test_recovered_success_keeps_error_codes_times_and_clears_all_private_values(self):
        self.observe("form_invalid", operational_checkout=True, context_id=str(uuid4()),
                     form_snapshot={"values": {"phone": "555123456", "personal_number": "PRIVATE-ID"}},
                     form_diagnostics={"origin": "browser", "payment_method": "card", "fields": [{"field": "phone", "code": "required"}]})
        CheckoutProgress.objects.update(created_at=self.start)
        with self.captureOnCommitCallbacks(execute=True):
            self.payment(2, status="paid")
        self.assertFalse(CheckoutProgress.objects.exclude(form_snapshot={}).exists())
        self.enable_report()
        case = self.completed_case()
        self.assertEqual(case["result"], "paid_later")
        self.assertIsNone(case["form_snapshot"])
        self.assertIsNone(case["steps"][0]["form_snapshot"])
        self.assertEqual(case["steps"][0]["form_diagnostics"]["fields"][0]["field"], "phone")
        self.assertNotIn("555123456", str(case))
        self.assertNotIn("PRIVATE-ID", str(case))

    def test_pending_or_failed_payment_keeps_data_and_client_cannot_claim_success(self):
        self.observe("form_invalid", operational_checkout=True, form_snapshot={"values": {"phone": "555123456"}})
        with self.captureOnCommitCallbacks(execute=True):
            self.payment(1, status="pending")
            self.payment(2, status="failed")
        self.assertTrue(CheckoutProgress.objects.exclude(form_snapshot={}).exists())
        for values in ({"stage": "completed"}, {"stage": "closed_context"}, {"completed_at": self.start.isoformat()}):
            self.assertEqual(self.observe(**values).status_code, 400)
        self.assertFalse(CheckoutProgress.objects.filter(stage="completed").exists())

    def test_closed_context_cannot_restore_values_and_new_context_can_start_a_new_purchase(self):
        context = str(uuid4())
        self.observe("form_updated", operational_checkout=True, context_id=context,
                     form_snapshot={"values": {"phone": "555123456"}})
        CheckoutProgress.objects.update(created_at=self.start)
        with self.captureOnCommitCallbacks(execute=True):
            payment = self.payment(2, status="paid")
        self.observe("form_updated", operational_checkout=True, context_id=context, observation_id=str(uuid4()),
                     form_snapshot={"values": {"phone": "555123457"}})
        self.assertFalse(CheckoutProgress.objects.exclude(form_snapshot={}).exists())
        self.observe("form_updated", operational_checkout=True, context_id=str(uuid4()), observation_id=str(uuid4()),
                     basket_contents=[[self.product.pk, "60.00", 1]], form_snapshot={"values": {"phone": "555123458"}})
        self.assertEqual(CheckoutProgress.objects.exclude(form_snapshot={}).count(), 1)
        with self.captureOnCommitCallbacks(execute=True):
            payment.save(update_fields=["status"])
        self.assertEqual(CheckoutProgress.objects.exclude(form_snapshot={}).get().form_snapshot["values"]["phone"], "555123458")

    def test_stale_basket_contents_cannot_attach_old_values_to_changed_products(self):
        self.item.quantity = 2
        self.item.save(update_fields=["quantity"])
        self.assertEqual(self.observe("form_updated", operational_checkout=True, context_id=str(uuid4()),
            basket_contents=[[self.product.pk, "60.00", 1]], form_snapshot={"values": {"phone": "555123456"}}).status_code, 204)
        self.assertFalse(CheckoutProgress.objects.exists())

    def test_cleanup_failure_does_not_fail_purchase_or_expose_successful_customer_data(self):
        self.observe("form_invalid", operational_checkout=True, form_snapshot={"values": {"phone": "555123456"}})
        CheckoutProgress.objects.update(created_at=self.start)
        with self.assertLogs("business.checkout_completion", level="ERROR") as logs:
            with patch("business.checkout_completion.close_checkout_support", side_effect=RuntimeError("PRIVATE-ERROR")):
                with self.captureOnCommitCallbacks(execute=True):
                    payment = self.payment(2, status="paid")
        self.assertNotIn("PRIVATE", str(logs.output))
        self.enable_report()
        case = self.completed_case()
        self.assertEqual(case["result"], "paid_later")
        self.assertIsNone(case["form_snapshot"])
        self.assertIsNone(case["steps"][0]["form_snapshot"])
        with self.captureOnCommitCallbacks(execute=True):
            payment.save(update_fields=["status"])
        self.assertFalse(CheckoutProgress.objects.exclude(form_snapshot={}).exists())

    def test_rolled_back_success_does_not_erase_support_fields_or_create_completion(self):
        from django.db import transaction
        self.observe("form_invalid", operational_checkout=True, form_snapshot={"values": {"phone": "555123456"}})
        with self.captureOnCommitCallbacks(execute=True):
            with self.assertRaises(RuntimeError):
                with transaction.atomic():
                    self.payment(2, status="paid")
                    raise RuntimeError("rollback")
        self.assertTrue(CheckoutProgress.objects.exclude(form_snapshot={}).exists())
        self.assertFalse(CheckoutProgress.objects.filter(stage="completed").exists())
        self.assertFalse(Order.objects.exists())

    def test_success_closes_old_price_versions_of_same_owner_source_and_erases_their_copies(self):
        from .checkout_completion import close_checkout_support
        context = str(uuid4())
        self.observe("form_updated", operational_checkout=True, context_id=context,
                     form_snapshot={"values": {"phone": "555123456"}})
        self.observe("price_changed", operational_checkout=True, context_id=context)
        CheckoutProgress.objects.update(created_at=self.start)
        self.item.unit_price_snapshot = 61
        self.item.save(update_fields=["unit_price_snapshot"])
        self.observe("form_updated", operational_checkout=True, context_id=str(uuid4()),
                     form_snapshot={"values": {"phone": "555123456"}})
        CheckoutProgress.objects.filter(pk=CheckoutProgress.objects.latest("pk").pk).update(created_at=self.start + timedelta(minutes=1))
        identity = (build_checkout_owner_fingerprint(guest_token=self.token), "cart", self.cart.pk,
                    ((self.product.pk, 1, "61.00"),), "GEL")
        close_checkout_support(identity, order_id=999, started_at=self.start + timedelta(minutes=1), completed_at=self.start + timedelta(minutes=2))
        self.assertFalse(CheckoutProgress.objects.exclude(form_snapshot={}).exists())
        self.assertEqual(CheckoutProgress.objects.filter(stage="completed").count(), 1)
        self.enable_report()
        self.assertEqual(self.report_for_product()["products"], [])
        self.assertIsNone(self.report_for_product()["detail"])


    def test_contact_is_visible_two_hours_after_capture_without_payment_or_consent(self):
        self.observe("form_updated", operational_checkout=True, analytics_consent=False, form_snapshot={"values": {
            "first_name": "ანა", "last_name": "ტესტი", "phone": "+995 555 12 34 56"}})
        CheckoutProgress.objects.update(created_at=self.start)
        self.enable_report()
        with patch("business.checkout_report.timezone.now", return_value=self.start + timedelta(hours=2)):
            case = self.report_for_product()["detail"]["cases"][0]
        self.assertEqual([field["field"] for field in case["contact"]], ["phone", "first_name", "last_name"])
        self.assertEqual(case["contact"][0]["value"], "+995 555 12 34 56")
        self.assertFalse(any(field["previous"] for field in case["contact"]))
        self.assertIsNone(case["last_issue"])
        self.assertEqual(case["steps"], [])
        self.assertEqual(case["saved_updates"], 1)
        self.assertEqual(case["label"], "გადახდის დაწყება არ დაფიქსირებულა")

    def test_cleared_contact_keeps_last_nonempty_value_explicitly_marked_as_previous(self):
        for values in ({"first_name": "ანა", "phone": "555123456"}, {"first_name": "ნინო", "phone": "555123457"},
                       {"first_name": "ნინო", "phone": ""}, {"delivery_region_id": 1}):
            self.observe("form_updated", operational_checkout=True, form_snapshot={"values": values})
        CheckoutProgress.objects.update(created_at=self.start)
        self.enable_report()
        case = self.report_for_product()["detail"]["cases"][0]
        fields = {field["field"]: field for field in case["contact"]}
        self.assertEqual(fields["phone"]["value"], "555123457")
        self.assertTrue(fields["phone"]["previous"])
        self.assertEqual(fields["first_name"]["value"], "ნინო")
        self.assertFalse(fields["first_name"]["previous"])
        self.assertNotIn("last_name", fields)
        # The captured latest snapshot is not rewritten to resurrect cleared data.
        self.assertEqual(case["form_snapshot"]["fields"][0]["field"], "delivery_region_id")

    def test_autosaves_cannot_bury_field_errors_and_do_not_fill_the_timeline(self):
        diagnostic = {"origin": "browser", "payment_method": "card", "fields": [
            {"field": "personal_number", "code": "required"}]}
        self.observe("form_invalid", operational_checkout=True, form_diagnostics=diagnostic,
                     form_snapshot={"values": {"phone": "555123456", "personal_number": ""}})
        original = CheckoutProgress.objects.get()
        CheckoutProgress.objects.update(created_at=self.start)
        for index in range(45):
            row = CheckoutProgress.objects.create(source="cart", stage="form_updated", basket_key=original.basket_key,
                event_key=f"support-update-{index}", items=original.items, form_snapshot={"values": {"note": str(index)}})
            CheckoutProgress.objects.filter(pk=row.pk).update(created_at=self.start + timedelta(seconds=index + 1))
        self.enable_report()
        case = self.report_for_product()["detail"]["cases"][0]
        self.assertEqual(case["saved_updates"], 45)
        self.assertEqual(len(case["steps"]), 1)
        self.assertFalse(case["steps_limited"])
        self.assertEqual(case["last_issue"]["form_diagnostics"]["fields"][0], {
            "field": "personal_number", "label": "პირადი ნომერი", "reason": "ველი შესავსებია"})
        self.assertEqual(case["contact"][0]["value"], "555123456")

    def test_recovered_purchase_has_no_contact_even_when_old_snapshots_still_exist(self):
        self.observe("form_invalid", operational_checkout=True, form_snapshot={"values": {"phone": "PRIVATE-PHONE"}})
        CheckoutProgress.objects.update(created_at=self.start)
        self.payment(2, status="paid")
        self.enable_report()
        case = self.completed_case()
        self.assertEqual(case["result"], "paid_later")
        self.assertEqual(case["contact"], [])
        self.assertIsNotNone(case["last_issue"])
        self.assertNotIn("PRIVATE-PHONE", str(case))

    def test_latest_bank_failure_takes_priority_over_an_older_form_issue(self):
        self.observe("form_invalid", operational_checkout=True, form_diagnostics={
            "origin": "browser", "payment_method": "card", "fields": [{"field": "phone", "code": "required"}]})
        CheckoutProgress.objects.update(created_at=self.start)
        self.payment(2)
        self.enable_report()
        issue = self.report_for_product()["detail"]["cases"][0]["last_issue"]
        self.assertEqual(issue["stage"], "bank_result")
        self.assertIsNone(issue["form_diagnostics"])
        self.assertEqual(datetime.fromisoformat(issue["at"]), self.start + timedelta(minutes=2, seconds=20))


    def submitted_payment(self, *, source="buy_now", user=None, minute=1, status="failed", buyer=None):
        from commerce.checkout_snapshots import snapshot_hash
        payment = self.payment(minute, status=status)
        reservation = payment.reservation
        reservation.source = source
        reservation.user = user
        reservation.guest_token = None if user else self.token
        reservation.save(update_fields=["source", "user", "guest_token"])
        snapshot = payment.checkout_snapshot
        snapshot.update(version=1, source=source, user_id=user.pk if user else None,
            owner_fingerprint=build_checkout_owner_fingerprint(user=user, guest_token=None if user else self.token),
            source_reference={"cart_id" if source == "cart" else "buy_now_session_id": self.cart.pk},
            buyer=buyer or {"buyer_type": "individual", "first_name": "Saved First", "last_name": "Saved Last",
                "phone": "555123456", "personal_number": "00000000001", "email": "saved@example.test"})
        snapshot["integrity_hash"] = snapshot_hash(snapshot)
        payment.save(update_fields=["checkout_snapshot"])
        payment.refresh_from_db()
        return payment

    def test_bank_only_expired_checkout_shows_saved_contact_and_personal_number(self):
        payment = self.submitted_payment()
        original = payment.checkout_snapshot
        self.assertFalse(CheckoutProgress.objects.exists())
        self.assertEqual(self.client.get(self.report).status_code, 401)
        self.enable_report()
        listing = self.client.get(self.report,
            {"start": self.start.date().isoformat(), "end": self.start.date().isoformat()}).data
        self.assertNotIn("555123456", str(listing))
        case = self.report_for_product()["detail"]["cases"][0]
        self.assertEqual(case["result"], "bank_issue")
        self.assertEqual({field["field"]: field["value"] for field in case["contact"]},
            {"phone": "555123456", "first_name": "Saved First", "last_name": "Saved Last"})
        fields = {field["field"]: field["value"] for field in case["form_snapshot"]["fields"]}
        self.assertEqual(fields["personal_number"], "00000000001")
        self.assertEqual(case["form_snapshot"]["at"], payment.created_at.isoformat())
        self.assertNotIn("PRIVATE-BANK", str(case))
        self.assertNotIn("PRIVATE-CARD", str(case))
        self.assertFalse(CheckoutProgress.objects.exists())
        payment.refresh_from_db()
        self.assertEqual(payment.checkout_snapshot, original)

    def test_bank_snapshot_works_for_guest_and_account_both_checkout_sources(self):
        from .checkout_report import _bank_support_snapshot
        user = get_user_model().objects.create_user(username="saved-checkout-owner")
        for source in ("cart", "buy_now"):
            for owner in (None, user):
                with self.subTest(source=source, account=bool(owner)):
                    payment = self.submitted_payment(source=source, user=owner)
                    fields = _bank_support_snapshot(payment)["fields"]
                    self.assertIn("00000000001", [field["value"] for field in fields])

    def test_bank_snapshot_is_bounded_allowlisted_and_keeps_company_identity_type(self):
        from .checkout_report import _bank_support_snapshot
        payment = self.submitted_payment(buyer={"buyer_type": "legal_entity", "company_name": "Saved Company",
            "company_identification_code": "123456789", "personal_number": "PRIVATE-INDIVIDUAL-ID",
            "first_name": "X"*600, "phone": {"unsafe": "PRIVATE-OBJECT"}, "card_number": "PRIVATE-CARD"})
        fields = {field["field"]: field for field in _bank_support_snapshot(payment)["fields"]}
        self.assertNotIn("personal_number", fields)
        self.assertNotIn("card_number", fields)
        self.assertNotIn("phone", fields)
        self.assertEqual(fields["company_identification_code"]["value"], "123456789")
        self.assertEqual(len(fields["first_name"]["value"]), 512)
        self.assertTrue(fields["first_name"]["truncated"])

    def test_bad_hash_identity_owner_source_or_missing_reservation_never_exposes_buyer(self):
        from copy import deepcopy
        from commerce.checkout_snapshots import snapshot_hash
        from .checkout_report import _bank_support_snapshot
        payment = self.submitted_payment()
        original = deepcopy(payment.checkout_snapshot)
        for change in ("hash", "owner", "source", "amount", "reference"):
            with self.subTest(change=change):
                snapshot = deepcopy(original)
                snapshot.pop("integrity_hash")
                if change == "owner": snapshot["owner_fingerprint"] = "a"*64
                if change == "source": snapshot["source"] = "cart"
                if change == "amount": snapshot["totals"]["total"] = "700.00"
                if change == "reference": snapshot["source_reference"] = {}
                snapshot["integrity_hash"] = snapshot_hash(snapshot)
                if change == "hash": snapshot["buyer"]["phone"] = "altered"
                payment.checkout_snapshot = snapshot
                self.assertIsNone(_bank_support_snapshot(payment))
        payment.checkout_snapshot = original
        payment.reservation_id = None
        self.assertIsNone(_bank_support_snapshot(payment))

    def test_deleted_account_is_not_reconstructed_from_retained_payment_snapshot(self):
        from accounts.services import delete_user_account
        from .checkout_report import _bank_support_snapshot
        user = get_user_model().objects.create_user(username="deleted-checkout-owner")
        payment = self.submitted_payment(user=user)
        self.assertIsNotNone(_bank_support_snapshot(payment))
        delete_user_account(user)
        payment.refresh_from_db()
        self.assertIsNone(_bank_support_snapshot(payment))

    def test_later_observed_contact_wins_and_clear_keeps_original_submission_as_previous(self):
        payment = self.submitted_payment(source="cart")
        self.observe("form_updated", operational_checkout=True,
            form_snapshot={"values": {"phone": ""}})
        CheckoutProgress.objects.update(created_at=payment.created_at+timedelta(minutes=1))
        self.enable_report()
        case = self.report_for_product()["detail"]["cases"][0]
        phone = next(field for field in case["contact"] if field["field"] == "phone")
        self.assertEqual(phone["value"], "555123456")
        self.assertTrue(phone["previous"])
        CheckoutProgress.objects.update(form_snapshot={"values": {"phone": "555000001"}})
        case = self.report_for_product()["detail"]["cases"][0]
        phone = next(field for field in case["contact"] if field["field"] == "phone")
        self.assertEqual(phone["value"], "555000001")
        self.assertFalse(phone["previous"])

    def test_success_completion_outside_report_window_cannot_revive_bank_only_contact(self):
        from .checkout_completion import close_checkout_support, snapshot_identity
        self.start -= timedelta(days=3)
        payment = self.submitted_payment()
        order = Order.objects.create(subtotal=60, total=69)
        completed_at = self.start+timedelta(days=3)
        close_checkout_support(snapshot_identity(payment.checkout_snapshot), order_id=order.pk,
            started_at=completed_at, completed_at=completed_at)
        self.enable_report()
        report = self.report_for_product()
        self.assertEqual(report["products"], [])
        self.assertIsNone(report["detail"])

    def test_new_attempt_after_completed_context_cutoff_retains_its_own_contact(self):
        from .checkout_completion import close_checkout_support, snapshot_identity
        first = self.submitted_payment(source="cart")
        order = Order.objects.create(subtotal=60, total=69)
        completed_at = self.start+timedelta(minutes=5)
        with patch("business.checkout_completion.timezone.now", return_value=completed_at):
            close_checkout_support(snapshot_identity(first.checkout_snapshot), order_id=order.pk,
                started_at=first.created_at, completed_at=completed_at)
        later = self.submitted_payment(source="cart", minute=10,
            buyer={"buyer_type": "individual", "phone": "555999999"})
        self.enable_report()
        cases = self.report_for_product()["detail"]["cases"]
        self.assertEqual(len(cases), 1)
        self.assertEqual(cases[0]["started_at"], later.created_at.isoformat())
        self.assertEqual(cases[0]["contact"][0]["value"], "555999999")

    def test_completion_never_merges_another_guest_who_selected_the_same_product(self):
        from .checkout_completion import close_checkout_support, snapshot_identity
        first = self.submitted_payment(source="cart")
        order = Order.objects.create(subtotal=60, total=69)
        close_checkout_support(snapshot_identity(first.checkout_snapshot), order_id=order.pk,
            started_at=first.created_at, completed_at=self.start+timedelta(minutes=5))
        self.token = uuid4()
        self.cart = Cart.objects.create(guest_token=self.token)
        self.submitted_payment(source="cart", minute=10,
            buyer={"buyer_type": "individual", "phone": "555999999"})
        self.enable_report()
        cases = self.report_for_product()["detail"]["cases"]
        self.assertEqual(len(cases), 1)
        self.assertEqual(cases[0]["contact"][0]["value"], "555999999")

    def test_paid_or_captured_payment_cannot_expose_bank_contact_even_without_support_cleanup(self):
        from .checkout_report import _bank_support_snapshot
        payment = self.submitted_payment()
        payment.status = "paid"
        self.assertIsNone(_bank_support_snapshot(payment))
        payment.status = "failed"
        payment.captured_at = timezone.now()
        self.assertIsNone(_bank_support_snapshot(payment))


class CheckoutOrderingTests(APITestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Ordering", slug="ordering")
        self.start = timezone.now().astimezone(TBILISI).replace(hour=23, minute=30, second=0, microsecond=0) - timedelta(days=3)
        self.sequence = 0

    def product(self, index):
        return Product.objects.create(category=self.category, name=f"Part {index}", slug=f"ordering-{index}",
                                      sku=f"ORDER-SUP-{index}", internal_sku=f"FD-ORDER-{index}", price=60)

    def observation(self, product, key, when, stage="opened", **fields):
        self.sequence += 1
        row = CheckoutProgress.objects.create(basket_key=key.ljust(64, "x"), event_key=str(self.sequence).zfill(64),
                    source="cart", stage=stage, items=[[product.pk, 1, "60.00"]], **fields)
        CheckoutProgress.objects.filter(pk=row.pk).update(created_at=when)
        return row

    def report(self, **options):
        from .checkout_report import build_checkout_report
        from .reports import ReportPeriod
        period = ReportPeriod(self.start.date(), self.start.date() + timedelta(days=1))
        return build_checkout_report(period, {"q": "", "result": "all", "page": 1, "case_page": 1, **options})

    def test_case_order_is_last_activity_before_pagination_and_timeline_stays_chronological(self):
        product = self.product(1)
        for index in range(21):
            self.observation(product, f"case-{index}", self.start + timedelta(minutes=index))
        latest = self.start + timedelta(minutes=31, seconds=1)
        self.observation(product, "case-0", latest, "form_invalid")
        report = self.report(product_id=product.pk)
        cases = report["detail"]["cases"]
        self.assertEqual(report["detail"]["pages"], 2)
        self.assertEqual(datetime.fromisoformat(cases[0]["started_at"]), self.start)
        self.assertEqual(datetime.fromisoformat(cases[0]["last_activity_at"]), latest)
        self.assertEqual([datetime.fromisoformat(step["at"]) for step in cases[0]["steps"]],
                         [self.start, latest])
        second = self.report(product_id=product.pk, case_page=2)["detail"]["cases"]
        self.assertEqual(len(second), 1)
        self.assertEqual(datetime.fromisoformat(second[0]["started_at"]), self.start + timedelta(minutes=1))

    def test_products_order_by_latest_matching_activity_before_pagination_and_not_counts(self):
        products = [self.product(index) for index in range(21)]
        for index, product in enumerate(products):
            self.observation(product, f"product-{index}", self.start + timedelta(minutes=index))
        self.observation(products[1], "extra-count", self.start)
        latest = self.start + timedelta(hours=23, minutes=59, seconds=59)
        self.observation(products[0], "product-0", latest, "form_invalid")
        report = self.report()
        self.assertEqual(report["pages"], 2)
        self.assertEqual(report["products"][0]["id"], products[0].pk)
        self.assertEqual(datetime.fromisoformat(report["products"][0]["last_activity_at"]), latest)
        self.assertEqual(report["products"][1]["id"], products[-1].pk)
        self.assertEqual(self.report(page=2)["products"][0]["id"], products[1].pk)
        # Payment result changes use their recorded update time, not creation.
        newer = self.start + timedelta(days=1, hours=1)
        from .checkout_report import CheckoutCase, _last_activity
        from types import SimpleNamespace
        case = CheckoutCase(self.start, "cart", [], attempts=[SimpleNamespace(
            order_id=None, created_at=self.start, captured_at=None, updated_at=newer)])
        self.assertEqual(_last_activity(case), newer)

    def test_filtered_cases_ignore_newer_other_outcomes_and_success_uses_completion_time(self):
        product = self.product(1)
        self.observation(product, "before", self.start, "form_invalid")
        completion = self.start + timedelta(hours=3)
        self.observation(product, "completed", self.start + timedelta(minutes=1), "form_invalid")
        self.observation(product, "completed", self.start + timedelta(minutes=2), "completed", completed_at=completion)
        report = self.report(product_id=product.pk)
        self.assertEqual(report["products"][0]["started"], 1)
        self.assertEqual(len(report["detail"]["cases"]), 1)
        self.assertEqual(datetime.fromisoformat(report["detail"]["cases"][0]["last_activity_at"]), self.start)
        self.assertEqual(report["products"][0]["counts"]["paid_later"], 0)
        filtered = self.report(product_id=product.pk, result="before_bank")
        self.assertEqual(datetime.fromisoformat(filtered["products"][0]["last_activity_at"]), self.start)
        self.assertEqual(len(filtered["detail"]["cases"]), 1)


class CheckoutDeviceTests(SimpleTestCase):
    def test_device_hints_cover_phones_tablets_computers_and_unknown_agents(self):
        for agent, expected in (
            ("Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) Mobile/15 Safari/604", "mobile"),
            ("Mozilla/5.0 (Linux; Android 15; Pixel 9) Chrome/130 Mobile Safari/537", "mobile"),
            ("Mozilla/5.0 (Windows Phone 10.0; Android 6.0) Mobile", "mobile"),
            ("Mozilla/5.0 (iPad; CPU OS 17_0 like Mac OS X) Mobile/15", "tablet"),
            ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15) Mobile/15", "tablet"),
            ("Mozilla/5.0 (Linux; Android 14; SM-X610) Chrome/130 Safari/537", "tablet"),
            ("Mozilla/5.0 (Linux) Silk/80", "tablet"),
            ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/130", "desktop"),
            ("Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) Safari/605", "desktop"),
            ("Mozilla/5.0 (X11; Linux x86_64) Firefox/130", "desktop"),
            ("Mozilla/5.0 (X11; CrOS x86_64) Chrome/130", "desktop"),
            ("Googlebot (Linux; Android 6.0) Mobile", "unknown"),
            ("Mozilla/5.0 (Windows NT 10.0) HeadlessChrome/130", "unknown"),
            ("Mozilla/5.0 (Linux; Android TV 12) Chrome/130", "unknown"),
            ("PRIVATE-UNKNOWN", "unknown"), ("", "unknown"),
        ):
            with self.subTest(agent=agent):
                request = RequestFactory().get("/", HTTP_USER_AGENT=agent)
                self.assertEqual(checkout_device_type(request), expected)
