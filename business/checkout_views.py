import logging

from django.core import signing
from django.db import DatabaseError
from rest_framework import serializers
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from commerce.delivery_quote_data import DeliveryQuoteError
from common.throttling import CachedScopedRateThrottle

from .checkout_progress import SOURCES, STAGE_LABELS, record_checkout_progress
from .checkout_diagnostics import FormDiagnosticsInput
from .checkout_snapshot import CheckoutSnapshotInput
from .payment_attempts import _amount
from .checkout_report import RESULT_LABELS, build_checkout_report
from .views import BusinessAnalyticsView, BusinessReportInput


class CheckoutProgressInput(serializers.Serializer):
    source = serializers.ChoiceField(choices=tuple(SOURCES))
    stage = serializers.ChoiceField(choices=tuple(key for key in STAGE_LABELS if key != "completed"))
    analytics_consent = serializers.BooleanField(required=False, default=False)
    operational_checkout = serializers.BooleanField(required=False, default=False)
    quote_token = serializers.CharField(max_length=4096, required=False)
    form_diagnostics = FormDiagnosticsInput(required=False)
    form_snapshot = CheckoutSnapshotInput(required=False)
    observation_id = serializers.UUIDField(required=False)
    context_id = serializers.UUIDField(required=False)
    basket_contents = serializers.JSONField(required=False)

    def validate_basket_contents(self, value):
        if not isinstance(value, list) or not 1 <= len(value) <= 1000:
            raise serializers.ValidationError("Invalid basket contents.")
        result = []
        for item in value:
            if (not isinstance(item, list) or len(item) != 3 or type(item[0]) is not int or item[0] <= 0
                    or type(item[2]) is not int or not 1 <= item[2] <= 10000
                    or not isinstance(item[1], (str, int, float)) or len(str(item[1])) > 24):
                raise serializers.ValidationError("Invalid basket item.")
            amount = _amount(item[1])
            if amount is None:
                raise serializers.ValidationError("Invalid basket price.")
            result.append((item[0], item[2], amount))
        if len({item[0] for item in result}) != len(result):
            raise serializers.ValidationError("Duplicate basket item.")
        return tuple(sorted(result))

    def validate(self, attrs):
        if ("quote_token" in attrs) != (attrs["stage"] == "quoted"):
            raise serializers.ValidationError("Invalid quote fields.")
        if "form_diagnostics" in attrs and attrs["stage"] != "form_invalid":
            raise serializers.ValidationError("Invalid diagnostic stage.")
        if "form_snapshot" in attrs and (not attrs["operational_checkout"] or attrs["stage"] not in {
            "form_updated", "form_invalid", "submitted",
        }):
            raise serializers.ValidationError("Invalid snapshot stage.")
        if attrs["stage"] == "form_updated" and "form_snapshot" not in attrs:
            raise serializers.ValidationError("Missing checkout snapshot.")
        if "observation_id" in attrs and "form_snapshot" not in attrs:
            raise serializers.ValidationError("Observation ID requires a snapshot.")
        return attrs


class CheckoutProgressView(APIView):
    permission_classes = (AllowAny,)
    throttle_classes = (CachedScopedRateThrottle,)
    throttle_scope = "checkout_progress"

    def post(self, request):
        if request.user.is_authenticated and request.user.is_staff:
            return Response(status=204)
        if not isinstance(request.data, dict) or set(request.data) - set(CheckoutProgressInput().fields):
            return Response(status=400)
        payload = CheckoutProgressInput(data=request.data)
        if not payload.is_valid():
            return Response(status=400)
        values = payload.validated_data
        if not values["analytics_consent"] and not values["operational_checkout"]:
            return Response(status=204)
        try:
            record_checkout_progress(request, values)
        except (DeliveryQuoteError, signing.BadSignature, ValueError):
            return Response(status=400)
        except DatabaseError:
            logging.getLogger(__name__).warning("checkout_progress_storage_unavailable")
            return Response(status=503)
        response = Response(status=204)
        response["Cache-Control"] = "no-store"
        return response


class BusinessCheckoutInput(BusinessReportInput):
    q = serializers.CharField(required=False, allow_blank=True, max_length=100, default="")
    result = serializers.ChoiceField(choices=("all", *RESULT_LABELS), default="all")
    page = serializers.IntegerField(min_value=1, max_value=100000, default=1)
    case_page = serializers.IntegerField(min_value=1, max_value=100000, default=1)
    product_id = serializers.IntegerField(min_value=1, max_value=2**63 - 1, required=False)

    def validate_start(self, value):
        if value.year < 1900:
            raise serializers.ValidationError("Invalid start.")
        return value


class BusinessCheckoutView(BusinessAnalyticsView):
    input_serializer = BusinessCheckoutInput

    def get_report(self, period, values):
        return build_checkout_report(period, values)


class BusinessCartInput(BusinessReportInput):
    view = serializers.ChoiceField(choices=("contents", "additions", "products"), default="contents")
    q = serializers.CharField(required=False, allow_blank=True, max_length=100, default="")
    page = serializers.IntegerField(min_value=1, max_value=100000, default=1)


class BusinessCartView(BusinessAnalyticsView):
    input_serializer = BusinessCartInput

    def get_report(self, period, values):
        from .carts import build_cart_report
        return build_cart_report(period, values)
