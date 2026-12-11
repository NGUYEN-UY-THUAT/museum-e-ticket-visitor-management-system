from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from . import services
from .serializers import ContactMessageSerializer


@api_view(["POST"])
def contact_messages(request):
    """POST /api/contact-messages — gửi tin nhắn hỗ trợ."""
    s = ContactMessageSerializer(data=request.data)
    s.is_valid(raise_exception=True)
    return Response(services.send_message(s.validated_data), status=status.HTTP_201_CREATED)
