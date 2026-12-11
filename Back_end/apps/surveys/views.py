from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from . import services
from .serializers import SurveySerializer


@api_view(["POST"])
def surveys(request):
    """POST /api/surveys — gửi phiếu khảo sát."""
    s = SurveySerializer(data=request.data)
    s.is_valid(raise_exception=True)
    return Response(services.submit(s.validated_data), status=status.HTTP_201_CREATED)


@api_view(["GET"])
def survey_config(request):
    """GET /api/survey-config — nội dung bộ câu hỏi hiển thị ở trang khảo sát."""
    return Response(services.get_config())
