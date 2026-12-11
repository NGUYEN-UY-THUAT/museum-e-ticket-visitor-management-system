from rest_framework import serializers


def rating(required=False):
    return serializers.IntegerField(min_value=1, max_value=5, required=required, allow_null=True,
                                    error_messages={"min_value": "Điểm từ 1 đến 5", "max_value": "Điểm từ 1 đến 5"})


class SurveySerializer(serializers.Serializer):
    """POST /api/surveys"""

    museum_id = serializers.IntegerField(required=False, min_value=1)
    ticket_code = serializers.CharField(required=False, allow_blank=True, max_length=20)
    full_name = serializers.CharField(required=False, allow_blank=True, max_length=100)
    overall = rating()
    exhibits = rating()
    staff = rating()
    facilities = rating()
    comment = serializers.CharField(required=False, allow_blank=True, max_length=2000)
