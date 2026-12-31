from datetime import datetime, timedelta
from unittest.mock import patch
from uuid import uuid4

from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from common.models import OutboundTask
from common.management.commands.process_outbound_tasks import Command
from commerce import ga_purchase
from commerce.meta_conversions import build_marketing_context
from . import test_reports
from .models import StoreActivity
from .reports import ReportPeriod, TBILISI
from .search_console import _all_queries, _insights
from .store_activity import StoreReportView, sales
from .tracking import identity


class ActivityTests(TestCase):
    sale = test_reports.DashboardReportTests.sale
    refund = test_reports.DashboardReportTests.refund

    def setUp(self):
        self.client = APIClient()
        self.url = reverse("business:store-activity")
        self.event = dict(event_id=str(uuid4()), visitor=str(uuid4()), visit=str(uuid4()),
                          path_type="cart", stage="page", consent=True, source="google")
        today = timezone.now().astimezone(TBILISI).date()
        self.today = ReportPeriod(today, today)
        self.period = ReportPeriod(today.replace(year=2026, month=9, day=1), today.replace(year=2026, month=10, day=31))

    def post(self, ua="Mozilla/5.0", **changes):
        response = self.client.post(self.url, {**self.event, **changes}, format="json", HTTP_USER_AGENT=ua)
        self.assertEqual(response.status_code, 204, response.data)

    def test_no_bot_or_denied_and_private_report(self):
        self.post(ua="Googlebot/2.1")
        self.post(consent=False)
        self.assertFalse(StoreActivity.objects.exists())
        self.assertIn(self.client.get(reverse("business:store-report")).status_code, [401, 403])

    def test_distinct_visits_replay_member_and_conversion(self):
        self.post()
        self.post()
        self.post(event_id=str(uuid4()), visit=str(uuid4()))
        self.post(event_id=str(uuid4()), stage="checkout")
        self.post(event_id=str(uuid4()), stage="checkout")
        StoreActivity.objects.filter(event_id=self.event["event_id"]).update(member=True)
        visitor = identity(self.event["visitor"])
        with patch("business.store_activity.sales", return_value=([], {visitor, "not-this-period"}, 0)):
            data = StoreReportView().build_report(self.today)
        self.assertEqual(data["totals"], dict(views=2, sessions=2, visitors=1, members=1, guests=0, buyers=1))
        self.assertEqual(data["stages"]["checkout"], 1)
        self.assertEqual(data["sources"][0]["visits"], 2)
        self.assertEqual(data["sources"][0]["orders"], 0)
        self.assertEqual(data["daily"][0]["views"], 2)
        self.assertNotIn(self.event["visitor"], str(data))

    def test_chart_local_midnight_empty_days_and_unique_period(self):
        today = self.today.start
        midnight = datetime.combine(today - timedelta(days=2), datetime.min.time(), tzinfo=TBILISI)
        for delta in (-1, 0, 1, 172800):
            event = uuid4()
            self.post(event_id=str(event), visit=str(uuid4()) if delta > 0 else self.event["visit"])
            StoreActivity.objects.filter(pk=event).update(occurred=midnight + timedelta(seconds=delta))
        with patch("business.store_activity.sales", return_value=([], set(), 0)):
            data = StoreReportView().build_report(ReportPeriod(today - timedelta(days=5), today))
            old = StoreReportView().build_report(ReportPeriod(today - timedelta(days=5), today - timedelta(days=4)))
        self.assertEqual(old["daily"], [])
        self.assertEqual([row["day"] for row in data["daily"]], [today - timedelta(days=i) for i in (3, 2, 1, 0)])
        self.assertEqual([row["visitors"] for row in data["daily"]], [1, 1, 0, 1])
        self.assertEqual([row["sessions"] for row in data["daily"]], [1, 2, 0, 1])
        self.assertEqual(data["totals"]["visitors"], 1)
        self.assertEqual(data["totals"]["sessions"], 3)

    def test_card_sales_and_refunds_and_test_exclusion(self):
        order, _, payment = self.sale()
        order.marketing_context = {"store": {"source": "facebook_ads", "visitor": "a"}}
        order.save(update_fields=["marketing_context"])
        rows, buyers, _ = sales(self.period)
        self.assertEqual(rows, [dict(source="facebook_ads", amount="133.00", profit="50.00", orders=1)])
        self.assertEqual(buyers, {"a"})
        self.refund(payment)
        rows, _, _ = sales(self.period)
        self.assertEqual(rows[0]["amount"], "0.00")
        self.assertEqual(rows[0]["profit"], "0.00")
        order.marketing_context = {"store": {"internal": True}}
        order.save(update_fields=["marketing_context"])
        self.assertEqual(sales(self.period), ([], set(), 2))

    @override_settings(GA4_API_SECRET="sample", GA4_MEASUREMENT_ID="G-TESTID")
    @patch("commerce.ga_purchase.requests.post")
    def test_queue_and_dispatch_once(self, post):
        order, _, _ = self.sale()
        from django.test import RequestFactory
        req = RequestFactory().post("/", HTTP_X_FLEXDRIVE_ANALYTICS=self.event["visitor"] + "|google|123.456|123|cart")
        order.marketing_context = build_marketing_context(req)
        order.save(update_fields=["marketing_context"])
        ga_purchase.enqueue(order)
        self.assertFalse(OutboundTask.objects.filter(task_type="ga4_purchase").exists())
        order.marketing_consent = True
        order.save(update_fields=["marketing_consent"])
        ga_purchase.enqueue(order)
        ga_purchase.enqueue(order)
        task = OutboundTask.objects.get(task_type="ga4_purchase")
        post.return_value.status_code = 204
        cmd = Command()
        cmd._process(cmd._claim_next_task(task_id=task.pk, scheduled=True))
        self.assertIsNone(cmd._claim_next_task(task_id=task.pk, scheduled=True))
        post.assert_called_once()
        payload = post.call_args.kwargs["json"]
        self.assertEqual(payload["client_id"], "123.456")
        self.assertEqual(payload["events"][0]["params"]["transaction_id"], order.order_number)
        self.assertNotIn("sample", str(payload))
        self.assertNotIn(self.event["visitor"], str(payload))

    @patch("business.search_console.ROW_LIMIT", 2)
    @patch("business.search_console._query")
    def test_multiple_pages_and_gap(self, query):
        rows = [dict(query=name, clicks=1, impressions=80, ctr=.0125, position=4)
                for name in ("flex drive", "ფლექსდრაივი", "ფარი")]
        query.side_effect = [rows[:2], rows[2:]]
        result = _all_queries(None, self.today)
        self.assertEqual(query.call_args.args[1]["startRow"], 2)
        stats = _insights(result, [dict(query="ფარი", position=7)], 7)
        self.assertEqual(stats, dict(visible=3, brand=2, other=1, gap=4, compared=True))
        self.assertEqual(result[-1]["change"], 3)
        self.assertTrue(result[-1]["opportunity"])
