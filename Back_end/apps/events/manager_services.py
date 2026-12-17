"""Manager operations on the same event data used by visitor registration."""
import re
from django.utils import timezone
from apps.core.exceptions import BusinessError, NotFound
from apps.core.utils import normalize_text
from apps.museums.services import get_museum
from . import services


def list_events(filters):
    rows = services.list_events(filters.get("status"), filters.get("museum_id"))
    keyword = normalize_text(filters.get("keyword"))
    if keyword:
        rows = [e for e in rows if keyword in normalize_text(
            f"{e['title']} {e['location']} {e.get('description', '')}")]
    return rows


def save_event(data, pk=None):
    with services.events.atomic():
        old = services.events.get(pk) if pk is not None else None
        if pk is not None and old is None:
            raise NotFound("Không tìm thấy sự kiện")
        merged = {**(old or {}), **data}
        museum = get_museum(merged["museum_id"])
        start = services._dt(merged["start_time"])
        end = services._dt(merged["end_time"])
        if end <= start:
            raise BusinessError("Thời gian kết thúc phải sau thời gian bắt đầu")
        now = timezone.now()
        if old is None and start <= now:
            raise BusinessError("Sự kiện mới phải bắt đầu trong tương lai")
        registered = max(int((old or {}).get("registered", 0)), sum(
            reg["attendees"] for reg in services.registrations.filter(event_id=pk)
        )) if old else 0
        if merged["capacity"] < registered:
            raise BusinessError("Sức chứa không được nhỏ hơn số người đã đăng ký")
        if old and registered and museum["id"] != old["museum_id"]:
            raise BusinessError("Không đổi bảo tàng khi đã có người đăng ký")
        if old and registered and (start != services._dt(old["start_time"]) or
                                   end != services._dt(old["end_time"])):
            raise BusinessError("Không đổi lịch khi đã có người đăng ký; cần xử lý đăng ký trước")
        if old and old["status"] == "cancelled" and data.get("status", "cancelled") != "cancelled":
            raise BusinessError("Không mở lại sự kiện đã hủy; hãy tạo sự kiện mới")
        # Active status is derived from time; only cancellation is a manual transition.
        status = "cancelled" if merged.get("status") == "cancelled" else (
            "finished" if now >= end else "ongoing" if now >= start else "upcoming")
        if old is None and status == "cancelled":
            raise BusinessError("Không tạo sự kiện ở trạng thái đã hủy")
        if old and status == "cancelled" and services.present(dict(old))["status"] == "finished":
            raise BusinessError("Không hủy sự kiện đã kết thúc")
        # Keep the existing local datetime string format used by datetime-local inputs.
        payload = {
            "museum_id": museum["id"], "title": merged["title"],
            "description": merged.get("description", ""), "location": merged["location"],
            "start_time": timezone.localtime(start).replace(tzinfo=None).isoformat(timespec="seconds"),
            "end_time": timezone.localtime(end).replace(tzinfo=None).isoformat(timespec="seconds"),
            "capacity": merged["capacity"], "registered": registered, "status": status,
        }
        result = services.events.update(pk, payload) if old else services.events.create(payload)
        return services.present(result)


def delete_event(pk):
    """Only remove events with no registrations; otherwise preserve history."""
    with services.events.atomic():
        event = services.get_event(pk)
        if event["registered"] or services.registrations.exists(event_id=pk):
            raise BusinessError("Sự kiện đã có đăng ký; hãy chuyển trạng thái sang đã hủy")
        services.events.delete(pk)


EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def list_registrations(filters):
    event = services.get_event(filters["event_id"])
    rows = services.registrations.filter(event_id=event["id"])
    checked_in = filters.get("checked_in")
    if checked_in is not None:
        rows = [r for r in rows if bool(r.get("checked_in")) == checked_in]

    raw_keyword = (filters.get("keyword") or "").strip()

    if EMAIL_RE.match(raw_keyword):
        rows = [
            r for r in rows
            if str(r.get("email") or "").strip().casefold()
            == raw_keyword.casefold()
        ]
    else:
        keyword = normalize_text(raw_keyword)
        if keyword:
            rows = [r for r in rows if keyword in normalize_text(
                f"{r.get('full_name', '')} {r.get('email', '')} {r.get('code', '')} {r.get('phone', '')}")]
    return sorted(rows, key=lambda r: r["id"], reverse=True)
