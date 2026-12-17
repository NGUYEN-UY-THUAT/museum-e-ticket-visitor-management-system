"""API quản trị bổ sung (cần token cán bộ có vai trò manager hoặc admin; quản lý tài khoản chỉ dành cho admin).

GET      /api/manager/statistics?from=&to=&museum_id=
GET      /api/manager/surveys?museum_id=&from=&to=
GET/PUT  /api/manager/survey-config
GET/PUT  /api/manager/settings
GET/POST /api/manager/users ; PUT /api/manager/users/<id> ; POST|PUT /api/manager/users/<id>/reset-password
"""
from rest_framework import status
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import BasePermission
from rest_framework.response import Response

from apps.core.manager_auth import IsManager, ManagerAuthentication
from apps.core.store import Repository
from apps.surveys import services as survey_services

from . import services
from .serializers import (SettingsSerializer, StatisticsQuerySerializer, SurveyConfigSerializer, UserCreateSerializer,
                          UserUpdateSerializer)


class IsAdmin(BasePermission):
    message = "Chỉ quản trị viên được quản lý tài khoản cán bộ"

    def has_permission(self, request, view):
        if not IsManager().has_permission(request, view):
            return False
        row = Repository("users").get(request.user.id)
        return bool(row) and row.get("role") == "admin"


def manager_api(methods, admin_only=False):
    def wrap(fn):
        fn = permission_classes([IsAdmin if admin_only else IsManager])(fn)
        fn = authentication_classes([ManagerAuthentication])(fn)
        return api_view(methods)(fn)
    return wrap


def valid(serializer_class, data, **kw):
    s = serializer_class(data=data, **kw)
    s.is_valid(raise_exception=True)
    return s.validated_data


@manager_api(["GET"])
def statistics(request):
    q = valid(StatisticsQuerySerializer, request.query_params)
    return Response(services.statistics(q.get("from"), q.get("to"), q.get("museum_id")))


@manager_api(["GET"])
def surveys(request):
    q = valid(StatisticsQuerySerializer, request.query_params)
    return Response(services.list_surveys(q.get("museum_id"), q.get("from"), q.get("to")))


@manager_api(["GET", "PUT"])
def survey_config(request):
    if request.method == "GET":
        return Response(survey_services.get_config())
    return Response(services.save_survey_config(valid(SurveyConfigSerializer, request.data)))


@manager_api(["GET", "PUT"])
def site_settings(request):
    if request.method == "GET":
        return Response(services.get_settings())
    return Response(services.save_settings(valid(SettingsSerializer, request.data, partial=True)))


@manager_api(["GET", "POST"], admin_only=True)
def users(request):
    if request.method == "GET":
        p = request.query_params
        return Response(services.list_users(p.get("keyword"), p.get("role")))
    return Response(services.create_user(valid(UserCreateSerializer, request.data)), status=status.HTTP_201_CREATED)


@manager_api(["GET", "PUT", "PATCH"], admin_only=True)
def user_detail(request, pk):
    if request.method == "GET":
        return Response(services.public_user(services.get_user(pk)))
    return Response(services.update_user(pk, valid(UserUpdateSerializer, request.data), request.user.id))


@manager_api(["POST", "PUT"], admin_only=True)
def user_reset_password(request, pk):
    return Response(services.reset_password(pk))
