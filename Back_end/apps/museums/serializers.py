from rest_framework import serializers

SORTS = ["popular", "rating", "price-asc", "distance"]


class MuseumQuerySerializer(serializers.Serializer):
    """Tham số GET /api/museums?keyword=&city=&type=&sort=&openNow=&lat=&lng=&page=&pageSize="""

    keyword = serializers.CharField(required=False, allow_blank=True, default="")
    city = serializers.CharField(required=False, allow_blank=True, default="")
    type = serializers.CharField(required=False, allow_blank=True, default="")
    sort = serializers.ChoiceField(choices=SORTS, required=False, default="popular")
    openNow = serializers.CharField(required=False, allow_blank=True, default="")
    lat = serializers.FloatField(required=False, min_value=-90, max_value=90)
    lng = serializers.FloatField(required=False, min_value=-180, max_value=180)
    page = serializers.IntegerField(required=False, min_value=1, default=1)
    pageSize = serializers.IntegerField(required=False, min_value=1, max_value=50, default=6)
    all = serializers.CharField(required=False, allow_blank=True, default="")

    def validate(self, data):
        for key in ("city", "type"):
            if data[key] == "all":
                data[key] = ""
        data["openNow"] = data["openNow"] in ("1", "true")
        data["all"] = data["all"] in ("1", "true")
        return data
