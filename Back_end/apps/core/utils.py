"""Hàm tiện ích dùng chung."""
import math
import secrets
import string
import unicodedata
from datetime import date, datetime

from django.conf import settings
from django.utils import timezone

ALPHABET = string.ascii_uppercase + string.digits


def random_code(prefix, length, exists):
    """Sinh mã ngẫu nhiên không trùng, ví dụ TK7A1X9QZ2 (vé) hoặc EV1K2L3M (đăng ký sự kiện)."""
    while True:
        code = prefix + "".join(secrets.choice(ALPHABET) for _ in range(length))
        if not exists(code):
            return code


def normalize_text(text):
    """Bỏ dấu tiếng Việt, chữ thường: dùng cho tìm kiếm (giống Helpers.normalizeText ở frontend)."""
    text = str(text or "").replace("đ", "d").replace("Đ", "D")
    text = unicodedata.normalize("NFD", text)
    return "".join(c for c in text if unicodedata.category(c) != "Mn").lower().strip()


def distance_km(lat1, lng1, lat2, lng2):
    """Khoảng cách Haversine (km)."""
    r = math.radians
    a = math.sin(r(lat2 - lat1) / 2) ** 2 + math.cos(r(lat1)) * math.cos(r(lat2)) * math.sin(r(lng2 - lng1) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(a))


def today():
    return timezone.localdate()


def now_iso():
    return timezone.localtime().isoformat(timespec="seconds")


def parse_date(value):
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value)[:10])


def hours_until_open(visit_date):
    """Số giờ từ bây giờ đến 08:00 ngày tham quan (mốc tính đổi / hủy vé)."""
    open_at = timezone.make_aware(
        datetime.combine(parse_date(visit_date), datetime.min.time()).replace(hour=settings.MUSEUM["OPEN_HOUR"])
    )
    return (open_at - timezone.now()).total_seconds() / 3600


def refund_rate(hours_left):
    for min_hours, rate in settings.MUSEUM["REFUND_RULES"]:
        if hours_left >= min_hours:
            return rate
    return 0


def time_to_minutes(value):
    h, m = str(value or "00:00").split(":")[:2]
    return int(h) * 60 + int(m)


def js_weekday(d):
    """Thứ theo kiểu JavaScript (0 = Chủ nhật ... 6 = Thứ bảy), khớp cột museums.open_days."""
    return (d.weekday() + 1) % 7
