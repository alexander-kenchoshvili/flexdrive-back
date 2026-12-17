"""Compact facts for the private period analysis page."""
from decimal import Decimal

from .reports import _money, build_dashboard_report


def _shop(summary):
    return {key: summary[key] for key in (
        "paid_orders", "refunded_orders", "received", "refunded", "net_received",
        "product_sales_net", "product_cost_net", "product_profit_net",
        "courier_payable", "return_delivery_cost", "unsaleable_cost_net",
        "unallocated_events", "unknown_cost_lines", "unknown_loss_lines",
        "unknown_return_cost_events", "courier_unknown_price_orders",
    )}


def build_period_analysis(period):
    report = build_dashboard_report(period)
    current, previous = _shop(report["summary"]), _shop(report["previous"])
    daily = report["daily"]
    events = []
    # Pick one evidenced peak per measure, preserving its actual calendar date.
    for key, event in (("received", "peak_receipts"), ("refunded", "peak_refunds")):
        day = max(daily, key=lambda row: Decimal(row[key]))
        if Decimal(day[key]) > 0:
            events.append({"date": day["date"], "kind": event, "amount": day[key]})

    return {
        "period": report["period"], "previous_period": report["previous_period"],
        "currency": report["currency"], "timezone": report["timezone"],
        "shop": current, "previous_shop": previous,
        "net_received_change": _money(Decimal(current["net_received"]) - Decimal(previous["net_received"])),
        "events": sorted(events, key=lambda row: row["date"]),
    }
