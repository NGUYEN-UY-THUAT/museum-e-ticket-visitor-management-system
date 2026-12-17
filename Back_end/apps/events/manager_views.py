from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from apps.core.manager_auth import ManagerAuthentication, IsManager
from . import services, manager_services
from .manager_serializers import (
    ManagerEventSerializer, ManagerEventQuerySerializer, ManagerRegistrationQuerySerializer,
)


@api_view(["GET", "POST"])
@authentication_classes([ManagerAuthentication])
@permission_classes([IsManager])
def event_list(request):
    if request.method == "GET":
        s = ManagerEventQuerySerializer(data=request.query_params)
        s.is_valid(raise_exception=True)
        return Response(manager_services.list_events(s.validated_data))
    s = ManagerEventSerializer(data=request.data)
    s.is_valid(raise_exception=True)
    return Response(manager_services.save_event(s.validated_data), status=201)


@api_view(["GET", "PUT", "PATCH", "DELETE"])
@authentication_classes([ManagerAuthentication])
@permission_classes([IsManager])
def event_detail(request, pk):
    if request.method == "GET":
        return Response(services.get_event(pk))
    if request.method == "DELETE":
        manager_services.delete_event(pk)
        return Response(status=204)
    s = ManagerEventSerializer(data=request.data, partial=True)
    s.is_valid(raise_exception=True)
    return Response(manager_services.save_event(s.validated_data, pk))


@api_view(["GET"])
@authentication_classes([ManagerAuthentication])
@permission_classes([IsManager])
def registrations(request):
    s = ManagerRegistrationQuerySerializer(data=request.query_params)
    s.is_valid(raise_exception=True)
    return Response(manager_services.list_registrations(s.validated_data))
