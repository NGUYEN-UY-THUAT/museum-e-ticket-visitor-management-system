"""Kiểm tra dữ liệu cán bộ gửi lên."""
from django.conf import settings
from rest_framework import serializers

from apps.groups.serializers import GroupSerializer
from apps.tickets.serializers import BookingSerializer

RULES = settings.MUSEUM


class LoginSerializer(serializers.Serializer):
    """POST /api/auth/login — frontend (AuthService.login) gửi {username, password}; username có thể là email."""

    username = serializers.CharField(error_messages={"required": "Vui lòng nhập tên đăng nhập", "blank": "Vui lòng nhập tên đăng nhập"})
    password = serializers.CharField(error_messages={"required": "Vui lòng nhập mật khẩu", "blank": "Vui lòng nhập mật khẩu"},
                                     trim_whitespace=False)


class ScanSerializer(serializers.Serializer):
    """POST /api/staff/checkins — nội dung QR (hoặc mã vé gõ tay) + cổng đang soát."""

    code = serializers.CharField(required=False, allow_blank=True, max_length=500)
    ticket_code = serializers.CharField(required=False, allow_blank=True, max_length=500)  # tên trường cũ của frontend
    gate = serializers.CharField(required=False, allow_blank=True, max_length=20, default="")

    def validate(self, data):
        data["code"] = data.get("code") or data.get("ticket_code") or ""
        if not data["code"].strip():
            raise serializers.ValidationError({"code": "Vui lòng quét hoặc nhập mã vé"})
        return data


class NoteSerializer(serializers.Serializer):
    """Ghi chú khi duyệt / lý do khi từ chối."""

    note = serializers.CharField(required=False, allow_blank=True, max_length=1000, default="")
    reason = serializers.CharField(required=False, allow_blank=True, max_length=1000, default="")

    def validate(self, data):
        data["text"] = (data.get("reason") or data.get("note") or "").strip()
        return data


class GroupCheckinSerializer(serializers.Serializer):
    gate = serializers.CharField(required=False, allow_blank=True, max_length=20, default="")


class CounterChangeSerializer(serializers.Serializer):
    """POST /api/staff/tickets/<mã vé>/change"""

    new_visit_date = serializers.DateField(error_messages={"required": "Vui lòng chọn ngày mới", "invalid": "Ngày mới không hợp lệ"})
    new_time_slot = serializers.ChoiceField(choices=RULES["TIME_SLOTS"],
                                            error_messages={"required": "Vui lòng chọn khung giờ mới", "invalid_choice": "Khung giờ không hợp lệ"})
    note = serializers.CharField(required=False, allow_blank=True, max_length=1000, default="")


class CounterCancelSerializer(serializers.Serializer):
    """POST /api/staff/tickets/<mã vé>/cancel"""

    reason = serializers.CharField(required=False, allow_blank=True, max_length=1000, default="")
    refund_method = serializers.ChoiceField(choices=["cash", "original", "bank"], required=False, default="cash",
                                            error_messages={"invalid_choice": "Hình thức hoàn tiền không hợp lệ"})


class CounterSaleSerializer(BookingSerializer):
    """POST /api/staff/tickets — bán vé tại quầy: khách trả tiền ngay, email không bắt buộc."""

    email = serializers.EmailField(required=False, allow_blank=True, default="", error_messages={"invalid": "Email không hợp lệ"})


class GroupUpdateSerializer(GroupSerializer):
    """PUT /api/staff/groups/<id> — cán bộ sửa thông tin đoàn (gửi trường nào sửa trường đó)."""

    email = serializers.EmailField(required=False, allow_blank=True, error_messages={"invalid": "Email không hợp lệ"})


class EventCheckinSerializer(serializers.Serializer):
    """POST /api/staff/event-checkins {code, event_id}"""

    code = serializers.CharField(max_length=500)
    event_id = serializers.IntegerField(min_value=1)
