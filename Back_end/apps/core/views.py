from django.conf import settings
from django.http import JsonResponse
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .store import KeyValue

PUBLIC_SETTING_KEYS = ["museum_name", "address", "hotline", "email", "open_time", "close_time", "closed_day", "slot_capacity", "daily_capacity"]


def health(request):
    """Kiểm tra server đang chạy: GET /api/health"""
    return JsonResponse({"status": "ok", "data_backend": settings.DATA_BACKEND})


@api_view(["GET"])
def site_settings(request):
    """GET /api/settings — thông tin chung hiển thị ở trang khách (giờ mở cửa, hotline...)."""
    data = KeyValue("settings").get()
    return Response({k: data.get(k) for k in PUBLIC_SETTING_KEYS})


@api_view(["GET"])
def options(request):
    """GET /api/options — danh mục cố định: khung giờ, quy định đặt vé / hoàn vé."""
    m = settings.MUSEUM
    return Response({
        "time_slots": m["TIME_SLOTS"],
        "max_tickets_per_order": m["MAX_TICKETS_PER_ORDER"],
        "booking_days_ahead": m["BOOKING_DAYS_AHEAD"],
        "change_min_hours": m["CHANGE_MIN_HOURS"],
        "refund_rules": [{"min_hours": h, "rate": r} for h, r in m["REFUND_RULES"]],
        "group_min_size": m["GROUP_MIN_SIZE"],
        "group_max_size": m["GROUP_MAX_SIZE"],
    })
