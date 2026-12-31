"""Independent storefront counters. Financial totals come only from the ledger."""
from datetime import timedelta
from collections import Counter, defaultdict

from django.db.models import Count, Q
from django.db.models.functions import TruncDate
from rest_framework import serializers
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from commerce.ga_purchase import configured
from common.throttling import CachedScopedRateThrottle
from commerce.models import CredoApplication, PaymentTransaction
from .models import StoreActivity
from .reports import (MAX_REPORT_ROWS, TBILISI, VAT, ZERO, _allocation, _bounded,
                      _money, event_queryset, order_row)
from .tracking import SOURCES, excluded, identity, tracking
from .views import BusinessAnalyticsView

STAGES = ("page", "product", "cart", "checkout", "method", "submit")


class ActivityInput(serializers.Serializer):
    event_id = serializers.UUIDField()
    visitor = serializers.UUIDField()
    visit = serializers.UUIDField()
    source = serializers.ChoiceField(choices=SOURCES)
    stage = serializers.ChoiceField(choices=STAGES)
    path_type = serializers.ChoiceField(choices=("cart", "buy_now", "other"))
    consent = serializers.BooleanField()


class StoreActivityView(APIView):
    permission_classes = (AllowAny,)
    throttle_classes = (CachedScopedRateThrottle,)
    throttle_scope = "store_activity"

    def post(self, request):
        if excluded(request) or not request.META.get("HTTP_USER_AGENT"):
            return Response(status=204)
        data = ActivityInput(data=request.data)
        data.is_valid(raise_exception=True)
        values = dict(data.validated_data)
        if values.pop("consent"):
            values["visitor"] = identity(str(values["visitor"]))
            StoreActivity.objects.get_or_create(event_id=values.pop("event_id"), defaults={
                **values, "member": bool(request.user.is_authenticated),
            })
        return Response(status=204)


def snapshot_tracking(snapshot):
    return tracking(((snapshot or {}).get("marketing") or {}).get("context"))


def attempts(lower, upper):
    counts, people = Counter(), set()
    rows = PaymentTransaction.objects.filter(
        payment_method="card", action="sale", created_at__gte=lower, created_at__lt=upper,
    ).values_list("checkout_snapshot", "status", "provider_order_id", "captured_at")
    apps = CredoApplication.objects.filter(is_test=False, created_at__gte=lower, created_at__lt=upper).values_list(
        "checkout_snapshot", "submission_state", "bank_status", "order_id", "needs_review")
    def add(data, state, sent):
        if data.get("internal"):
            return
        counts[state] += 1
        counts["total"] += 1
        counts["bank"] += int(sent)
        if data.get("visitor"):
            people.add(data["visitor"])
        else:
            counts["unidentified"] += 1
    for snapshot, status, provider_id, captured in rows.iterator():
        state = ("success" if captured else "failed" if status in {"failed", "cancelled"} else "waiting")
        add(snapshot_tracking(snapshot), state, bool(provider_id))
    for snapshot, submission, status, order, review in apps.iterator():
        state = ("waiting" if review else "failed" if status in (6, 7) or submission == "failed"
                 else "success" if order and status in (5, 12) else "waiting")
        add(snapshot_tracking(snapshot), state, submission == "submitted" or status is not None)
    return {**counts, "people": len(people)}


def sales(period):
    groups = defaultdict(lambda: {"orders": set(), "amount": ZERO, "profit": ZERO})
    buyers = set()
    excluded_count = 0
    payments = event_queryset(period).filter(currency="GEL", order__payment_method__in=["card", "credo"]).select_related(
        "order__return_case", "order__wingo_shipment")
    for payment in _bounded(payments, MAX_REPORT_ROWS):
        order = payment.order
        info = tracking(order.marketing_context)
        if info.get("internal"):
            excluded_count += 1
            continue
        source = info.get("source", "unknown")
        group = groups[source if source in SOURCES else "unknown"]
        refund = payment.action == "refund"
        if not refund:
            group["orders"].add(order.pk)
            if info.get("visitor"):
                buyers.add(info["visitor"])
        sign = -1 if refund else 1
        group["amount"] += payment.amount * sign
        if group["profit"] is None:
            continue
        try:
            allocation, _ = _allocation(payment, order_row(order, tax_rates=lambda item: (VAT, VAT)))
            lines = allocation["product_lines"] if allocation else []
            if not allocation or any(line["amounts"].net_markup is None for line in lines):
                group["profit"] = None
            else:
                group["profit"] += sign * sum(line["amounts"].net_markup for line in lines)
        except (ValueError, ArithmeticError):
            group["profit"] = None
    result = [{"source": name, "orders": len(g["orders"]), "amount": _money(g["amount"]),
               "profit": None if g["profit"] is None else _money(g["profit"])}
              for name, g in groups.items()]
    return sorted(result, key=lambda x: -x["orders"]), buyers, excluded_count


class StoreReportView(BusinessAnalyticsView):
    def build_report(self, period):
        lower, upper = period.bounds
        events = StoreActivity.objects.filter(occurred__gte=lower, occurred__lt=upper)
        visitors = events.filter(stage="page")
        sources, buyers, excluded_count = sales(period)
        traffic = visitors.values("source").annotate(visits=Count("visit", distinct=True))
        visits = {row["source"]: row["visits"] for row in traffic}
        for row in sources:
            row["visits"] = visits.pop(row["source"], None)
        sources.extend({"source": name, "visits": count, "orders": 0, "amount": "0.00", "profit": "0.00"}
                       for name, count in sorted(visits.items(), key=lambda item: -item[1]))
        metrics = {
            "visitors": Count("visitor", distinct=True),
            "members": Count("visitor", filter=Q(member=True), distinct=True),
            "sessions": Count("visit", distinct=True), "views": Count("event_id"),
        }
        totals = visitors.aggregate(**metrics)
        totals["guests"] = totals["visitors"] - totals["members"]
        totals["buyers"] = visitors.filter(visitor__in=buyers).values("visitor").distinct().count()
        stages = events.aggregate(**{key: Count("visitor", distinct=True, filter=Q(stage=key)) for key in STAGES[1:]})
        paths = events.filter(stage="checkout").values("path_type").annotate(people=Count("visitor", distinct=True))
        daily = visitors.annotate(day=TruncDate("occurred", tzinfo=TBILISI)).values("day").annotate(**metrics).order_by("-day")
        first = StoreActivity.objects.filter(stage="page").order_by("occurred").values_list("occurred", flat=True).first()
        by_day = {row["day"]: row for row in daily}
        days = []
        if first:
            day = max(period.start, first.astimezone(TBILISI).date())
            while day <= period.end:
                days.append(by_day.get(day, {"day": day, **dict.fromkeys(metrics, 0)}))
                day += timedelta(days=1)
        return {"ga_ready": configured(), "totals": totals, "stages": stages, "paths": list(paths), "daily": days,
                "sources": sources, "attempts": attempts(lower, upper), "excluded_payments": excluded_count,
                "first_event": first}
