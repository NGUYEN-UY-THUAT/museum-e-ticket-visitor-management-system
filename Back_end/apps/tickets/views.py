from django.http import HttpResponse, JsonResponse
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from apps.core.exceptions import NotFound
from apps.core.qr import make_qr

from . import services
from .serializers import (AvailabilityQuerySerializer, BookingSerializer, LookupOtpSerializer, PaySerializer,
                          TicketRequestSerializer)


def with_qr(request, t):
    t["qr_url"] = request.build_absolute_uri(f"/api/tickets/{t['code']}/qr")
    return t


@api_view(["GET"])
def ticket_types(request):
    """GET /api/ticket-types?museum_id= — loại vé đang bán."""
    return Response(services.list_types(request.query_params.get("museum_id")))


@api_view(["GET"])
def time_slots(request):
    """GET /api/time-slots?museum_id=1&date=2026-12-10 (hoặc &from=&to=) — sức chứa còn lại từng khung giờ."""
    q = AvailabilityQuerySerializer(data=request.query_params)
    q.is_valid(raise_exception=True)
    p = q.validated_data
    return Response(services.availability(p["museum_id"], p["start"], p["end"]))


@api_view(["GET", "POST"])
def tickets(request):
    """GET  /api/tickets?code= — tra cứu vé bằng mã (email / SĐT: dùng /api/tickets/lookup/otp + /api/tickets/lookup)
    POST /api/tickets — đặt vé, trả về vé kèm mã vé và qr_url."""
    if request.method == "GET":
        p = request.query_params
        rows = services.lookup(code=p.get("code", ""), email=p.get("email", ""), phone=p.get("phone", ""))
        return Response([with_qr(request, t) for t in rows])
    s = BookingSerializer(data=request.data)
    s.is_valid(raise_exception=True)
    t = services.book(s.validated_data, customer=getattr(request.user, "customer", None))
    return Response(with_qr(request, t), status=status.HTTP_201_CREATED)


@api_view(["POST"])
def lookup_otp(request):
    """POST /api/tickets/lookup/otp {contact: email hoặc SĐT} — gửi OTP tới email đặt vé"""
    s = LookupOtpSerializer(data=request.data)
    s.is_valid(raise_exception=True)
    return Response(services.request_lookup_otp(s.validated_data["contact"]))


@api_view(["POST"])
def lookup_verify(request):
    """POST /api/tickets/lookup {contact, otp} — đúng OTP thì trả danh sách vé"""
    s = LookupOtpSerializer(data=request.data)
    s.is_valid(raise_exception=True)
    rows = services.verify_lookup(s.validated_data["contact"], s.validated_data.get("otp", ""))
    return Response([with_qr(request, t) for t in rows])


@api_view(["GET"])
def ticket_by_code(request, code):
    """GET /api/tickets/code/<mã vé>"""
    return Response(with_qr(request, services.present(services.get_by_code(code))))


@api_view(["POST"])
def ticket_pay(request, code):
    """POST /api/tickets/<mã vé>/pay — thanh toán giả lập: pending -> paid."""
    s = PaySerializer(data=request.data)
    s.is_valid(raise_exception=True)
    return Response(with_qr(request, services.pay(code, s.validated_data["method"])))


@api_view(["POST"])
def ticket_cancel(request, code):
    """POST /api/tickets/<mã vé>/cancel — hủy đơn chưa thanh toán."""
    return Response(services.cancel_unpaid(code))


def ticket_qr(request, code):
    """GET /api/tickets/<mã vé>/qr[?format=svg] — ảnh mã QR của vé."""
    try:
        t = services.get_by_code(code)
    except NotFound as e:
        return JsonResponse({"message": str(e.detail)}, status=404)
    body, content_type = make_qr(t["code"], fmt=request.GET.get("format", "png"))
    resp = HttpResponse(body, content_type=content_type)
    resp["Cache-Control"] = "public, max-age=86400"
    return resp


@api_view(["GET", "POST"])
def ticket_requests(request):
    """GET  /api/ticket-requests?ticket_code=&status= — các yêu cầu của 1 vé
    POST /api/ticket-requests — gửi yêu cầu đổi giờ / hủy vé."""
    if request.method == "GET":
        code = request.query_params.get("ticket_code", "")
        if not code:
            return Response({"message": "Thiếu mã vé (ticket_code)"}, status=400)
        return Response(services.list_requests(code, request.query_params.get("status")))
    s = TicketRequestSerializer(data=request.data)
    s.is_valid(raise_exception=True)
    return Response(services.create_request(s.validated_data), status=status.HTTP_201_CREATED)
