from rest_framework import serializers


EVENT_STATUSES = ("upcoming", "ongoing", "finished", "cancelled")


class ManagerEventSerializer(serializers.Serializer):
    museum_id = serializers.IntegerField(min_value=1, default=1)
    title = serializers.CharField(min_length=3, max_length=150)
    description = serializers.CharField(max_length=1000, allow_blank=True, default="")
    location = serializers.CharField(max_length=120)
    start_time = serializers.DateTimeField()
    end_time = serializers.DateTimeField()
    capacity = serializers.IntegerField(min_value=1, max_value=2147483647)
    status = serializers.ChoiceField(choices=EVENT_STATUSES, required=False)


class ManagerEventQuerySerializer(serializers.Serializer):
    museum_id = serializers.IntegerField(min_value=1, required=False)
    status = serializers.ChoiceField(choices=EVENT_STATUSES, required=False, allow_blank=True)
    keyword = serializers.CharField(max_length=150, required=False, allow_blank=True)


class ManagerRegistrationQuerySerializer(serializers.Serializer):
    event_id = serializers.IntegerField(min_value=1)
    checked_in = serializers.BooleanField(required=False, allow_null=True, default=None)
    keyword = serializers.CharField(max_length=150, required=False, allow_blank=True)
