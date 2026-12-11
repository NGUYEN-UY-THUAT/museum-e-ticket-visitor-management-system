from rest_framework import serializers

from apps.tickets.serializers import ContactMixin


class RegistrationSerializer(ContactMixin):
    """POST /api/event-registrations"""

    event_id = serializers.IntegerField(error_messages={"required": "Thiếu sự kiện"})
    full_name = serializers.CharField(max_length=100, error_messages={"required": "Vui lòng nhập họ tên", "blank": "Vui lòng nhập họ tên"})
    attendees = serializers.IntegerField(min_value=1, max_value=10, default=1,
                                         error_messages={"max_value": "Mỗi lượt đăng ký tối đa {max_value} người"})


class CancelRegistrationSerializer(serializers.Serializer):
    email = serializers.EmailField()
