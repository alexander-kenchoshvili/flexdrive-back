"""Local polling policy; never evidence of bank cancellation or link expiry."""
from datetime import UTC, datetime, timedelta

from django.db.models import Q
from django.utils import timezone


NO_DATA_ISSUE = "credo_status_no_data"
NO_DATA_WINDOW = timedelta(minutes=30)
# Explicit operator stop. Older workers also respect this future due date.
POLLING_STOPPED = datetime(9999, 1, 1, tzinfo=UTC)


def credo_polling_stopped(application):
    return application.daily_status_due_at == POLLING_STOPPED


def unobserved_credo_query():
    return Q(
        submission_state="submitted", bank_status__isnull=True,
        last_observed_status__isnull=True, bank_checked_at__isnull=True,
        signed_at__isnull=True, funding_completed_at__isnull=True,
        order__isnull=True, needs_review=False,
    )


def paused_credo_query(*, now=None):
    return unobserved_credo_query() & Q(
        last_issue=NO_DATA_ISSUE, created_at__lte=(now or timezone.now())-NO_DATA_WINDOW,
    )


OBSERVATION_FIELDS = (
    "bank_status", "last_observed_status", "bank_checked_at", "signed_at",
    "funding_completed_at", "order_id",
)


def has_no_credo_observation(application):
    return all(getattr(application, name) is None for name in OBSERVATION_FIELDS)


def is_unobserved_credo(application):
    return (
        application.submission_state == "submitted" and not application.needs_review
        and has_no_credo_observation(application)
    )


def credo_no_data_pending(application):
    return application.last_issue == NO_DATA_ISSUE and is_unobserved_credo(application)


def credo_monitoring_paused(application, *, now=None):
    if credo_polling_stopped(application):
        return True
    return credo_no_data_pending(application) and application.created_at <= (now or timezone.now())-NO_DATA_WINDOW
