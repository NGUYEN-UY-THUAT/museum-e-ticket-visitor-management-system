"""Xác thực cán bộ (bảng users) bằng JWT: header Authorization: Bearer <token>.

Token cán bộ mang claim "staff_id" và "role" (staff | manager | admin), tách hẳn với token khách
(claim "customer_id", role "customer"). Phía quản lý (apps/core/manager_auth.py) đọc cùng hai claim này,
nên token lấy từ POST /api/auth/login dùng được cho cả API quản lý khi tài khoản có role "manager"."""
from rest_framework.authentication import BaseAuthentication, get_authorization_header
from rest_framework.permissions import BasePermission
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import AccessToken

from apps.core.store import Repository

users = Repository("users")
STAFF_ROLES = ("staff", "manager", "admin")


class StaffUser:
    """Đối tượng gắn vào request.user khi cán bộ đã đăng nhập."""

    is_authenticated = True

    def __init__(self, row):
        self.user = row
        self.id = row["id"]
        self.role = row.get("role")


def is_usable(row):
    """Tài khoản còn dùng được: đúng vai trò cán bộ, chưa bị khóa."""
    return bool(row) and row.get("role") in STAFF_ROLES and row.get("is_active") in (True, 1) and row.get("status", "active") != "locked"


def issue_token(user):
    token = AccessToken()
    token["staff_id"] = user["id"]
    token["role"] = user["role"]
    return str(token)


class StaffJWTAuthentication(BaseAuthentication):
    def authenticate(self, request):
        header = get_authorization_header(request).split()
        if len(header) != 2 or header[0].lower() != b"bearer":
            return None
        try:
            token = AccessToken(header[1].decode())
            if token.get("role") not in STAFF_ROLES or not token.get("staff_id"):
                return None
            row = users.get(int(token["staff_id"]))
        except (TokenError, UnicodeError, ValueError, TypeError):
            return None
        if not is_usable(row):
            return None  # tài khoản bị khóa sau khi đăng nhập thì token cũ hết tác dụng
        return StaffUser(row), token

    def authenticate_header(self, request):
        return 'Bearer realm="api"'


class IsStaff(BasePermission):
    """Mọi cán bộ (staff, manager, admin) đều dùng được nghiệp vụ tại cổng và quầy."""

    message = "Vui lòng đăng nhập tài khoản cán bộ"

    def has_permission(self, request, view):
        return isinstance(request.user, StaffUser)
