from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from apps.tickets import services as ticket_services
from apps.tickets.views import with_qr

from . import services
from .authentication import IsCustomer
from .serializers import (ChangePasswordSerializer, EmailSerializer, GoogleSerializer, LoginSerializer,
                          ProfileSerializer, RegisterSerializer, ResetSerializer)


def valid(serializer_class, request):
    s = serializer_class(data=request.data)
    s.is_valid(raise_exception=True)
    return s.validated_data


@api_view(["POST"])
def register(request):
    """POST /api/customers/register {full_name, email, phone, password} -> {token, customer}"""
    return Response(services.register(valid(RegisterSerializer, request)), status=status.HTTP_201_CREATED)


@api_view(["POST"])
def login(request):
    """POST /api/customers/login {account, password} -> {token, customer}"""
    d = valid(LoginSerializer, request)
    return Response(services.login(d["account"], d["password"]))


@api_view(["POST"])
def google(request):
    """POST /api/customers/google {id_token} -> {token, customer}"""
    return Response(services.login_with_google(valid(GoogleSerializer, request)["id_token"]))


@api_view(["POST"])
def forgot_password(request):
    """POST /api/customers/forgot-password {email} — gửi OTP qua email."""
    return Response(services.request_reset(valid(EmailSerializer, request)["email"]))


@api_view(["POST"])
def reset_password(request):
    """POST /api/customers/reset-password {email, otp, password}"""
    d = valid(ResetSerializer, request)
    return Response(services.reset_password(d["email"], d["otp"], d["password"]))


@api_view(["GET", "PUT"])
@permission_classes([IsCustomer])
def me(request):
    """GET/PUT /api/customers/me — hồ sơ khách đang đăng nhập."""
    if request.method == "GET":
        return Response(services.public(request.user.customer))
    return Response(services.update_profile(request.user.customer, valid(ProfileSerializer, request)))


@api_view(["POST"])
@permission_classes([IsCustomer])
def change_password(request):
    """POST /api/customers/me/password {old_password, new_password}"""
    d = valid(ChangePasswordSerializer, request)
    return Response(services.change_password(request.user.customer, d.get("old_password", ""), d["new_password"]))


@api_view(["GET"])
@permission_classes([IsCustomer])
def my_tickets(request):
    """GET /api/customers/me/tickets — vé của tôi (theo tài khoản hoặc email đã đặt)."""
    return Response([with_qr(request, t) for t in ticket_services.tickets_of_customer(request.user.customer)])
