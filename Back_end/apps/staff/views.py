"""API phía cán bộ tại cổng và quầy. Trừ đăng nhập, mọi API cần token cán bộ (Authorization: Bearer <token>)."""
from rest_framework import status
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from apps.tickets.views import with_qr

from . import services
from .authentication import IsStaff, StaffJWTAuthentication
from .serializers import (CounterCancelSerializer, CounterChangeSerializer, CounterSaleSerializer, EventCheckinSerializer,
                          GroupCheckinSerializer, GroupUpdateSerializer, LoginSerializer, NoteSerializer, ScanSerializer)


def valid(serializer_class, request):
    s = serializer_class(data=request.data)
    s.is_valid(raise_exception=True)
    return s.validated_data


def staff_api(methods):
    """@api_view + bắt buộc token cán bộ."""
    def wrap(fn):
        fn = permission_classes([IsStaff])(fn)
        fn = authentication_classes([StaffJWTAuthentication])(fn)
        return api_view(methods)(fn)
    return wrap


def me_of(request):
    return request.user.user


def with_ticket_qr(request, data):
    if data.get("ticket"):
        data["ticket"] = with_qr(request, data["ticket"])
    return data


# ---------------------------------------------------------------- Đăng nhập
@api_view(["POST"])
@authentication_classes([])
def login(request):
    """POST /api/auth/login {username, password} -> {token, user}"""
    d = valid(LoginSerializer, request)
    return Response(services.login(d["username"], d["password"]))


@staff_api(["GET"])
def me(request):
    """GET /api/auth/me -> thông tin cán bộ đang đăng nhập"""
    return Response(services.public_user(me_of(request)))


# ---------------------------------------------------------------- Soát vé tại cổng
@staff_api(["GET", "POST"])
def checkins(request):
    """GET  /api/staff/checkins?date=&gate=&result= — lịch sử soát vé (mặc định hôm nay)
    POST /api/staff/checkins {code, gate} — quét QR: {ok, result, message, ticket, checkin}"""
    if request.method == "GET":
        p = request.query_params
        return Response(services.list_checkins(p.get("date"), p.get("gate", ""), p.get("result", "")))
    d = valid(ScanSerializer, request)
    return Response(with_ticket_qr(request, services.scan(d["code"], d["gate"], me_of(request))))


@staff_api(["GET"])
def checkin_summary(request):
    """GET /api/staff/checkins/summary?date= — số lượt soát, hợp lệ, số khách đã vào"""
    return Response(services.checkin_summary(request.query_params.get("date")))


# ---------------------------------------------------------------- Đoàn khách
@staff_api(["GET"])
def groups(request):
    """GET /api/staff/groups?status=&date=&keyword="""
    p = request.query_params
    return Response(services.list_groups(p.get("status", ""), p.get("date", ""), p.get("keyword", "")))


@staff_api(["GET", "PUT", "PATCH"])
def group_detail(request, pk):
    """GET /api/staff/groups/<id>; PUT/PATCH — sửa thông tin đoàn"""
    if request.method == "GET":
        return Response(services.get_group(pk))
    s = GroupUpdateSerializer(data=request.data, partial=True)
    s.is_valid(raise_exception=True)
    return Response(services.update_group(pk, s.validated_data))


@staff_api(["POST"])
def group_approve(request, pk):
    """POST /api/staff/groups/<id>/approve {note}"""
    return Response(services.approve_group(pk, me_of(request), valid(NoteSerializer, request)["text"]))


@staff_api(["POST"])
def group_reject(request, pk):
    """POST /api/staff/groups/<id>/reject {reason}"""
    return Response(services.reject_group(pk, me_of(request), valid(NoteSerializer, request)["text"]))


@staff_api(["POST"])
def group_checkin(request, pk):
    """POST /api/staff/groups/<id>/checkin {gate} — đoàn vào cổng"""
    return Response(services.checkin_group(pk, me_of(request), valid(GroupCheckinSerializer, request)["gate"]))


# ---------------------------------------------------------------- Tại quầy
@staff_api(["GET", "POST"])
def staff_tickets(request):
    """GET  /api/staff/tickets?status=&date=&keyword= — danh sách vé
    POST /api/staff/tickets — bán vé tại quầy (thu tiền ngay)"""
    if request.method == "GET":
        p = request.query_params
        return Response([with_qr(request, t) for t in services.list_tickets(p.get("status", ""), p.get("date", ""), p.get("keyword", ""))])
    t = services.counter_sell(valid(CounterSaleSerializer, request), me_of(request))
    return Response(with_qr(request, t), status=status.HTTP_201_CREATED)


@staff_api(["POST"])
def ticket_pay(request, code):
    """POST /api/staff/tickets/<mã vé>/pay — thu tiền tại quầy"""
    return Response(with_qr(request, services.counter_pay(code, me_of(request))))


@staff_api(["POST"])
def ticket_change(request, code):
    """POST /api/staff/tickets/<mã vé>/change {new_visit_date, new_time_slot, note}"""
    d = valid(CounterChangeSerializer, request)
    return Response(with_ticket_qr(request, services.counter_change(code, d["new_visit_date"], d["new_time_slot"],
                                                                    me_of(request), d["note"])))


@staff_api(["POST"])
def ticket_cancel(request, code):
    """POST /api/staff/tickets/<mã vé>/cancel {reason, refund_method} — hủy vé + hoàn tiền theo quy định"""
    d = valid(CounterCancelSerializer, request)
    return Response(with_ticket_qr(request, services.counter_cancel(code, me_of(request), d["reason"], d["refund_method"])))


@staff_api(["GET"])
def ticket_requests(request):
    """GET /api/staff/ticket-requests?status=&type= — yêu cầu đổi giờ / hủy vé (chờ duyệt lên đầu)"""
    p = request.query_params
    return Response(services.list_requests(p.get("status", ""), p.get("type", "")))


@staff_api(["POST"])
def ticket_request_approve(request, pk):
    """POST /api/staff/ticket-requests/<id>/approve {note}"""
    return Response(with_ticket_qr(request, services.approve_request(pk, me_of(request), valid(NoteSerializer, request)["text"])))


@staff_api(["POST"])
def ticket_request_reject(request, pk):
    """POST /api/staff/ticket-requests/<id>/reject {reason}"""
    return Response(services.reject_request(pk, me_of(request), valid(NoteSerializer, request)["text"]), status=status.HTTP_200_OK)


# ---------------------------------------------------------------- Điểm danh sự kiện
@staff_api(["GET"])
def event_registrations(request):
    """GET /api/staff/event-registrations?event_id=&keyword= — danh sách đăng ký của 1 sự kiện"""
    p = request.query_params
    try:
        event_id = int(p.get("event_id", ""))
    except ValueError:
        raise ValidationError({"event_id": "Vui lòng chọn sự kiện"})
    return Response(services.list_event_registrations(event_id, p.get("keyword", "")))


@staff_api(["POST"])
def event_checkin(request):
    """POST /api/staff/event-checkins {code, event_id} — quét QR / nhập mã đăng ký"""
    d = valid(EventCheckinSerializer, request)
    return Response(services.event_checkin(d["code"], d["event_id"]))


@staff_api(["POST"])
def event_checkin_undo(request, pk):
    """POST /api/staff/event-registrations/<id>/undo-checkin — hoàn tác điểm danh"""
    return Response(services.undo_event_checkin(pk))
