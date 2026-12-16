"""Business Online statement reader. Only authentication and GET statement methods."""
from collections import deque
from datetime import date, datetime, timedelta
from decimal import Decimal
import re
from time import monotonic, sleep

import requests
from django.conf import settings
from django.utils import timezone

from .reports import TBILISI


TOKEN_URL = "https://account.bog.ge/auth/realms/bog/protocol/openid-connect/token"
STATEMENTS = "https://api.businessonline.ge/api/v2/statement"
TODAY_ACTIVITIES = "https://api.businessonline.ge/api/v2/documents/todayactivities"
MAX_RECORDS = 10000


class BankBusy(Exception):
    pass


def _request(session, method, url, deadline, *, expected=dict, **kwargs):
    # A long statement can require several consecutive page requests.
    starts = session.statement_request_times
    if len(starts) == starts.maxlen:
        delay = starts[0] + 1.01 - monotonic()
        if delay > 0:
            sleep(delay)
    left = deadline - monotonic()
    if left <= 0:
        raise TimeoutError
    starts.append(monotonic())
    response = session.request(method, url, timeout=(min(3, left), min(6, left)),
                               allow_redirects=False, **kwargs)
    if response.status_code == 429:
        raise BankBusy
    if response.status_code != 200:
        raise ValueError("Bank service unavailable")
    data = response.json(parse_float=Decimal)
    if not isinstance(data, expected):
        raise ValueError("Unexpected response")
    return data


def authenticate(session, deadline):
    client, secret = settings.BUSINESS_BOG_CLIENT_ID, settings.BUSINESS_BOG_CLIENT_SECRET
    session.headers.update({"Accept": "application/json"})
    data = _request(session, "POST", TOKEN_URL, deadline, auth=(client, secret),
                    data={"client_id": client, "client_secret": secret, "grant_type": "client_credentials"})
    token = data["access_token"]
    if not isinstance(token, str) or not token.strip():
        raise ValueError("Missing token")
    session.headers.update({"Authorization": f"Bearer {token}"})


def _money(value):
    amount = Decimal(str(value))
    if not amount.is_finite() or abs(amount) >= 10**13 or amount != amount.quantize(Decimal("0.01")):
        raise ValueError("Invalid statement amount")
    return amount


def _day(value):
    if len(value) == 10:
        return date.fromisoformat(value)
    stamp = datetime.fromisoformat(value)
    return stamp.astimezone(TBILISI).date() if stamp.tzinfo else stamp.date()


def _matches(value, account, currency):
    return isinstance(value, str) and value.strip().upper() in (account, account + currency)


def _signed_amount(debit, credit):
    debit = _money(debit if debit is not None else 0)
    credit = _money(credit if credit is not None else 0)
    if debit < 0 or credit < 0 or bool(debit) == bool(credit):
        raise ValueError("Ambiguous direction")
    return credit - debit


def _today_entries(session, account, currency, today, deadline):
    url = f"{TODAY_ACTIVITIES}/{account}/{currency}"
    rows = _request(session, "GET", url, deadline, expected=list)
    seen = set()
    for row in rows:
        key = row["id"]
        if not key or key in seen or _day(row["postDate"]) != today:
            raise ValueError("Invalid current-day entry")
        seen.add(key)
        amount = _signed_amount(row["debit"], row["credit"])
        party = row.get("beneficiary" if amount > 0 else "sender") or {}
        if not _matches(party.get("accountNumber"), account, currency):
            raise ValueError("Current-day account mismatch")
        yield today, amount, {
            "senderDetails": row.get("sender"),
            "beneficiaryDetails": row.get("beneficiary"),
            "entryComment": row.get("entryComment"),
            "documentNomination": row.get("nomination"),
            "documentProductGroup": row.get("entryType"),
        }


def _entries(session, account, currency, dates, deadline):
    path = f"{STATEMENTS}/{account}/{currency}"
    page = _request(session, "GET", f"{path}/{dates}", deadline)
    total, statement_id = page["totalCount"], page["id"]
    if type(total) is not int or total < 0 or total > MAX_RECORDS or type(statement_id) is not int:
        raise ValueError("Invalid or oversized statement")
    seen = set()
    number = 1
    while True:
        rows = page["records"]
        if (page["id"] != statement_id or page["totalCount"] != total or not isinstance(rows, list)
                or len(rows) != page["count"] or len(rows) > 1000 or len(seen) + len(rows) > total):
            raise ValueError("Inconsistent statement page")
        for row in rows:
            key = row["entryId"]
            if not key or key in seen:
                raise ValueError("Missing or repeated entry")
            seen.add(key)
            amount = _signed_amount(row["entryAmountDebit"], row["entryAmountCredit"])
            # For some incoming payments BOG lists the originating account
            # on the entry. Require our exact destination in that case.
            if not _matches(row["entryAccountNumber"], account, currency):
                beneficiary = row.get("beneficiaryDetails") or {}
                if amount < 0 or not _matches(beneficiary.get("accountNumber"), account, currency):
                    raise ValueError("Entry account mismatch")
            yield _day(row["entryDate"]), amount, row
        if len(seen) == total:
            return
        if not rows or number >= 10:
            raise ValueError("Incomplete statement")
        number += 1
        page = _request(session, "GET", f"{path}/{statement_id}/{number}", deadline)


def read_statement(session, account, currency, period, classify, deadline):
    dates = f"{period.start}/{period.end}"
    url = f"{STATEMENTS}/summary/{account}/{currency}/{dates}"
    summary = _request(session, "GET", url, deadline)["globalSummary"]
    # The summary may append a parenthesized numeric bank reference.
    number = re.sub(r" \([0-9]+\)$", "", summary["accountNumber"].strip())
    if not _matches(number, account, currency):
        raise ValueError("Summary account mismatch")
    through = _day(summary["periodEndDate"])
    append_today = (period.end == timezone.localdate(timezone=TBILISI)
                    and through == period.end - timedelta(days=1))
    if (summary["currency"] != currency or _day(summary["periodStartDate"]) != period.start
            or through < period.start or (through != period.end and not append_today)):
        raise ValueError("Statement scope mismatch")

    opening, closing = _money(summary["inAmount"]), _money(summary["outAmount"])
    credits = debits = Decimal(0)
    rows = []
    for day, amount, entry in _entries(session, account, currency, dates, deadline):
        if not period.start <= day <= through:
            raise ValueError("Entry outside statement")
        if amount > 0:
            credits += amount
        else:
            debits -= amount
        group, label = classify(entry, amount > 0)
        rows.append((day, amount, group, label))
    if (credits != _money(summary["creditSum"]) or debits != _money(summary["debitSum"])
            or opening + credits - debits != closing):
        raise ValueError("Statement does not reconcile")
    # Only join disjoint dates. Never add today's feed to an inclusive statement.
    if append_today:
        for day, amount, entry in _today_entries(session, account, currency, period.end, deadline):
            if len(rows) >= MAX_RECORDS:
                raise ValueError("Oversized statement")
            group, label = classify(entry, amount > 0)
            rows.append((day, amount, group, label))
        if timezone.localdate(timezone=TBILISI) != period.end:
            raise ValueError("Day changed during request")
    return opening, rows


def read_accounts(accounts, currency, period, classify):
    deadline = monotonic() + 24
    opening, entries = Decimal(0), []
    with requests.Session() as session:
        session.statement_request_times = deque(maxlen=5)
        authenticate(session, deadline)
        for account in accounts:
            balance, rows = read_statement(session, account, currency, period, classify, deadline)
            opening += balance
            entries.extend(rows)
    return opening, entries
