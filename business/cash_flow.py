"""Booked BOG cash movements only. Never combine with checkout revenue."""
from datetime import timedelta
from decimal import Decimal
from functools import partial
from hashlib import sha256
import re

from django.conf import settings
from django.core.cache import cache
from django.utils import timezone
from requests import RequestException

from .bog_statements import BankBusy, read_accounts
from .reports import ReportPeriod, TBILISI


def _account(value):
    return re.sub(r"(GEL|USD|EUR)$", "", str(value or "").strip().upper())


def _classify(entry, incoming, *, own, suppliers):
    """Only controlled labels leave the server. Never return raw payment memos or names."""
    sender = entry.get("senderDetails") or {}
    beneficiary = entry.get("beneficiaryDetails") or {}
    partner = sender if incoming else beneficiary
    account = _account(partner.get("accountNumber"))
    sender_id = str(sender.get("inn") or "").strip()
    same_owner = (re.fullmatch(r"[0-9]{9}(?:[0-9]{2})?", sender_id)
                  and sender_id.strip("0")
                  and sender_id == str(beneficiary.get("inn") or "").strip())
    memo = " ".join(str(entry.get(key) or "") for key in (
        "documentNomination", "entryComment", "documentProductGroup", "documentInformation",
    )).lower()
    if (account and account in own) or same_owner:
        return "შიდა გადარიცხვები", "საკუთარი ანგარიშიდან" if incoming else "საკუთარ ანგარიშზე"
    if incoming:
        if re.search(r"\bfd-[0-9a-f]{8}-[0-9a-f]{4}-", memo):
            return "საიტიდან ჩარიცხვები", "FlexDrive · ბარათით გადახდა"
        if "დაბრუნებ" in memo or "refund" in memo:
            return "დაბრუნებული თანხები", "თანხის დაბრუნება"
        if account:
            return "პირდაპირი ჩარიცხვები", "საბანკო ჩარიცხვა"
        return "სხვა ჩარიცხვები", "დაუზუსტებელი ჩარიცხვა"

    if (entry.get("documentProductGroup") == "COM" or "საკომისიო" in memo
            or "ბარათის მომსახურებ" in memo or "commission" in memo):
        card = "ბარათ" in memo or "card" in memo
        return "საბანკო მომსახურება", "ბარათის მომსახურება" if card else "საბანკო საკომისიო"
    if account and account in suppliers:
        return "საქონლის შესყიდვა", "მომწოდებლისთვის გადახდა"
    if "საპენსიო" in memo:
        return "საპენსიო შენატანები", "საპენსიო შენატანი"
    if entry.get("documentTreasuryCode") or "საშემოსავლო" in memo or "დღგ" in memo:
        label = "საშემოსავლო" if "საშემოსავლო" in memo else "დღგ" if "დღგ" in memo else "ბიუჯეტში გადახდა"
        return "გადასახადები და ბიუჯეტი", label
    if "ხელფას" in memo or "salary" in memo:
        return "ხელფასები", "ხელფასი"
    merchant = memo + " " + str(partner.get("name") or "").lower()
    for pattern, category, label in (
        (r"digital\s*ocean", "სერვერი და ჰოსტინგი", "DigitalOcean"),
        (r"\brender(?:\.com)?\b", "სერვერი და ჰოსტინგი", "Render"),
        (r"\bvercel\b", "სერვერი და ჰოსტინგი", "Vercel"),
        (r"cloudflare", "სერვერი და ჰოსტინგი", "Cloudflare"),
        (r"\bhosting\b|ჰოსტინგ|სერვერის საფასურ", "სერვერი და ჰოსტინგი", "ჰოსტინგის საფასური"),
        (r"\b(facebk|facebook ads|meta ads)\b", "რეკლამა", "Meta"),
        (r"google\s*\*?\s*ads\b", "რეკლამა", "Google Ads"),
        (r"\bwingo\b|ვინგო", "მიწოდება", "Wingo"),
        (r"\bopenai\b", "პროგრამები", "OpenAI"),
    ):
        if re.search(pattern, merchant):
            return category, label
    return "სხვა გასავალი", "დაუზუსტებელი გადახდა"


def _amount(value):
    return format(value, ".2f")


def summarize(period, opening, entries):
    flows = {"incoming": {}, "outgoing": {}}
    totals = dict.fromkeys(flows, Decimal(0))
    for day, amount, category, label in sorted(entries, key=lambda row: row[0], reverse=True):
        if day < period.start:
            opening += amount
        elif day <= period.end:
            direction = "incoming" if amount > 0 else "outgoing"
            totals[direction] += abs(amount)
            group = flows[direction].setdefault(category, {"label": category, "total": Decimal(0), "rows": []})
            group["total"] += abs(amount)
            group["rows"].append({"date": day.isoformat(), "label": label, "amount": _amount(abs(amount))})
    result = {"opening": _amount(opening), "closing": _amount(opening + totals["incoming"] - totals["outgoing"])}
    for direction, by_label in flows.items():
        groups = sorted(by_label.values(), key=lambda group: group["total"], reverse=True)
        for group in groups:
            group["total"] = _amount(group["total"])
        result[direction] = {"total": _amount(totals[direction]), "groups": groups}
    return result


def _statement(window, currency, accounts, own, suppliers):
    # Both common month presets share a single reconciled statement. The bank
    # allows one generation per account/currency/minute across all periods.
    scope = (settings.BUSINESS_BOG_CLIENT_ID, currency, accounts, sorted(own), sorted(suppliers))
    key = "business:cash:v2:" + sha256(repr(scope).encode()).hexdigest()
    snapshot_key = f"{key}:{window.start}:{window.end}"
    snapshot = cache.get(snapshot_key)
    if snapshot is not None:
        return snapshot
    if not cache.add(key, True, timeout=61):
        raise BankBusy
    classify = partial(_classify, own=own, suppliers=suppliers)
    opening, entries = read_accounts(accounts, currency, window, classify)
    snapshot = opening, entries, timezone.now().isoformat()
    cache.set(snapshot_key, snapshot, timeout=65)
    return snapshot


def cash_flow_report(period, currency, user_id):
    if not settings.BUSINESS_BOG_ENABLED:
        return {"status": "disconnected"}
    if str(user_id) not in settings.BUSINESS_BOG_VIEWER_IDS:
        return {"status": "restricted"}
    configured = settings.BUSINESS_BOG_ACCOUNTS
    currencies = [code for code in ("GEL", "USD", "EUR") if configured.get(code)]
    base = {"currency": currency, "currencies": currencies}
    accounts = [_account(value) for value in configured.get(currency, [])]
    if (not settings.BUSINESS_BOG_CLIENT_ID or not settings.BUSINESS_BOG_CLIENT_SECRET or not accounts
            or len(set(accounts)) != len(accounts)
            or any(not re.fullmatch(r"GE[0-9]{2}BG[0-9]{16}", account) for account in accounts)):
        return {**base, "status": "disconnected"}
    own = {_account(value) for values in configured.values() for value in values}
    own.update(_account(value) for value in settings.BUSINESS_BOG_OWN_ACCOUNTS)
    suppliers = {_account(value) for value in settings.BUSINESS_BOG_SUPPLIER_ACCOUNTS}
    today = timezone.localdate(timezone=TBILISI)
    previous = (today.replace(day=1) - timedelta(days=1)).replace(day=1)
    window = ReportPeriod(previous, today) if period.start >= previous else period
    try:
        opening, entries, fetched = _statement(window, currency, accounts, own, suppliers)
    except BankBusy:
        return {**base, "status": "busy"}
    except (RequestException, TimeoutError, ValueError, KeyError, TypeError, AttributeError, ArithmeticError):
        return {**base, "status": "unavailable"}
    return {**base, "status": "ready", "fetched_at": fetched, **summarize(period, opening, entries)}
