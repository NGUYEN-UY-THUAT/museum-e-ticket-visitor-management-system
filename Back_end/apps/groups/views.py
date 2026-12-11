from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from . import services
from .serializers import GroupSerializer
from apps.tickets.serializers import clean_phone


@api_view(["GET", "POST"])
def groups(request):
    """GET  /api/groups?phone= | ?email= — trưởng đoàn tra cứu tình trạng duyệt
    POST /api/groups — gửi yêu cầu đặt vé đoàn (trạng thái pending)."""
    if request.method == "GET":
        phone = request.query_params.get("phone", "")
        return Response(services.lookup(clean_phone(phone) if phone else "", request.query_params.get("email", "")))
    s = GroupSerializer(data=request.data)
    s.is_valid(raise_exception=True)
    return Response(services.create_group(s.validated_data), status=status.HTTP_201_CREATED)
