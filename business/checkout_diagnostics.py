"""Allowlisted browser observations; never accept field values or raw errors."""

from rest_framework import serializers


FIELDS = {
    "buyer_type": "მყიდველის ტიპი",
    "company_name": "კომპანიის დასახელება",
    "company_identification_code": "კომპანიის საიდენტიფიკაციო კოდი",
    "company_is_vat_registered": "კომპანიის დღგ-ის სტატუსი",
    "first_name": "სახელი", "last_name": "გვარი",
    "personal_number": "პირადი ნომერი", "email": "ელფოსტა", "phone": "ტელეფონის ნომერი",
    "delivery_region_id": "რეგიონი", "delivery_city_id": "ქალაქი / სოფელი",
    "delivery_service_slug": "მიწოდების სერვისი", "city": "ქალაქი / სოფელი",
    "address_line": "მისამართი", "terms_accepted": "წესებსა და პირობებზე თანხმობა",
    "payment_method": "გადახდის მეთოდი", "note": "შენიშვნა",
}
REASONS = {
    "required": "ველი შესავსებია",
    "selection_required": "არჩევანი აუცილებელია",
    "acceptance_required": "პირობებზე თანხმობა აუცილებელია",
    "invalid_format": "ფორმატი არასწორია",
    "too_long": "ტექსტი დაშვებულ სიგრძეს აჭარბებს",
    "unavailable": "არჩეული ვარიანტი მიუწვდომელია",
    "invalid": "ველის შემოწმება ვერ გაიარა; უფრო ზუსტი მიზეზი უცნობია",
}
FORMAT_REASONS = {
    "personal_number": "საჭიროა 11-ნიშნა პირადი ნომერი",
    "company_identification_code": "საჭიროა 9-ნიშნა საიდენტიფიკაციო კოდი",
    "phone": "საჭიროა ქართული მობილურის ნომერი",
    "email": "ელფოსტის ფორმატი არასწორია",
}
ORIGINS = {
    "browser": "ბრაუზერში ველების შემოწმება",
    "server": "სერვერის პასუხში დაბრუნებული ველის შეცდომა",
}
PAYMENT_METHODS = {
    "card": "ბარათით გადახდა", "cash_on_delivery": "მიღებისას გადახდა",
    "credo_installment": "კრედოს განვადება", "credo_dayavi": "კრედოს დაყავი",
    "unknown": "გადახდის მეთოდი უცნობია",
}


class StrictInput(serializers.Serializer):
    def to_internal_value(self, data):
        if not isinstance(data, dict) or set(data) - set(self.fields):
            raise serializers.ValidationError("Invalid diagnostic fields.")
        return super().to_internal_value(data)


class FieldIssueInput(StrictInput):
    field = serializers.ChoiceField(choices=tuple(FIELDS))
    code = serializers.ChoiceField(choices=tuple(REASONS))


class FormDiagnosticsInput(StrictInput):
    origin = serializers.ChoiceField(choices=tuple(ORIGINS))
    payment_method = serializers.ChoiceField(choices=tuple(PAYMENT_METHODS))
    fields = FieldIssueInput(many=True, allow_empty=False, max_length=len(FIELDS))
    http_status = serializers.IntegerField(min_value=400, max_value=599, required=False)

    def validate(self, attrs):
        fields = attrs["fields"]
        if len({entry["field"] for entry in fields}) != len(fields):
            raise serializers.ValidationError("Duplicate diagnostic field.")
        if "http_status" in attrs and attrs["origin"] != "server":
            raise serializers.ValidationError("Browser validation has no HTTP response.")
        attrs["fields"] = sorted(fields, key=lambda entry: tuple(FIELDS).index(entry["field"]))
        return attrs


def present_form_diagnostics(value):
    # Revalidate stored data too: old/malformed rows never disclose arbitrary JSON.
    serializer = FormDiagnosticsInput(data=value)
    if not serializer.is_valid():
        return None
    data = serializer.validated_data
    return {
        "origin": data["origin"], "origin_label": ORIGINS[data["origin"]],
        "payment_label": PAYMENT_METHODS[data["payment_method"]],
        "http_status": data.get("http_status"),
        "fields": [{
            "field": entry["field"], "label": FIELDS[entry["field"]],
            "reason": (FORMAT_REASONS.get(entry["field"], REASONS[entry["code"]])
                       if entry["code"] == "invalid_format" else REASONS[entry["code"]]),
        } for entry in data["fields"]],
    }
