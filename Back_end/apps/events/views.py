from django.http import HttpResponse, JsonResponse
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from apps.core.exceptions import NotFound
from apps.core.qr import make_qr

from . import services
from .serializers import CancelRegistrationSerializer, RegistrationSerializer


@api_view(["GET"])
def event_list(request):
    """GET /api/events?status=upcoming&museum_id="""
    p = request.query_params
    return Response(services.list_events(p.get("status"), p.get("museum_id")))


@api_view(["GET"])
def event_detail(request, pk):
    """GET /api/events/<id>"""
    return Response(services.get_event(pk))


@api_view(["POST"])
def register(request):
    """POST /api/event-registrations — đăng ký tham dự, trả về mã đăng ký (EV...) và qr_url."""
    s = RegistrationSerializer(data=request.data)
    s.is_valid(raise_exception=True)
    reg = services.register(s.validated_data)
    reg["qr_url"] = request.build_absolute_uri(f"/api/event-registrations/{reg['code']}/qr")
    return Response(reg, status=status.HTTP_201_CREATED)


@api_view(["GET"])
def registration_detail(request, code):
    """GET /api/event-registrations/<mã>"""
    reg = services.find_registration(code)
    reg["qr_url"] = request.build_absolute_uri(f"/api/event-registrations/{reg['code']}/qr")
    return Response(reg)


@api_view(["POST"])
def registration_cancel(request, code):
    """POST /api/event-registrations/<mã>/cancel {email}"""
    s = CancelRegistrationSerializer(data=request.data)
    s.is_valid(raise_exception=True)
    return Response(services.cancel_registration(code, s.validated_data["email"]))


def registration_qr(request, code):
    """GET /api/event-registrations/<mã>/qr — mã QR điểm danh sự kiện."""
    try:
        reg = services.find_registration(code)
    except NotFound as e:
        return JsonResponse({"message": str(e.detail)}, status=404)
    body, content_type = make_qr(reg["code"], fmt=request.GET.get("format", "png"))
    return HttpResponse(body, content_type=content_type)
