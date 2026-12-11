from rest_framework import serializers

from apps.tickets.serializers import clean_phone


class ContactMessageSerializer(serializers.Serializer):
    """POST /api/contact-messages"""

    full_name = serializers.CharField(max_length=100, error_messages={"required": "Vui lòng nhập họ tên", "blank": "Vui lòng nhập họ tên"})
    email = serializers.EmailField(error_messages={"invalid": "Email không hợp lệ", "required": "Vui lòng nhập email"})
    phone = serializers.CharField(required=False, allow_blank=True)
    topic = serializers.CharField(required=False, allow_blank=True, max_length=50)
    ticket_code = serializers.CharField(required=False, allow_blank=True, max_length=20)
    message = serializers.CharField(min_length=10, max_length=3000,
                                    error_messages={"required": "Vui lòng nhập nội dung", "min_length": "Nội dung tối thiểu {min_length} ký tự"})
    send_copy = serializers.BooleanField(required=False, default=False)

    def validate_email(self, v):
        return v.strip().lower()

    def validate_phone(self, v):
        return clean_phone(v) if v else ""

    def validate_ticket_code(self, v):
        return v.strip().upper()
