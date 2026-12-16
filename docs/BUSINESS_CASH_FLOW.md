# Bank of Georgia cash flow

The existing finance page requests `GET /api/business/cash-flow/` on demand.
It accepts the same inclusive `start` and `end` dates as the business report
(through today in Asia/Tbilisi, up to 366 days) and a single `currency`.
It defaults to the current month and GEL. There is no scheduled task, ledger
table, migration, upload, card linkage, or bank payment operation.

## Server configuration

The integration is off by default. Set the following only on the Django server
in the intended environment. Keep secrets and account details out of the
repository, chat, frontend, access logs and monitoring payloads. Redact outbound
request paths as they contain IBANs.

| Setting | Purpose |
| --- | --- |
| `BUSINESS_BOG_ENABLED` | Enable only after setting up read-only access |
| `BUSINESS_BOG_CLIENT_ID`, `BUSINESS_BOG_CLIENT_SECRET` | Separate Business Online client credentials with statement rights only, scoped to the selected accounts |
| `BUSINESS_BOG_VIEWER_IDS` | Comma-separated Django user IDs. Existing business dashboard authorization is also required. One shared login has one ID |
| `BUSINESS_BOG_GEL_ACCOUNTS` | Comma-separated company BOG IBANs for the default view |
| `BUSINESS_BOG_USD_ACCOUNTS`, `BUSINESS_BOG_EUR_ACCOUNTS` | Optional lists for each currency. Use plain IBANs without spaces or currency suffixes |
| `BUSINESS_BOG_OWN_ACCOUNTS` | Other company IBANs for recognizing transfers, including other banks. No requests go to those accounts |
| `BUSINESS_BOG_SUPPLIER_ACCOUNTS` | Supplier IBANs for identifying purchases |

Use [Business Online authentication](https://api.bog.ge/docs/en/bonline/auth/token-authentication).
Leave checkout credentials and payment permissions separate. No bank username,
password, card details or one-time code is needed by the application.

## Reading the totals

- Opening and closing use statement balances and, when the bank has closed
  only through yesterday, [today's activities](https://api.bog.ge/docs/bonline/statement/todayactivities).
  The current day can change. Pending authorizations and available credit
  can make the spendable balance different.
- The reader checks [period totals](https://api.bog.ge/docs/bonline/statement/summaryV2)
  against every [statement entry](https://api.bog.ge/docs/bonline/statement/statementV2)
  and [subsequent page](https://api.bog.ge/docs/bonline/statement/pagingV2).
  It requires matching account, currency, period, credit and debit totals, and
  `inAmount + creditSum - debitSum = outAmount`. Today's activities are added
  only after the historical balance reconciles through yesterday. Entries
  outside their date ranges, duplicate IDs within a feed and gaps are rejected.
  A mismatch, partial result, or
  more than 10,000 rows per account in one window hides all amounts.
- Multiple selected accounts are summed within a currency. Transfers between
  them appear on both sides and cancel in the closing balance. A transfer
  from another bank contributes only the amount actually posted at BOG.
  No fee is inferred from a difference. A card settlement net of fees counts
  once. Only separate debits count as separate charges.
- Direct customer payments appear even without a website order. Customer-paid
  taxi fares have no company entry. No shop revenue is added to bank totals.
  There is no automatic per-order matching or profit calculation here.
- Categories are estimates from counterparty accounts and transaction text.
  Equal nonzero sender and beneficiary tax identifiers of the expected length
  also flag internal transfers. Identifiers stay out of the response and cache.
  Unrecognized rows remain in totals under other movements. The response and
  short-lived cache carry controlled labels, dates and amounts, without raw
  memos, personal names, account numbers or bank transaction IDs.

## Refresh and verification

Current and previous months share a statement window. Older date ranges use
their own window. The existing Django cache keeps a reconciled snapshot for
65 seconds with a 61-second generation guard. Use the project's shared cache
across workers. A different uncached period may need a retry after a minute
under [the bank's rate limits](https://api.bog.ge/docs/bonline/introduction).
An unavailable statement never substitutes a zero balance.

Run `./venv/Scripts/python.exe manage.py test business.test_cash_flow` for
offline fixtures. The paired frontend has `tests/businessCashFlow.test.mjs`.
Before relying on real figures, compare an authorized read-only test period
against Business Online, including both balances, credit/debit directions,
dates, fee treatment and a known transfer. Confirm access is denied for users
outside the allowlist. Do not save raw responses as test fixtures.
