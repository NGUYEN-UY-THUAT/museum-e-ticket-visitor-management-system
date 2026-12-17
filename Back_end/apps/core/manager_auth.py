"""Manager permission contract for integration with staff login.
Only signed staff access tokens of active manager/admin records are accepted.
The staff team owns token issuance; this module creates no default accounts.
"""
from rest_framework.authentication import BaseAuthentication, get_authorization_header
from rest_framework.permissions import BasePermission
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import AccessToken
from apps.core.store import Repository

users = Repository("users")
MANAGER_ROLES = ("manager", "admin")


class ManagerUser:
    is_authenticated = True

    def __init__(self, row):
        self.id = row["id"]


class ManagerAuthentication(BaseAuthentication):
    def authenticate(self, request):
        header = get_authorization_header(request).split()
        if len(header) != 2 or header[0].lower() != b"bearer":
            return None
        try:
            token = AccessToken(header[1].decode())
            if token.get("role") not in MANAGER_ROLES or not token.get("staff_id"):
                return None
            row = users.get(int(token["staff_id"]))
        except (TokenError, UnicodeError, ValueError, TypeError, KeyError):
            return None
        if not row or row.get("role") not in MANAGER_ROLES:
            return None
        if row.get("is_active", row.get("active")) not in (True, 1):
            return None
        if row.get("status", "active") == "locked":
            return None
        return ManagerUser(row), token

    def authenticate_header(self, request):
        return 'Bearer realm="api"'


class IsManager(BasePermission):
    message = "Chỉ quản lý được thực hiện thao tác này"

    def has_permission(self, request, view):
        return isinstance(request.user, ManagerUser)
