"""Private, owner-bound checkout assistance snapshots (independent of analytics)."""

from rest_framework import serializers

from .checkout_diagnostics import FIELDS, PAYMENT_METHODS, StrictInput


TEXT_LIMITS = {
    "buyer_type": 64, "company_name": 512, "company_identification_code": 128,
    "first_name": 512, "last_name": 512, "personal_number": 128,
    "email": 512, "phone": 128, "city": 256, "address_line": 1024,
    "note": 2048, "payment_method": 64, "delivery_service_slug": 64,
    "delivery_region_name": 256, "delivery_city_name": 256,
}
SNAPSHOT_FIELDS = (*FIELDS, "delivery_region_name", "delivery_city_name")


class SnapshotValuesInput(StrictInput):
    delivery_region_id = serializers.IntegerField(min_value=1, max_value=2**53 - 1, allow_null=True, required=False)
    delivery_city_id = serializers.IntegerField(min_value=1, max_value=2**53 - 1, allow_null=True, required=False)
    company_is_vat_registered = serializers.BooleanField(allow_null=True, required=False)
    terms_accepted = serializers.BooleanField(required=False)

    def get_fields(self):
        fields = super().get_fields()
        fields.update({key: serializers.CharField(max_length=limit, allow_blank=True, trim_whitespace=False, required=False)
                       for key, limit in TEXT_LIMITS.items()})
        return fields


class CheckoutSnapshotInput(StrictInput):
    values = SnapshotValuesInput()
    truncated_fields = serializers.ListField(child=serializers.ChoiceField(choices=SNAPSHOT_FIELDS),
                                             max_length=len(SNAPSHOT_FIELDS), required=False, default=list)

    def validate(self, attrs):
        if len(set(attrs["truncated_fields"])) != len(attrs["truncated_fields"]):
            raise serializers.ValidationError("Duplicate truncated field.")
        # Canonical ordering keeps equivalent input from generating duplicate events.
        attrs["values"] = {field: attrs["values"][field] for field in SNAPSHOT_FIELDS if field in attrs["values"]}
        attrs["truncated_fields"] = [field for field in SNAPSHOT_FIELDS if field in attrs["truncated_fields"]]
        return attrs


def present_checkout_snapshot(snapshot, at):
    serializer = CheckoutSnapshotInput(data=snapshot)
    if not serializer.is_valid() or not serializer.validated_data["values"]:
        return None
    data = serializer.validated_data
    values = data["values"]
    result = []
    for field, label in FIELDS.items():
        if field not in values:
            continue
        if field == "city" and "delivery_city_id" in values:
            continue
        if field.startswith("company_") and values.get("buyer_type") != "legal_entity":
            continue
        if field == "personal_number" and values.get("buyer_type") == "legal_entity":
            continue
        value = values[field]
        if field == "buyer_type":
            value = {"individual": "ფიზიკური პირი", "legal_entity": "იურიდიული პირი"}.get(value, value)
        elif field == "payment_method":
            value = PAYMENT_METHODS.get(value, value)
        elif field == "delivery_service_slug":
            value = {"standard": "სტანდარტული მიტანა", "fast": "სწრაფი მიტანა"}.get(value, value)
        elif field == "delivery_region_id":
            value = values.get("delivery_region_name") or value
        elif field == "delivery_city_id":
            value = values.get("delivery_city_name") or value
        elif isinstance(value, bool):
            value = "დიახ" if value else "არა"
        result.append({"field": field, "label": label, "value": "" if value is None else str(value),
                       "truncated": field in data["truncated_fields"]})
    return {"at": at.isoformat(), "fields": result}
