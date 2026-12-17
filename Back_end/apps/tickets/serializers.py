"""Kiểm tra dữ liệu khách gửi lên (validation)."""
import re

from django.conf import settings
from rest_framework import serializers

PHONE_RE = re.compile(r"^(0|\+84)\d{9,10}$")


def clean_phone(value):
    value = re.sub(r"[\s.-]", "", value or "")
    if not PHONE_RE.match(value):
        raise serializers.ValidationError("Số điện thoại không hợp lệ")
    return value


class ContactMixin(serializers.Serializer):
    email = serializers.EmailField(error_messages={"invalid": "Email không hợp lệ", "required": "Vui lòng nhập email"})
    phone = serializers.CharField(error_messages={"required": "Vui lòng nhập số điện thoại"})

    def validate_email(self, v):
        return v.strip().lower()

    def validate_phone(self, v):
        return clean_phone(v)


class BookingSerializer(ContactMixin):
    """POST /api/tickets"""

    museum_id = serializers.IntegerField(required=False, min_value=1)
    customer_name = serializers.CharField(max_length=100, error_messages={"required": "Vui lòng nhập họ tên", "blank": "Vui lòng nhập họ tên"})
    ticket_type_id = serializers.IntegerField(error_messages={"required": "Vui lòng chọn loại vé"})
    quantity = serializers.IntegerField(min_value=1, max_value=settings.MUSEUM["MAX_TICKETS_PER_ORDER"],
                                        error_messages={"max_value": "Mỗi đơn tối đa {max_value} vé", "min_value": "Số lượng ít nhất là 1"})
    visit_date = serializers.DateField(error_messages={"required": "Vui lòng chọn ngày tham quan", "invalid": "Ngày tham quan không hợp lệ"})
    time_slot = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    payment_method = serializers.ChoiceField(choices=["online", "counter"], required=False, default="online")
    # Frontend hiện gửi status="paid" (thanh toán giả lập); chỉ có tác dụng khi MOCK_PAYMENT=1
    status = serializers.CharField(required=False, allow_blank=True)

    def validate_customer_name(self, v):
        return " ".join(v.split())


class LookupOtpSerializer(serializers.Serializer):
    """POST /api/tickets/lookup/otp {contact} ; POST /api/tickets/lookup {contact, otp}"""

    contact = serializers.CharField(max_length=150)
    otp = serializers.CharField(max_length=10, required=False, allow_blank=True)


class PaySerializer(serializers.Serializer):
    method = serializers.ChoiceField(choices=["online", "vnpay", "momo", "card"], required=False, default="online")


class TicketRequestSerializer(serializers.Serializer):
    """POST /api/ticket-requests"""

    ticket_id = serializers.IntegerField(required=False)
    ticket_code = serializers.CharField(error_messages={"required": "Thiếu mã vé"})
    type = serializers.ChoiceField(choices=["change", "cancel"], error_messages={"invalid_choice": "Loại yêu cầu không hợp lệ"})
    new_visit_date = serializers.DateField(required=False)
    new_time_slot = serializers.CharField(required=False, allow_blank=True)
    note = serializers.CharField(required=False, allow_blank=True, max_length=500)
    reason = serializers.CharField(required=False, allow_blank=True, max_length=500)
    refund_method = serializers.ChoiceField(choices=["original", "bank"], required=False, default="original")
    bank_name = serializers.CharField(required=False, allow_blank=True, max_length=100)
    bank_account = serializers.CharField(required=False, allow_blank=True, max_length=30)
    bank_holder = serializers.CharField(required=False, allow_blank=True, max_length=100)

    def validate(self, data):
        if data["type"] == "change" and not (data.get("new_visit_date") and data.get("new_time_slot")):
            raise serializers.ValidationError({"new_visit_date": "Vui lòng chọn ngày và khung giờ mới"})
        if data["type"] == "cancel" and data.get("refund_method") == "bank":
            for f, label in (("bank_name", "ngân hàng"), ("bank_account", "số tài khoản"), ("bank_holder", "chủ tài khoản")):
                if not data.get(f, "").strip():
                    raise serializers.ValidationError({f: f"Vui lòng nhập {label}"})
            if not data["bank_account"].isdigit():
                raise serializers.ValidationError({"bank_account": "Số tài khoản chỉ gồm chữ số"})
        return data


class AvailabilityQuerySerializer(serializers.Serializer):
    museum_id = serializers.IntegerField(min_value=1, error_messages={"required": "Thiếu museum_id"})
    # date=YYYY-MM-DD cho 1 ngày, hoặc from/to cho nhiều ngày
    date = serializers.DateField(required=False)
    from_ = serializers.DateField(required=False)
    to = serializers.DateField(required=False)

    def to_internal_value(self, data):
        data = data.copy()
        if "from" in data:
            data["from_"] = data.get("from")
        return super().to_internal_value(data)

    def validate(self, data):
        start = data.get("date") or data.get("from_")
        if not start:
            raise serializers.ValidationError({"date": "Thiếu ngày (date hoặc from/to)"})
        data["start"], data["end"] = start, data.get("to") or start
        return data
