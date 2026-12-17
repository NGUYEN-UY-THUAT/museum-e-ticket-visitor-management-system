"""Sự kiện & đăng ký tham dự (khớp EventService ở frontend, sơ đồ trạng thái uml/src/11_state_su_kien.puml)."""
from datetime import datetime

from django.utils import timezone

from apps.core import emails
from apps.core.exceptions import BusinessError, NotFound
from apps.core.store import Repository
from apps.core.utils import random_code

events = Repository("events")
registrations = Repository("event_registrations")


def _dt(value):
    if not value:
        return None
    dt = value if isinstance(value, datetime) else datetime.fromisoformat(value)
    return timezone.make_aware(dt) if timezone.is_naive(dt) else dt


def present(e):
    """Trạng thái tính theo thời gian (trừ khi đã hủy) + số chỗ còn lại."""
    if e["status"] != "cancelled":
        now = timezone.now()
        start, end = _dt(e["start_time"]), _dt(e["end_time"])
        e["status"] = "finished" if end and now >= end else ("ongoing" if start and now >= start else "upcoming")
    e["remaining"] = max(0, e["capacity"] - e["registered"])
    return e


def list_events(status=None, museum_id=None):
    rows = [present(e) for e in events.all()]
    if status:
        rows = [e for e in rows if e["status"] == status]
    if museum_id:
        rows = [e for e in rows if e.get("museum_id") == int(museum_id)]
    return sorted(rows, key=lambda e: e["start_time"])


def get_event(pk):
    e = events.get(pk)
    if not e:
        raise NotFound("Không tìm thấy sự kiện")
    return present(e)


def register(data):
    """Đăng ký tham dự: kiểm tra sự kiện còn nhận đăng ký, còn chỗ, email chưa đăng ký."""
    with events.atomic():
        e = get_event(data["event_id"])
        n = data["attendees"]
        if e["status"] != "upcoming":
            raise BusinessError("Sự kiện không còn nhận đăng ký")
        if registrations.exists(event_id=e["id"], email=data["email"]):
            raise BusinessError("Email này đã đăng ký sự kiện")
        if e["registered"] + n > e["capacity"]:
            raise BusinessError(f"Chỉ còn {e['capacity'] - e['registered']} chỗ")
        reg = registrations.create({
            "event_id": e["id"], "full_name": data["full_name"], "email": data["email"], "phone": data["phone"],
            "attendees": n, "code": random_code("EV", 6, lambda c: registrations.exists(code=c)), "checked_in": 0,
        })
        events.update(e["id"], {"registered": e["registered"] + n})
    emails.send(reg["email"], f"Xác nhận đăng ký: {e['title']}",
                f"Xin chào {reg['full_name']},\n\nMã đăng ký: {reg['code']}\nSự kiện: {e['title']}\n"
                f"Thời gian: {e['start_time'].replace('T', ' ')}\nĐịa điểm: {e['location']}\nSố người: {n}\n")
    reg["event_title"] = e["title"]
    return reg


def find_registration(code):
    reg = registrations.first(code=code.strip().upper())
    if not reg:
        raise NotFound("Không tìm thấy mã đăng ký")
    reg["event_title"] = get_event(reg["event_id"])["title"]
    return reg


def cancel_registration(code, email):
    """Khách hủy đăng ký (cần đúng email đã đăng ký), trả lại chỗ."""
    with events.atomic():
        reg = find_registration(code)
        if reg["email"] != email.strip().lower():
            raise BusinessError("Email không khớp với mã đăng ký")
        e = get_event(reg["event_id"])
        if e["status"] != "upcoming":
            raise BusinessError("Sự kiện đã diễn ra hoặc đã hủy, không thể hủy đăng ký")
        registrations.delete(reg["id"])
        events.update(e["id"], {"registered": max(0, e["registered"] - reg["attendees"])})
    return {"success": True}
