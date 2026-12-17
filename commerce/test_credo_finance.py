from datetime import date, timedelta
from decimal import Decimal
from io import BytesIO
from unittest.mock import patch
from uuid import uuid4
from zipfile import ZipFile
from xml.etree import ElementTree as ET

from django.contrib.auth.models import Permission
from django.core.exceptions import PermissionDenied, ValidationError
from django.test import override_settings, RequestFactory
from django.http import HttpResponse
from django.contrib.auth.models import AnonymousUser
from django.urls import reverse
from django.utils import timezone

from .accounting_calculations import calculate_product_line
from .accounting_export import export_response
from .accounting_ledger import build_ledger
from .accounting_reports import ReportPeriod, build_cash_report
from .credo_checkout import apply_credo_observation, prepare_buy_now_credo_application
from .credo_finance import confirm_credo_statement, expected_credo_amounts, is_credo_purchase_eligible, TBILISI
from .models import BuyNowSession, CredoApplication, CredoStatementSettlement, Order, OrderItem, PaymentTransaction
from .serializers import PublicOrderSummarySerializer
from .test_credo_checkout import CredoCheckoutFixture


@override_settings(STORAGES={"default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
                            "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"}})
class CredoFinanceTests(CredoCheckoutFixture):
    def setUp(self):
        super().setUp()
        patch("common.management.commands.process_outbound_tasks.send_meta_purchase_event", self.purchase_event).start()
        patch("requests.post", side_effect=AssertionError("No real marketing or bank requests")).start()
        self.user.is_staff = True; self.user.save(update_fields=["is_staff"])
        self.user.user_permissions.add(Permission.objects.get(codename="add_credostatementsettlement", content_type__app_label="commerce"))
        self.application = self.prepare().application
        today = timezone.localdate(timezone=TBILISI)
        self.period = ReportPeriod(today-timedelta(days=1), today+timedelta(days=1))
        self.statement_data = dict(application_id=self.application.pk, fee_amount="4.77", net_amount="154.23",
            received_on=today, statement_reference="statement-line-test", actor=self.user, confirmed=True)

    def complete(self):
        self.application = apply_credo_observation(self.application.pk, 12)
        self.application = apply_credo_observation(self.application.pk, 5)
        return self.application

    def settle(self, **overrides):
        return confirm_credo_statement(**{**self.statement_data, **overrides})

    def test_customer_total_and_bank_basket_unchanged_for_both_offers(self):
        amounts = expected_credo_amounts(self.application)
        self.assertEqual(amounts, {"gross": Decimal("159.00"), "fee": Decimal("4.77"), "net": Decimal("154.23")})
        financing = self.application.checkout_snapshot["financing"]
        self.assertEqual(financing["fee_payer"], "merchant")
        self.assertEqual(financing["customer_surcharge"], "0.00")
        self.complete()
        self.assertEqual(self.application.order.total, Decimal("159.00"))
        self.assertEqual(self.application.order.subtotal, Decimal("150.00"))
        self.assertEqual(self.application.order.delivery_price, Decimal("9.00"))

    def test_completed_status_is_not_cash_receipt_or_paid_order(self):
        self.complete()
        self.assertEqual(self.application.order.payment_status, "pending")
        self.assertFalse(PaymentTransaction.objects.exists())
        self.assertFalse(CredoStatementSettlement.objects.exists())
        self.assertEqual(build_cash_report(self.period)["events"], [])
        report = build_ledger(self.period, "paid")
        self.assertEqual(report["rows"], [])
        row = report["credo_financing"]["rows"][0]
        self.assertTrue(row["bank_completed"])
        self.assertIsNone(row["actual_fee"])
        self.assertIsNone(row["actual_net"])

    def test_receipt_confirmation_is_idempotent_and_records_gross_fee_net_once(self):
        self.complete()
        first, repeated = self.settle(), self.settle()
        self.assertEqual(first.pk, repeated.pk)
        self.assertEqual(PaymentTransaction.objects.count(), 1)
        self.assertEqual(first.payment.amount, Decimal("159.00"))
        self.assertEqual(first.fee_amount+first.net_amount, first.gross_amount)
        self.application.order.refresh_from_db()
        self.assertEqual(self.application.order.payment_status, "paid")
        self.assertEqual(first.payment.captured_at.astimezone(TBILISI).date(), first.received_on)
        self.assertEqual(first.payment.provider_reference["date_precision"], "date")
        with self.assertRaises(ValidationError): self.settle(statement_reference="different")

    def test_cash_report_counts_actual_net_and_exposes_fee_separately(self):
        self.complete(); self.settle()
        report = build_cash_report(self.period)
        totals = report["currencies"]["GEL"]
        self.assertEqual(totals["received"], Decimal("154.23"))
        self.assertEqual(totals["gross_received"], Decimal("159.00"))
        self.assertEqual(totals["merchant_fee"], Decimal("4.77"))
        self.assertEqual(report["events"][0]["date_precision"], "date")

    def test_ledger_subtracts_fee_once_without_changing_product_revenue_or_purchase_cost(self):
        self.complete(); self.settle()
        report = build_ledger(self.period, "paid")
        row = report["rows"][0]
        self.assertEqual(row[8], Decimal("150.00"))
        self.assertEqual(row[7], Decimal("40.00"))
        self.assertEqual(row[14], Decimal("159.00"))
        self.assertEqual(row[23:25], [Decimal("4.77"), Decimal("154.23")])
        self.assertEqual(row[25], row[10]-Decimal("4.77"))
        self.assertEqual(report["totals"][23:25], row[23:25])
        filtered = build_ledger(self.period, "paid", sku="FD-10")
        self.assertIsNone(filtered["rows"][0][23])
        self.assertIsNone(filtered["totals"][25])

    def test_permission_explicit_confirmation_and_balancing_are_required(self):
        self.complete()
        for invalid in (dict(confirmed=False), dict(fee_amount="3.00"), dict(net_amount="0.00"),
                        dict(received_on=date.max), dict(statement_reference=""), dict(fee_amount=2.07)):
            with self.subTest(invalid=invalid), self.assertRaises(ValidationError): self.settle(**invalid)
        with self.assertRaises(PermissionDenied): self.settle(actor=None)
        self.assertFalse(PaymentTransaction.objects.exists())

    def test_only_funded_real_unambiguous_orders_can_confirm_cash(self):
        self.application = apply_credo_observation(self.application.pk, 12)
        with self.assertRaises(ValidationError): self.settle()
        self.complete()
        for values in ({"is_test": True}, {"needs_review": True}):
            CredoApplication.objects.filter(pk=self.application.pk).update(**values)
            with self.assertRaises(ValidationError): self.settle()
            CredoApplication.objects.filter(pk=self.application.pk).update(is_test=False, needs_review=False)
        self.assertFalse(PaymentTransaction.objects.exists())

    def test_actual_fee_can_differ_from_forecast_but_still_reconcile_to_full_total(self):
        self.complete()
        settlement = self.settle(fee_amount="4.76", net_amount="154.24")
        self.assertEqual(settlement.fee_amount, Decimal("4.76"))
        self.assertEqual(expected_credo_amounts(self.application)["fee"], Decimal("4.77"))

    def test_confirmed_allocations_are_immutable_and_protected_from_bulk_edits(self):
        self.complete(); settlement = self.settle()
        for action in (lambda: settlement.save(), lambda: settlement.delete(),
                       lambda: CredoStatementSettlement.objects.filter(pk=settlement.pk).update(net_amount="1.00"),
                       lambda: CredoStatementSettlement.objects.all().delete()):
            with self.assertRaises(ValidationError): action()

    def test_marketing_can_follow_signature_while_cash_still_requires_funding(self):
        application = apply_credo_observation(self.application.pk, 12)
        self.assertFalse(is_credo_purchase_eligible(application.order))
        self.assertTrue(PublicOrderSummarySerializer(application.order).data["purchase_eligible"])
        application = apply_credo_observation(application.pk, 5)
        self.assertTrue(is_credo_purchase_eligible(application.order))
        self.assertTrue(PublicOrderSummarySerializer(application.order).data["purchase_eligible"])
        CredoApplication.objects.filter(pk=application.pk).update(is_test=True)
        self.assertFalse(is_credo_purchase_eligible(application.order))
        self.assertFalse(PublicOrderSummarySerializer(application.order).data["purchase_eligible"])

    @override_settings(META_CAPI_ENABLED=True, META_PIXEL_ID="test-pixel", META_CAPI_ACCESS_TOKEN="fake-for-tests")
    def test_consented_purchase_is_queued_after_completion_once_with_original_gross_value(self):
        application = apply_credo_observation(self.application.pk, 12)
        Order.objects.filter(pk=application.order_id).update(marketing_consent=True)
        # Other post-commit bookkeeping (checkout support cleanup) is independent
        # of the one-time marketing event under test.
        with self.captureOnCommitCallbacks(execute=True):
            apply_credo_observation(application.pk, 5)
        self.purchase_event.assert_called_once()
        self.assertEqual(self.purchase_event.call_args.kwargs["order"].total, Decimal("159.00"))
        with self.captureOnCommitCallbacks(execute=True):
            apply_credo_observation(application.pk, 5)
        self.purchase_event.assert_called_once()

    def test_excel_has_numeric_expected_and_actual_columns_without_inventing_unknown_zeroes(self):
        self.complete()
        report = build_ledger(self.period, "paid")
        data = export_response(report).content
        ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        with ZipFile(BytesIO(data)) as archive:
            book = ET.fromstring(archive.read("xl/workbook.xml"))
            sheets = book.findall("s:sheets/s:sheet", ns)
            index = next(i+1 for i, sheet in enumerate(sheets) if sheet.attrib["name"] == "კრედოს დაფინანსება")
            sheet = ET.fromstring(archive.read(f"xl/worksheets/sheet{index}.xml"))
            values = {cell.attrib["r"]: cell.find("s:v", ns) for cell in sheet.findall(".//s:c", ns)}
            self.assertEqual(values["D8"].text, "159.00")
            self.assertEqual(values["E8"].text, "4.77")
            self.assertIsNone(values.get("H8"))

    def test_admin_statement_get_is_read_only_and_post_requires_permission_and_confirmation(self):
        self.complete()
        self.user.user_permissions.add(Permission.objects.get(codename="view_credoapplication", content_type__app_label="commerce"))
        self.client.force_login(self.user)
        url = reverse("admin:commerce_credoapplication_statement", args=[self.application.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(CredoStatementSettlement.objects.exists())
        data = {key: value for key, value in self.statement_data.items() if key not in {"application_id", "actor"}}
        self.assertEqual(self.client.post(url, {**data, "confirmed": ""}).status_code, 200)
        self.assertFalse(CredoStatementSettlement.objects.exists())
        self.assertEqual(self.client.post(url, data).status_code, 302)
        self.assertEqual(CredoStatementSettlement.objects.count(), 1)

    @override_settings(ORDER_RECEIPTS_ENABLED=True)
    def test_credos_scoped_signed_cookie_grants_only_its_confirmed_receipt(self):
        from .credo_access import credo_access_cookie_name, ACCESS_MAX_AGE
        from .receipts import get_or_create_order_receipt, authorize_receipt_request, has_order_receipt_access, ReceiptAccessError, ReceiptUnavailableError
        self.complete()
        request = RequestFactory().get("/")
        request.user = AnonymousUser()
        response = HttpResponse()
        name = credo_access_cookie_name(self.application.public_token)
        response.set_signed_cookie(name, str(self.application.public_token), salt="credo-application", max_age=ACCESS_MAX_AGE)
        request.COOKIES[name] = response.cookies[name].value
        self.assertFalse(has_order_receipt_access(self.application.order, request))
        with self.assertRaises(ReceiptUnavailableError): get_or_create_order_receipt(self.application.order)
        self.settle()
        self.application.order.refresh_from_db()
        self.assertTrue(has_order_receipt_access(self.application.order, request))
        receipt = get_or_create_order_receipt(self.application.order)
        authorize_receipt_request(request, receipt)
        self.assertEqual(receipt.document_snapshot["payment"]["method"], "credo")
        self.assertEqual(receipt.document_snapshot["payment"]["amount"], "159.00")
        request.COOKIES[name] = str(self.application.public_token)
        with self.assertRaises(ReceiptAccessError): authorize_receipt_request(request, receipt)

    def test_accountant_can_read_expected_financing_without_a_paid_cash_row(self):
        self.complete()
        self.user.user_permissions.add(Permission.objects.get(codename="view_accounting_report", content_type__app_label="commerce"))
        self.client.force_login(self.user)
        response = self.client.get(reverse("accounting-report"), {"start": self.period.start.isoformat(), "end": self.period.end.isoformat()})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "154.23")
        self.assertContains(response, "მოსალოდნელი")
        self.assertFalse(PaymentTransaction.objects.exists())

    def signed_waybill(self, source="cart"):
        if source == "buy_now":
            session = BuyNowSession.objects.create(guest_token=uuid4(), product=self.product,
                                                   quantity=2, unit_price_snapshot="150.00")
            self.application = prepare_buy_now_credo_application(session=session, user=None, validated_data=self.data,
                terms_acceptance=self.terms, idempotency_key=uuid4(), requested_offer="installment",
                merchant_id="999999999999", reservation_ttl_seconds=1200).application
        self.application = apply_credo_observation(self.application.pk, 12)
        Order.objects.filter(pk=self.application.order_id).update(first_name="ანა <მყიდველი>", last_name="ტესტი",
            personal_number="00000000001", phone="555000001", city="თბილისი", address_line='=HYPERLINK("address")')
        self.user.user_permissions.add(Permission.objects.get(codename="view_accounting_report", content_type__app_label="commerce"))
        self.client.force_login(self.user)
        return self.application.order

    def waybill_get(self, **params):
        return self.client.get(reverse("accounting-report"), {
            "start": self.period.start.isoformat(), "end": self.period.end.isoformat(), **params})

    def sheet(self, data, name):
        ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        with ZipFile(BytesIO(data)) as archive:
            book = ET.fromstring(archive.read("xl/workbook.xml"))
            sheet_id = next(sheet.get("sheetId") for sheet in book.findall("s:sheets/s:sheet", ns) if sheet.get("name") == name)
            sheet = ET.fromstring(archive.read(f"xl/worksheets/sheet{sheet_id}.xml"))
        return sheet, ns

    def test_signed_cart_order_shows_waybill_before_bank_completion_or_cash_confirmation(self):
        order = self.signed_waybill()
        # Current catalog/account profile is not the source of historical data.
        type(self.product).objects.filter(pk=self.product.pk).update(name="CHANGED-CATALOG-NAME", price="999.00")
        before = list(Order.objects.values())
        page = self.waybill_get()
        self.assertEqual(page.status_code, 200)
        for value in ("ანა &lt;მყიდველი&gt;", "ტესტი", "00000000001", "555000001", "თბილისი",
                      "FD-10-0001", "საცდელი ავტონაწილი", "150.00", "159.00", "9.00", "ჩარიცხვა ჯერ დაუდასტურებელია"):
            self.assertContains(page, value)
        self.assertNotContains(page, "ანა <მყიდველი>")
        self.assertNotContains(page, "CHANGED-CATALOG-NAME")
        self.assertEqual(page.context["rows"], [])
        self.assertEqual(len(page.context["order_cards"]), 1)
        self.assertEqual(page.context["pending_credo_count"], 1)
        self.assertEqual(page.context["totals"][14], "0.00")
        details = page.context["credo_financing"]["rows"][0]["order_details"]
        self.assertEqual(details["items"][0]["unit_price"], Decimal("150.00"))
        self.assertEqual(details["total"], order.total)
        self.assertEqual(before, list(Order.objects.values()))
        self.assertFalse(PaymentTransaction.objects.exists())
        self.assertFalse(CredoStatementSettlement.objects.exists())
        self.assertIn("no-store", page["Cache-Control"])

    def test_buy_now_waybill_exports_numeric_quantity_amounts_and_text_identity_before_settlement(self):
        self.signed_waybill("buy_now")
        response = self.waybill_get(export="xlsx")
        self.assertEqual(response.status_code, 200)
        sheet, ns = self.sheet(response.content, "კრედოს შეკვეთები")
        self.assertIn("კრედოს 1 შეკვეთა", sheet.find('.//s:c[@r="A2"]/s:is/s:t', ns).text)
        headers = [c.find("s:is/s:t", ns).text for c in sheet.findall('.//s:row[@r="7"]/s:c', ns)]
        cells = sheet.findall('.//s:row[@r="8"]/s:c', ns)
        text = lambda header: cells[headers.index(header)].find("s:is/s:t", ns).text
        number = lambda header: cells[headers.index(header)].find("s:v", ns).text
        self.assertEqual(text("ფიზიკური პირის პირადი ნომერი"), "00000000001")
        self.assertEqual(text("მიწოდების მისამართი"), 'თბილისი, =HYPERLINK("address")')
        self.assertEqual(text("SKU"), "FD-10-0001")
        for header, value in (("რაოდენობა", "2"), ("ერთეულის ფასი ₾", "150.00"),
                              ("პროდუქტის ჯამი ₾", "300.00"), ("მიწოდების თანხა ₾", "9.00"),
                              ("შეკვეთის სრული თანხა ₾", "309.00")):
            self.assertEqual(number(header), value)
        self.assertFalse(sheet.findall(".//s:f", ns))
        buyers, ns = self.sheet(response.content, "მყიდველები")
        self.assertEqual(buyers.find('.//s:c[@r="G8"]/s:is/s:t', ns).text, "00000000001")
        self.assertEqual(len(buyers.findall('.//s:row[@r="8"]', ns)), 1)
        self.assertFalse(PaymentTransaction.objects.exists())

    def test_search_keeps_full_order_contents_and_order_amounts_once_in_waybill_export(self):
        order = self.signed_waybill()
        OrderItem.objects.create(order=order, product_name="უფასო კომპლექტი", sku="SUP-FREE", internal_sku="FD-FREE",
                                 quantity=3, unit_price=0, line_total=0)
        page = self.waybill_get(sku="FD-FREE")
        self.assertContains(page, "FD-10-0001")
        self.assertContains(page, "FD-FREE")
        details = page.context["credo_financing"]["rows"][0]["order_details"]
        self.assertEqual(len(details["items"]), 2)
        sheet, ns = self.sheet(self.waybill_get(sku="FD-FREE", export="xlsx").content, "კრედოს შეკვეთები")
        totals = [node.text for node in sheet.findall('.//s:c[@r="Q8"]/s:v', ns)]
        self.assertEqual(totals, ["159.00"])
        self.assertIsNone(sheet.find('.//s:c[@r="Q9"]/s:v', ns))
        self.assertEqual(len(sheet.findall('.//s:row', ns)), 9)

    def test_company_details_replace_personal_id_and_settled_buyer_is_not_duplicated(self):
        order = self.signed_waybill()
        Order.objects.filter(pk=order.pk).update(buyer_type="legal_entity", company_name="სატესტო კომპანია",
                                                company_identification_code="012345678")
        self.complete(); self.settle()
        page = self.waybill_get()
        self.assertContains(page, "სატესტო კომპანია")
        self.assertContains(page, "012345678")
        self.assertNotContains(page, "00000000001")
        self.assertContains(page, "კრედო · ჩარიცხვა დადასტურებულია", count=1)
        self.assertNotContains(page, "კრედო — მოსალოდნელი და დადასტურებული თანხები")
        self.assertEqual(len(page.context["order_cards"]), 1)
        self.assertEqual(page.context["pending_credo_count"], 0)
        self.assertEqual(page.context["totals"][14], "159.00")
        workbook = self.waybill_get(export="xlsx").content
        sales, ns = self.sheet(workbook, "წარმატებული")
        statuses = [cell.text for cell in sales.findall('.//s:row[@r="8"]/s:c/s:is/s:t', ns)]
        self.assertIn("გადახდილი · კრედოს ჩარიცხვა დადასტურებულია", statuses)
        buyers, ns = self.sheet(workbook, "მყიდველები")
        self.assertEqual(len(buyers.findall('.//s:row', ns)), 8)
        self.assertEqual(buyers.find('.//s:c[@r="D8"]/s:is/s:t', ns).text, "012345678")
        self.assertIsNone(buyers.find('.//s:c[@r="G8"]/s:is/s:t', ns))
