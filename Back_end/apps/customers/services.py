"""Tài khoản khách tham quan: đăng ký, đăng nhập (email/SĐT hoặc Google), quên mật khẩu bằng OTP, hồ sơ.
Khớp CustomerService ở frontend. Mật khẩu chỉ lưu dạng băm (password_hash)."""
import secrets

from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password
from django.core.cache import cache

from apps.core import emails
from apps.core.exceptions import BusinessError, NotFound
from apps.core.store import Repository

from .authentication import issue_token

customers = Repository("customers")
RULES = settings.MUSEUM
OTP_MAX_ATTEMPTS = 5


def public(c):
    """Bỏ trường nhạy cảm trước khi trả về frontend."""
    return {k: v for k, v in c.items() if k not in ("password_hash", "google_id")}


def session(c):
    return {"token": issue_token(c), "customer": public(c)}


def find_by_account(account):
    a = str(account).strip()
    if "@" in a:
        return customers.first(email=a.lower())
    return customers.first(phone=a.replace(" ", ""))


def register(data):
    if customers.exists(email=data["email"]):
        raise BusinessError("Email này đã được đăng ký")
    if customers.exists(phone=data["phone"]):
        raise BusinessError("Số điện thoại này đã được đăng ký")
    c = customers.create({
        "full_name": data["full_name"], "email": data["email"], "phone": data["phone"],
        "password_hash": make_password(data["password"]), "google_id": None,
    })
    return session(c)


def login(account, password):
    c = find_by_account(account)
    if not c or not c.get("password_hash") or not check_password(password, c["password_hash"]):
        raise BusinessError("Sai email / số điện thoại hoặc mật khẩu")
    return session(c)


def login_with_google(id_token):
    """Kiểm tra id_token do Google Identity Services cấp (cần GOOGLE_CLIENT_ID và thư viện google-auth)."""
    client_id = RULES["GOOGLE_CLIENT_ID"]
    if not client_id:
        raise BusinessError("Đăng nhập Google chưa được cấu hình (GOOGLE_CLIENT_ID)")
    try:
        from google.auth.transport import requests as google_requests
        from google.oauth2 import id_token as google_id_token
    except ImportError:
        raise BusinessError("Server chưa cài thư viện google-auth (pip install google-auth requests)")
    try:
        info = google_id_token.verify_oauth2_token(id_token, google_requests.Request(), client_id)
    except ValueError:
        raise BusinessError("Phiên đăng nhập Google không hợp lệ")
    email = info["email"].lower()
    c = customers.first(google_id=info["sub"]) or customers.first(email=email)
    if c:
        if not c.get("google_id"):
            c = customers.update(c["id"], {"google_id": info["sub"]})
    else:
        c = customers.create({"full_name": info.get("name") or email.split("@")[0], "email": email, "phone": "",
                              "password_hash": None, "google_id": info["sub"]})
    return session(c)


def request_reset(email):
    """Bước 1 quên mật khẩu: sinh OTP 6 số, lưu cache 10 phút, gửi email."""
    c = customers.first(email=email)
    if not c:
        raise NotFound("Không tìm thấy tài khoản với email này")
    otp = f"{secrets.randbelow(900000) + 100000}"
    cache.set(f"otp:{email}", {"otp": otp, "attempts": 0}, RULES["OTP_TTL_SECONDS"])
    emails.send(email, "Mã xác nhận đặt lại mật khẩu",
                f"Mã xác nhận của bạn là {otp}. Mã có hiệu lực trong {RULES['OTP_TTL_SECONDS'] // 60} phút.")
    result = {"success": True, "message": "Đã gửi mã xác nhận tới email"}
    if settings.DEBUG:
        result["demo_otp"] = otp  # chỉ để chạy thử khi chưa có SMTP
    return result


def reset_password(email, otp, password):
    key = f"otp:{email}"
    saved = cache.get(key)
    if not saved:
        raise BusinessError("Mã xác nhận đã hết hạn, vui lòng gửi lại")
    if saved["otp"] != otp.strip():
        saved["attempts"] += 1
        if saved["attempts"] >= OTP_MAX_ATTEMPTS:
            cache.delete(key)
            raise BusinessError("Nhập sai quá nhiều lần, vui lòng gửi lại mã")
        cache.set(key, saved, RULES["OTP_TTL_SECONDS"])
        raise BusinessError("Mã xác nhận không đúng")
    c = customers.first(email=email)
    if not c:
        raise NotFound("Không tìm thấy tài khoản")
    customers.update(c["id"], {"password_hash": make_password(password)})
    cache.delete(key)
    return {"success": True}


def update_profile(customer, data):
    if data.get("phone") and data["phone"] != customer["phone"] and customers.exists(phone=data["phone"]):
        raise BusinessError("Số điện thoại này đã được dùng cho tài khoản khác")
    return public(customers.update(customer["id"], {k: v for k, v in data.items() if k in ("full_name", "phone")}))


def change_password(customer, old_password, new_password):
    if customer.get("password_hash") and not check_password(old_password, customer["password_hash"]):
        raise BusinessError("Mật khẩu hiện tại không đúng")
    customers.update(customer["id"], {"password_hash": make_password(new_password)})
    return {"success": True}
