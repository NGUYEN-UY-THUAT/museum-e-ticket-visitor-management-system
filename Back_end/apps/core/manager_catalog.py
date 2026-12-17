"""Catalog management using the same repositories as visitor APIs."""
from django.conf import settings
from rest_framework import serializers
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from apps.core.exceptions import BusinessError, NotFound
from apps.core.manager_auth import ManagerAuthentication, IsManager
from apps.core.utils import parse_date, today, js_weekday
from apps.museums.services import museums, get_museum
from apps.tickets import services as ticket_service
from apps.tickets.serializers import AvailabilityQuerySerializer

types = ticket_service.ticket_types
slots = ticket_service.time_slots


class MuseumSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=150)
    city_code = serializers.CharField(max_length=50)
    category_code = serializers.CharField(max_length=50)
    address = serializers.CharField(max_length=255)
    description = serializers.CharField(required=False, allow_blank=True, default="")
    open_time = serializers.TimeField()
    close_time = serializers.TimeField()
    open_days = serializers.ListField(child=serializers.IntegerField(min_value=0, max_value=6), allow_empty=False)
    min_price = serializers.IntegerField(min_value=0, max_value=9999999999, default=0)
    slot_capacity = serializers.IntegerField(min_value=1, default=60)
    image_url = serializers.URLField(max_length=2048, required=False, allow_blank=True, default="")
    latitude = serializers.FloatField(min_value=-90, max_value=90, default=0)
    longitude = serializers.FloatField(min_value=-180, max_value=180, default=0)
    status = serializers.ChoiceField(choices=["open", "closed"], default="open")

    def validate_open_days(self, value):
        return sorted(set(value))


class TicketTypeSerializer(serializers.Serializer):
    museum_id = serializers.IntegerField(min_value=1, allow_null=True, default=None)
    name = serializers.CharField(max_length=80)
    price = serializers.IntegerField(min_value=0, max_value=9999999999)
    description = serializers.CharField(max_length=200, allow_blank=True, default="")
    active = serializers.BooleanField(default=True)


class SlotSerializer(serializers.Serializer):
    museum_id = serializers.IntegerField(min_value=1)
    date = serializers.DateField()
    slot = serializers.ChoiceField(choices=settings.MUSEUM["TIME_SLOTS"])
    capacity = serializers.IntegerField(min_value=1)
    locked = serializers.BooleanField(default=False)


def read_row(repo, pk):
    row = repo.get(pk)
    if row is None:
        raise NotFound("Không tìm thấy dữ liệu")
    return row


def validated(cls, request, old=None):
    s = cls(data=request.data, partial=old is not None)
    s.is_valid(raise_exception=True)
    return {**(old or {}), **s.validated_data}


def invalid_method(request, pk):
    return (request.method == "POST" and pk is not None or
            request.method in ("PUT", "PATCH", "DELETE") and pk is None)


def method_error():
    return Response({"message": "Phương thức không hợp lệ"}, status=405)


@api_view(["GET", "POST", "PUT", "PATCH", "DELETE"])
@authentication_classes([ManagerAuthentication])
@permission_classes([IsManager])
def museum_admin(request, pk=None):
    if invalid_method(request, pk):
        return method_error()
    with museums.atomic():
        old = read_row(museums, pk) if pk is not None else None
        if request.method == "GET":
            return Response(old if old is not None else sorted(museums.all(), key=lambda r: r["id"]))
        if request.method == "DELETE":
            # Preserve historical references and stop new bookings.
            return Response(museums.update(pk, {"status": "closed"}))
        data = validated(MuseumSerializer, request, old)
        for key in ("open_time", "close_time"):
            if hasattr(data[key], "strftime"):
                data[key] = data[key].strftime("%H:%M")
        if data["open_time"] >= data["close_time"]:
            raise BusinessError("Giờ mở cửa phải trước giờ đóng cửa")
        if old:
            default = int(old.get("slot_capacity") or settings.MUSEUM["DEFAULT_SLOT_CAPACITY"])
            old_days = sorted(set(old.get("open_days") or []))
            if data["slot_capacity"] < default or data["open_days"] != old_days:
                for t in ticket_service.tickets.filter(museum_id=pk):
                    day = parse_date(t["visit_date"])
                    slot = t.get("time_slot")
                    if day < today() or t["status"] not in ticket_service.HOLDING_STATUSES:
                        continue
                    # chỉ chặn khi ngày vốn đang mở cửa bị đóng lại mà đã có vé
                    if js_weekday(day) in old_days and js_weekday(day) not in data["open_days"]:
                        raise BusinessError("Ngày mở cửa mới xung đột với vé đã đặt")
                    if slot and not slots.first(museum_id=pk, date=day.isoformat(), slot=slot):
                        if ticket_service.booked_count(pk, day, slot) > data["slot_capacity"]:
                            raise BusinessError("Sức chứa mới nhỏ hơn số khách đã đặt")
            return Response(museums.update(pk, data))
        data.update(rating=0, review_count=0, badge_label="", badge_icon="")
        return Response(museums.create(data), status=201)


@api_view(["GET", "POST", "PUT", "PATCH", "DELETE"])
@authentication_classes([ManagerAuthentication])
@permission_classes([IsManager])
def ticket_type_admin(request, pk=None):
    if invalid_method(request, pk):
        return method_error()
    with types.atomic():
        old = read_row(types, pk) if pk is not None else None
        if request.method == "GET":
            return Response(old if old is not None else sorted(types.all(), key=lambda r: r["id"]))
        if request.method == "DELETE":
            return Response(types.update(pk, {"active": 0}))
        data = validated(TicketTypeSerializer, request, old)
        if data.get("museum_id") is not None:
            get_museum(data["museum_id"])
        if old and data.get("museum_id") != old.get("museum_id"):
            if ticket_service.tickets.exists(ticket_type_id=pk):
                raise BusinessError("Không đổi bảo tàng của loại vé đã được sử dụng")
        data["active"] = int(data["active"])
        return Response(types.create(data), status=201) if old is None else Response(types.update(pk, data))


@api_view(["GET", "POST", "PUT", "PATCH", "DELETE"])
@authentication_classes([ManagerAuthentication])
@permission_classes([IsManager])
def slot_admin(request, pk=None):
    if invalid_method(request, pk):
        return method_error()
    with slots.atomic():
        old = read_row(slots, pk) if pk is not None else None
        if request.method == "GET":
            if old is not None:
                return Response(old)
            s = AvailabilityQuerySerializer(data=request.query_params)
            s.is_valid(raise_exception=True)
            p = s.validated_data
            return Response(ticket_service.availability(p["museum_id"], p["start"], p["end"]))
        if request.method == "DELETE":
            museum = get_museum(old["museum_id"])
            day = parse_date(old["date"])
            if day < today():
                raise BusinessError("Không chỉnh sửa khung giờ trong quá khứ")
            default = int(museum.get("slot_capacity") or settings.MUSEUM["DEFAULT_SLOT_CAPACITY"])
            if default < ticket_service.booked_count(museum["id"], day, old["slot"]):
                raise BusinessError("Sức chứa mặc định nhỏ hơn số khách đã đặt")
            slots.delete(pk)
            return Response(status=204)
        data = validated(SlotSerializer, request, old)
        day = parse_date(data["date"]) if isinstance(data["date"], str) else data["date"]
        if day < today():
            raise BusinessError("Không chỉnh sửa khung giờ trong quá khứ")
        get_museum(data["museum_id"])
        data["date"] = day.isoformat()
        key = {k: data[k] for k in ("museum_id", "date", "slot")}
        if old and any(old[k] != v for k, v in key.items()):
            raise BusinessError("Không đổi định danh khung giờ")
        if old is None and slots.exists(**key):
            raise BusinessError("Khung giờ đã có điều chỉnh")
        if data["capacity"] < ticket_service.booked_count(data["museum_id"], day, data["slot"]):
            raise BusinessError("Sức chứa nhỏ hơn số khách đã đặt")
        data["locked"] = int(data["locked"])
        return Response(slots.create(data), status=201) if old is None else Response(slots.update(pk, data))
