"""Xác thực khách tham quan bằng JWT (header: Authorization: Bearer <token>).

Khách (bảng customers) tách riêng với cán bộ (bảng users) nên token mang claim "customer_id".
Token sai / hết hạn / không phải token khách thì coi như chưa đăng nhập (API công khai vẫn chạy);
API cần đăng nhập dùng permission IsCustomer -> trả 401."""
from rest_framework.authentication import BaseAuthentication, get_authorization_header
from rest_framework.permissions import BasePermission
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import AccessToken

from apps.core.store import Repository

customers = Repository("customers")


class CustomerUser:
    """Đối tượng gắn vào request.user khi khách đã đăng nhập."""

    is_authenticated = True

    def __init__(self, customer):
        self.customer = customer
        self.id = customer["id"]


def issue_token(customer):
    token = AccessToken()
    token["customer_id"] = customer["id"]
    token["role"] = "customer"
    return str(token)


class CustomerJWTAuthentication(BaseAuthentication):
    def authenticate(self, request):
        header = get_authorization_header(request).split()
        if len(header) != 2 or header[0].lower() != b"bearer":
            return None
        try:
            token = AccessToken(header[1].decode())
        except (TokenError, UnicodeDecodeError):
            return None
        if token.get("role") != "customer":
            return None
        customer = customers.get(token["customer_id"])
        if not customer:
            return None
        return CustomerUser(customer), token

    def authenticate_header(self, request):
        return 'Bearer realm="api"'


class IsCustomer(BasePermission):
    message = "Vui lòng đăng nhập tài khoản khách"

    def has_permission(self, request, view):
        return isinstance(request.user, CustomerUser)
