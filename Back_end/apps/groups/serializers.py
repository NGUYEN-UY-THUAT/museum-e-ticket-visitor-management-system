from django.conf import settings
from rest_framework import serializers

from apps.tickets.serializers import ContactMixin

RULES = settings.MUSEUM


class GroupSerializer(ContactMixin):
    """POST /api/groups"""

    museum_id = serializers.IntegerField(required=False, min_value=1)
    group_name = serializers.CharField(max_length=200, error_messages={"required": "Vui lòng nhập tên đoàn", "blank": "Vui lòng nhập tên đoàn"})
    leader_name = serializers.CharField(max_length=100, error_messages={"required": "Vui lòng nhập người phụ trách", "blank": "Vui lòng nhập người phụ trách"})
    size = serializers.IntegerField(
        min_value=RULES["GROUP_MIN_SIZE"], max_value=RULES["GROUP_MAX_SIZE"],
        error_messages={"min_value": "Đoàn khách tối thiểu {min_value} người", "max_value": "Đoàn khách tối đa {max_value} người"},
    )
    visit_date = serializers.DateField(error_messages={"required": "Vui lòng chọn ngày tham quan"})
    time_slot = serializers.ChoiceField(choices=RULES["TIME_SLOTS"], required=False, allow_blank=True)
    guide_required = serializers.IntegerField(min_value=0, max_value=1, required=False, default=0)
    note = serializers.CharField(required=False, allow_blank=True, max_length=1000)
