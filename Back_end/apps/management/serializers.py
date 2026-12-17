from rest_framework import serializers

from .services import ROLES


class StatisticsQuerySerializer(serializers.Serializer):
    museum_id = serializers.IntegerField(min_value=1, required=False)
    to = serializers.DateField(required=False)

    def to_internal_value(self, data):
        res = super().to_internal_value(data)
        f = data.get("from")
        if f:
            res["from"] = serializers.DateField().run_validation(f)
        if res.get("from") and res.get("to") and res["from"] > res["to"]:
            raise serializers.ValidationError({"from": "Ngày bắt đầu phải trước ngày kết thúc"})
        return res


class SurveyQuestionSerializer(serializers.Serializer):
    key = serializers.CharField(max_length=30)
    type = serializers.ChoiceField(choices=["rating", "text"])
    title = serializers.CharField(max_length=300)
    hint = serializers.CharField(max_length=300, required=False, allow_blank=True, default="")
    placeholder = serializers.CharField(max_length=300, required=False, allow_blank=True, default="")
    required = serializers.BooleanField(default=False)
    enabled = serializers.BooleanField(default=True)


class SurveyConfigSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=200)
    intro = serializers.CharField(max_length=1000, required=False, allow_blank=True, default="")
    send_email = serializers.BooleanField(default=True)
    send_after_hours = serializers.IntegerField(min_value=0, max_value=72, default=2)
    link_valid_hours = serializers.IntegerField(min_value=1, max_value=720, default=48)
    questions = SurveyQuestionSerializer(many=True, allow_empty=False)
    star_labels = serializers.ListField(child=serializers.CharField(max_length=50), min_length=5, max_length=5)


class SettingsSerializer(serializers.Serializer):
    museum_name = serializers.CharField(max_length=150, required=False)
    address = serializers.CharField(max_length=255, required=False, allow_blank=True)
    hotline = serializers.CharField(max_length=30, required=False, allow_blank=True)
    email = serializers.EmailField(required=False, allow_blank=True)
    open_time = serializers.RegexField(r"^\d{2}:\d{2}$", required=False)
    close_time = serializers.RegexField(r"^\d{2}:\d{2}$", required=False)
    closed_day = serializers.CharField(max_length=30, required=False, allow_blank=True)
    slot_capacity = serializers.IntegerField(min_value=1, max_value=100000, required=False)
    daily_capacity = serializers.IntegerField(min_value=1, max_value=1000000, required=False)

    def validate(self, data):
        if data.get("open_time") and data.get("close_time") and data["open_time"] >= data["close_time"]:
            raise serializers.ValidationError({"close_time": "Giờ đóng cửa phải sau giờ mở cửa"})
        return data


class UserCreateSerializer(serializers.Serializer):
    username = serializers.RegexField(r"^[A-Za-z0-9._-]{3,50}$", error_messages={"invalid": "Tên đăng nhập 3-50 ký tự: chữ, số, . _ -"})
    password = serializers.CharField(min_length=6, max_length=128)
    full_name = serializers.CharField(max_length=100)
    email = serializers.EmailField(required=False, allow_blank=True, default="")
    phone = serializers.RegexField(r"^[0-9+ ]{0,20}$", required=False, allow_blank=True, default="")
    role = serializers.ChoiceField(choices=ROLES, default="staff")


class UserUpdateSerializer(serializers.Serializer):
    full_name = serializers.CharField(max_length=100, required=False)
    email = serializers.EmailField(required=False, allow_blank=True)
    phone = serializers.RegexField(r"^[0-9+ ]{0,20}$", required=False, allow_blank=True)
    role = serializers.ChoiceField(choices=ROLES, required=False)
    status = serializers.ChoiceField(choices=["active", "locked"], required=False)
    password = serializers.CharField(min_length=6, max_length=128, required=False)
