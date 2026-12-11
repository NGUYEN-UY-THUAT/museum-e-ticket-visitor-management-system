from rest_framework import serializers

from apps.tickets.serializers import ContactMixin, clean_phone

PASSWORD = dict(min_length=6, max_length=128, write_only=True,
                error_messages={"min_length": "Mật khẩu tối thiểu {min_length} ký tự", "required": "Vui lòng nhập mật khẩu"})


class RegisterSerializer(ContactMixin):
    full_name = serializers.CharField(max_length=100, error_messages={"required": "Vui lòng nhập họ tên", "blank": "Vui lòng nhập họ tên"})
    password = serializers.CharField(**PASSWORD)

    def validate_full_name(self, v):
        return " ".join(v.split())


class LoginSerializer(serializers.Serializer):
    account = serializers.CharField(error_messages={"required": "Nhập email hoặc số điện thoại"})
    password = serializers.CharField(error_messages={"required": "Vui lòng nhập mật khẩu"})


class GoogleSerializer(serializers.Serializer):
    id_token = serializers.CharField()


class EmailSerializer(serializers.Serializer):
    email = serializers.EmailField(error_messages={"invalid": "Email không hợp lệ"})

    def validate_email(self, v):
        return v.strip().lower()


class ResetSerializer(EmailSerializer):
    otp = serializers.RegexField(r"^\s*\d{6}\s*$", error_messages={"invalid": "Mã xác nhận gồm 6 chữ số"})
    password = serializers.CharField(**PASSWORD)


class ProfileSerializer(serializers.Serializer):
    full_name = serializers.CharField(max_length=100, required=False)
    phone = serializers.CharField(required=False)

    def validate_phone(self, v):
        return clean_phone(v)


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=False, allow_blank=True)
    new_password = serializers.CharField(**PASSWORD)
