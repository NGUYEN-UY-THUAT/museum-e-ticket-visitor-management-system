"""Định dạng lỗi thống nhất cho frontend: {"message": "...", "errors": {...}}.
Frontend (api.service.js) đọc json.message để hiển thị thông báo."""
from rest_framework import status
from rest_framework.exceptions import APIException, ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler


class BusinessError(APIException):
    """Vi phạm quy định nghiệp vụ (hết chỗ, quá hạn đổi vé...)."""

    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Yêu cầu không hợp lệ"


class NotFound(APIException):
    status_code = status.HTTP_404_NOT_FOUND
    default_detail = "Không tìm thấy dữ liệu"


def _first_message(detail):
    if isinstance(detail, dict):
        for value in detail.values():
            return _first_message(value)
    if isinstance(detail, list) and detail:
        return _first_message(detail[0])
    return str(detail)


def api_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None
    if isinstance(exc, ValidationError):
        body = {"message": _first_message(exc.detail), "errors": exc.detail}
    else:
        body = {"message": _first_message(response.data.get("detail", response.data) if isinstance(response.data, dict) else response.data)}
    return Response(body, status=response.status_code, headers={k: v for k, v in response.items()})
