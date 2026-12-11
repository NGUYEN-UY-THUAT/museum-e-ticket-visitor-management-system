"""Nghiệp vụ bảo tàng: tìm kiếm, lọc, sắp xếp, phân trang (khớp MuseumService ở frontend)."""
from django.conf import settings
from django.utils import timezone

from apps.core.exceptions import NotFound
from apps.core.store import Repository
from apps.core.utils import distance_km, js_weekday, normalize_text, time_to_minutes

museums = Repository("museums")


def is_open_now(m, now=None):
    now = now or timezone.localtime()
    if js_weekday(now.date()) not in (m.get("open_days") or []):
        return False
    mins = now.hour * 60 + now.minute
    return time_to_minutes(m.get("open_time")) <= mins < time_to_minutes(m.get("close_time"))


def is_open_on(m, day):
    """Bảo tàng có mở cửa ngày `day` không (theo open_days và trạng thái)."""
    return m.get("status", "open") == "open" and js_weekday(day) in (m.get("open_days") or [])


def get_museum(pk):
    m = museums.get(pk)
    if not m:
        raise NotFound("Không tìm thấy bảo tàng")
    return m


def search(keyword="", city="", type="", sort="popular", open_now=False, lat=None, lng=None, page=1, page_size=6):
    q = normalize_text(keyword)
    items = [
        m for m in museums.all()
        if (not city or m["city_code"] == city)
        and (not type or m["category_code"] == type)
        and (not open_now or is_open_now(m))
        and (not q or q in normalize_text(f"{m['name']} {m['description']} {m['address']}"))
    ]
    if lat is not None and lng is not None:
        for m in items:
            m["distance_km"] = round(distance_km(lat, lng, m["latitude"], m["longitude"]), 1)

    if sort == "rating":
        items.sort(key=lambda m: (-m["rating"], -m["review_count"]))
    elif sort == "price-asc":
        items.sort(key=lambda m: m["min_price"])
    elif sort == "distance" and lat is not None:
        items.sort(key=lambda m: m["distance_km"])
    else:  # popular
        items.sort(key=lambda m: -m["review_count"])

    total = len(items)
    total_pages = max(1, -(-total // page_size))
    start = (page - 1) * page_size
    for m in items:
        m["open_now"] = is_open_now(m)
    return {"items": items[start:start + page_size], "total": total, "page": page, "pageSize": page_size, "totalPages": total_pages}


def stats():
    return {"partner_count": settings.MUSEUM["PARTNER_COUNT"], "museum_count": len(museums.all())}
