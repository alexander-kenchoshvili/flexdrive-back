from datetime import date, timedelta
from decimal import Decimal
from unittest.mock import Mock, patch

from django.contrib.auth import get_user_model
from django.core.cache import cache, caches
from django.test import SimpleTestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APITestCase

from .bog_statements import STATEMENTS, TODAY_ACTIVITIES, TOKEN_URL
from .cash_flow import cash_flow_report
from .reports import ReportPeriod, TBILISI


ACCOUNT = "GE00BG" + "0" * 16
OTHER = "GE00CD" + "1" * 16
SUPPLIER = "GE00TB" + "2" * 16
PERIOD = ReportPeriod(date(2024, 1, 1), date(2024, 1, 31))
CONFIG = dict(
    BUSINESS_BOG_ENABLED=True, BUSINESS_BOG_CLIENT_ID="local-id",
    BUSINESS_BOG_CLIENT_SECRET="private-fixture", BUSINESS_BOG_VIEWER_IDS=["42"],
    BUSINESS_BOG_ACCOUNTS={"GEL": [ACCOUNT], "USD": [ACCOUNT], "EUR": []},
    BUSINESS_BOG_OWN_ACCOUNTS=[OTHER], BUSINESS_BOG_SUPPLIER_ACCOUNTS=[SUPPLIER],
)


def entry(pk, amount, memo, partner="", day=None):
    return {
        "entryId": pk, "entryAccountNumber": ACCOUNT, "entryDate": f"{day or PERIOD.end}T12:00:00+04:00",
        "entryAmountDebit": -amount if amount < 0 else None, "entryAmountCredit": amount if amount > 0 else 0,
        "entryComment": memo, "senderDetails" if amount > 0 else "beneficiaryDetails":
            {"accountNumber": partner, "name": "PRIVATE PERSON", "inn": "PRIVATE TAX ID"},
    }


def responses(rows, period=PERIOD, currency="GEL"):
    credits = sum(row["entryAmountCredit"] for row in rows)
    debits = sum(row["entryAmountDebit"] or 0 for row in rows)
    summary = {"accountNumber": ACCOUNT, "currency": currency, "periodStartDate": str(period.start),
               "periodEndDate": str(period.end), "inAmount": 1000, "outAmount": 1000 + credits - debits,
               "creditSum": credits, "debitSum": debits}
    pages = [{"id": 73, "totalCount": len(rows), "count": len(rows[i:i + 1000]), "records": rows[i:i + 1000]}
             for i in range(0, max(1, len(rows)), 1000)]
    return [{"access_token": "PRIVATE TOKEN"}, {"globalSummary": summary}, *pages]


@override_settings(**CONFIG, CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache",
                                                 "LOCATION": "test-cash-flow"}})
class CashFlowTests(SimpleTestCase):
    def setUp(self):
        cache.clear()
        transport = patch("business.bog_statements.requests.Session")
        self.request = transport.start().return_value.__enter__.return_value.request
        self.addCleanup(transport.stop)

    def load(self, data, period=PERIOD, currency="GEL"):
        self.request.side_effect = [Mock(status_code=200, json=Mock(return_value=body)) for body in data]
        return cash_flow_report(period, currency, 42)

    def test_reconciles_only_booked_cash_and_returns_safe_labels(self):
        rows = [entry(1, 525, "PRIVATE", OTHER), entry(2, 150, "PRIVATE", "another"),
                entry(3, -100, "PRIVATE", SUPPLIER), entry(4, -10, "ბარათის მომსახურება"),
                entry(5, Decimal("47.04"), "FD-abcd1234-1234-abc საკომისიო 0.96"),
                entry(6, -5, "DIGITALOCEAN"), entry(7, -10, "PRIVATE"),
                entry(8, -50, "ხელფასი"), entry(9, -4, "საშემოსავლო")]
        report = self.load(responses(rows))
        self.assertEqual(report["opening"], "1000.00")
        self.assertEqual(report["incoming"]["total"], "722.04")
        self.assertEqual(report["outgoing"]["total"], "179.00")
        self.assertEqual(report["closing"], "1543.04")
        self.assertEqual([g["label"] for g in report["incoming"]["groups"]],
                         ["შიდა გადარიცხვები", "პირდაპირი ჩარიცხვები", "საიტიდან ჩარიცხვები"])
        self.assertEqual(report["outgoing"]["groups"][0]["total"], "100.00")
        for label in ("საქონლის შესყიდვა", "ბარათის მომსახურება", "სხვა გასავალი", "DigitalOcean", "საშემოსავლო", "ხელფასები"):
            self.assertIn(label, str(report))
        for private in (ACCOUNT, OTHER, SUPPLIER, "PRIVATE", "abcd1234", "private-fixture"):
            self.assertNotIn(private, str(report))
        self.assertEqual([call.args for call in self.request.call_args_list], [
            ("POST", TOKEN_URL),
            ("GET", f"{STATEMENTS}/summary/{ACCOUNT}/GEL/2024-01-01/2024-01-31"),
            ("GET", f"{STATEMENTS}/{ACCOUNT}/GEL/2024-01-01/2024-01-31"),
        ])
        self.assertTrue(all(not call.kwargs["allow_redirects"] for call in self.request.call_args_list))
        self.assertEqual(cash_flow_report(PERIOD, "GEL", 42), report)
        self.assertEqual(cash_flow_report(PERIOD, "GEL", 43), {"status": "restricted"})
        self.assertEqual(self.request.call_count, 3)

    def test_adjacent_months_and_last_30_days_use_one_bank_window(self):
        today = timezone.localdate(timezone=TBILISI)
        first = today.replace(day=1)
        last = first - timedelta(days=1)
        window = ReportPeriod(last.replace(day=1), today)
        data = responses([entry(1, 60, "", day=last), entry(2, -10, "", day=first)], window)
        current = self.load(data, ReportPeriod(first, today))
        previous = cash_flow_report(ReportPeriod(window.start, last), "GEL", 42)
        self.assertEqual(current["opening"], previous["closing"])
        self.assertEqual(current["closing"], "1050.00")
        self.assertEqual(previous["outgoing"]["total"], "0.00")
        self.assertEqual(self.request.call_count, 3)

    def current_feed(self):
        today = timezone.localdate(timezone=TBILISI)
        yesterday = today - timedelta(days=1)
        first = (today.replace(day=1) - timedelta(days=1)).replace(day=1)
        previous = entry(1, 72, "", OTHER, yesterday)
        previous["entryAccountNumber"] = OTHER + "GEL"
        previous["beneficiaryDetails"] = {"accountNumber": ACCOUNT}
        data = responses([previous], ReportPeriod(first, yesterday))
        data[1]["globalSummary"]["accountNumber"] = ACCOUNT + "GEL (123456789)"
        owner = {"accountNumber": ACCOUNT, "inn": "999999999"}
        data.append([
            {"id": 1, "postDate": str(today), "credit": 525, "debit": 0,
             "sender": {"accountNumber": "other-bank", "inn": "999999999"}, "beneficiary": owner},
            {"id": 2, "postDate": str(today), "credit": 0, "debit": 10,
             "entryType": "COM", "sender": owner, "beneficiary": {}},
            {"id": 3, "postDate": str(today), "credit": 0, "debit": 50,
             "nomination": "ხელფასი", "sender": owner, "beneficiary": {"inn": "888888888"}},
        ])
        return ReportPeriod(today, today), data

    def test_current_activity_extends_only_a_reconciled_prior_day(self):
        period, data = self.current_feed()
        result = self.load(data, period)
        self.assertEqual(result["opening"], "1072.00")
        self.assertEqual(result["closing"], "1537.00")
        self.assertEqual(result["incoming"]["groups"][0]["label"], "შიდა გადარიცხვები")
        self.assertEqual(result["outgoing"]["groups"][0]["label"], "ხელფასები")
        self.assertEqual(result["outgoing"]["groups"][1]["label"], "საბანკო მომსახურება")
        self.assertNotIn("999999999", str(result))
        self.assertEqual(self.request.call_args.args, ("GET", f"{TODAY_ACTIVITIES}/{ACCOUNT}/GEL"))
        self.assertEqual(self.request.call_count, 4)

    def test_current_activity_rejects_wrong_account_duplicates_gaps_and_overlap(self):
        for case in ("account", "duplicate", "wrong_day", "gap", "overlap", "wrong_header", "wrong_recipient"):
            with self.subTest(case=case):
                cache.clear()
                period, data = self.current_feed()
                summary, row, today = data[1]["globalSummary"], data[2]["records"][0], data[3]
                if case == "account":
                    today[0]["beneficiary"] = {"accountNumber": OTHER}
                elif case == "duplicate":
                    today.append(today[0])
                elif case == "wrong_day":
                    today[0]["postDate"] = summary["periodEndDate"]
                elif case == "gap":
                    summary["periodEndDate"] = str(period.end - timedelta(days=2))
                elif case == "overlap":
                    row["entryDate"] = str(period.end)
                elif case == "wrong_header":
                    summary["accountNumber"] = OTHER + "GEL (123456789)"
                else:
                    row["beneficiaryDetails"]["accountNumber"] = OTHER
                self.assertEqual(self.load(data, period)["status"], "unavailable")

    def test_pagination_and_distinct_currency(self):
        data = responses([entry(i + 1, 1, "") for i in range(1001)])
        self.assertEqual(self.load(data)["incoming"]["total"], "1001.00")
        self.assertEqual(self.request.call_args.args[1], f"{STATEMENTS}/{ACCOUNT}/GEL/73/2")
        other = self.load(responses([], currency="USD"), currency="USD")
        self.assertEqual(other["currency"], "USD")
        self.assertEqual(other["closing"], "1000.00")
        self.assertEqual(other["incoming"]["groups"], [])

    def test_two_company_accounts_keep_internal_transfers_separate(self):
        second = "GE00BG" + "1" * 16
        first_data = responses([entry(1, -100, "", second)])
        second_data = responses([entry(2, 100, "", ACCOUNT), entry(3, -11, "RENDER.COM")])
        second_data[1]["globalSummary"]["accountNumber"] = second
        for row in second_data[2]["records"]:
            row["entryAccountNumber"] = second + "GEL"
        with self.settings(BUSINESS_BOG_ACCOUNTS={"GEL": [ACCOUNT, second]}):
            report = self.load(first_data + second_data[1:])
        self.assertEqual(report["opening"], "2000.00")
        self.assertEqual(report["closing"], "1989.00")
        for direction in ("incoming", "outgoing"):
            self.assertEqual(report[direction]["groups"][0]["label"], "შიდა გადარიცხვები")
        self.assertEqual(report["outgoing"]["groups"][1]["label"], "სერვერი და ჰოსტინგი")

    def test_another_period_during_cooldown_never_reuses_wrong_totals(self):
        self.load(responses([entry(1, 200, "")]))
        report = cash_flow_report(ReportPeriod(date(2023, 1, 1), date(2023, 1, 31)), "GEL", 42)
        self.assertEqual(report["status"], "busy")
        self.assertNotIn("closing", report)
        self.assertEqual(self.request.call_count, 3)

    def test_inconsistent_data_never_appears_as_a_balance(self):
        for bad_row in ({"entryId": 1}, {"entryAccountNumber": OTHER}, {"entryDate": "2023-12-31"},
                        {"entryAmountDebit": 1}, {"entryAmountCredit": 42}, {"entryAmountCredit": "0.001"}):
            cache.clear()
            data = responses([entry(1, 1, ""), entry(2, 1, "")])
            data[2]["records"][1].update(bad_row)
            result = self.load(data)
            self.assertEqual(result["status"], "unavailable")
            self.assertNotIn("closing", result)
        cache.clear()
        data = responses([])
        data[1]["globalSummary"]["outAmount"] = 1234
        self.assertEqual(self.load(data)["status"], "unavailable")

    def test_missing_permission_rate_limit_and_failures(self):
        with self.settings(BUSINESS_BOG_ENABLED=False):
            self.assertEqual(cash_flow_report(PERIOD, "GEL", 42)["status"], "disconnected")
        self.assertEqual(cash_flow_report(PERIOD, "EUR", 42)["status"], "disconnected")
        self.request.assert_not_called()
        for code in (429, 302, 500):
            cache.clear()
            self.request.return_value = Mock(status_code=code)
            result = cash_flow_report(PERIOD, "GEL", 42)
            self.assertEqual(result["status"], "busy" if code == 429 else "unavailable")
            self.assertNotIn("opening", result)


class CashFlowAccessTests(APITestCase):
    @override_settings(BUSINESS_BOG_ENABLED=False)
    @patch("business.cash_flow.read_accounts")
    def test_private_get_only_with_existing_business_session(self, bank):
        caches["throttling"].clear()
        url = reverse("business:cash-flow")
        self.assertEqual(self.client.get(url).status_code, 401)
        user = get_user_model().objects.create_superuser("flow", "flow@example.test", "Example-test-123")
        with patch("business.views.validate_recaptcha", return_value=True):
            self.client.post(reverse("business:login"), {"username": user.username, "password": "Example-test-123",
                                                         "recaptcha_token": "test"}, format="json")
        response = self.client.get(url)
        self.assertEqual(response.data, {"status": "disconnected"})
        self.assertIn("no-store", response["Cache-Control"])
        self.assertEqual(self.client.post(url, {}).status_code, 405)
        for query in ({"currency": "GBP"}, {"start": "bad"}, {"end": "2024-01-01"},
                      {"start": "2024-01-01", "end": "2026-01-01"}):
            self.assertEqual(self.client.get(url, query).status_code, 400)
        bank.assert_not_called()
