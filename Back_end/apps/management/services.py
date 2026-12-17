"""Nghiệp vụ khu quản trị còn thiếu sau PR #5: thống kê, tài khoản cán bộ, khảo sát, cấu hình chung."""
import secrets
from collections import defaultdict

from django.contrib.auth.hashers import make_password

from apps.core import emails
from apps.core.exceptions import BusinessError, NotFound
from apps.core.store import KeyValue, Repository
from apps.surveys import services as survey_services
from apps.tickets import services as ticket_services

users = Repository("users")
tickets = Repository("tickets")
events = Repository("events")
groups = Repository("visitor_groups")
surveys = Repository("surveys")
settings_store = KeyValue("settings")

CRITERIA = ("overall", "exhibits", "staff", "facilities")
ROLES = ("admin", "manager", "staff")
SETTING_KEYS = ("museum_name", "address", "hotline", "email", "open_time", "close_time", "closed_day",
                "slot_capacity", "daily_capacity")


def _date(value):
    return str(value or "")[:10]


# ---------------------------------------------------------------- Thống kê
def survey_summary(rows):
    n = len(rows)
    res = {"count": n}
    for k in CRITERIA:
        vals = [int(r[k]) for r in rows if r.get(k) not in (None, "")]
        res[k] = round(sum(vals) / len(vals), 2) if vals else 0
    res["satisfied"] = round(sum(1 for r in rows if int(r.get("overall") or 0) >= 4) / n, 4) if n else 0
    return res


def statistics(date_from=None, date_to=None, museum_id=None):
    """Cùng cấu trúc với StatisticsService.overview ở frontend (chế độ mock)."""
    f, t = (str(date_from) if date_from else ""), (str(date_to) if date_to else "")

    def in_range(d):
        d = _date(d)
        return (not f or d >= f) and (not t or d <= t)

    def same_museum(row):
        return not museum_id or int(row.get("museum_id") or 0) == int(museum_id)

    valid = [x for x in tickets.all() if same_museum(x) and in_range(x["visit_date"]) and x["status"] in ("paid", "used")]
    by_day = defaultdict(int)
    for x in valid:
        by_day[_date(x["visit_date"])] += int(x["quantity"])
    by_type = []
    for tp in sorted(ticket_services.ticket_types.all(), key=lambda r: r["id"]):
        rows = [x for x in valid if int(x["ticket_type_id"]) == int(tp["id"])]
        by_type.append({"id": tp["id"], "name": tp["name"], "visitors": sum(int(x["quantity"]) for x in rows),
                        "revenue": sum(int(x["total"]) for x in rows)})
    evs = [e for e in events.all() if same_museum(e) and in_range(e["start_time"])]
    grs = [g for g in groups.all() if same_museum(g) and in_range(g["visit_date"])]
    svs = [s for s in surveys.all() if same_museum(s) and in_range(s["created_at"])]
    return {
        "from": f, "to": t,
        "revenue": sum(int(x["total"]) for x in valid),
        "tickets": len(valid),
        "visitors": sum(int(x["quantity"]) for x in valid),
        "checkedIn": sum(int(x["quantity"]) for x in valid if x["status"] == "used"),
        "events": len(evs),
        "eventRegistrations": sum(int(e.get("registered") or 0) for e in evs),
        "groups": len(grs),
        "groupVisitors": sum(int(g["size"]) for g in grs if g["status"] != "rejected"),
        "survey": survey_summary(svs),
        "byDay": [{"date": d, "visitors": v} for d, v in sorted(by_day.items())],
        "byType": by_type,
    }


# ---------------------------------------------------------------- Khảo sát
def list_surveys(museum_id=None, date_from=None, date_to=None):
    rows = surveys.all()
    if museum_id:
        rows = [r for r in rows if int(r.get("museum_id") or 0) == int(museum_id)]
    if date_from:
        rows = [r for r in rows if _date(r["created_at"]) >= str(date_from)]
    if date_to:
        rows = [r for r in rows if _date(r["created_at"]) <= str(date_to)]
    return sorted(rows, key=lambda r: r["id"], reverse=True)


def save_survey_config(data):
    keys = {q["key"] for q in survey_services.DEFAULT_CONFIG["questions"]}
    for q in data["questions"]:
        if q.get("key") not in keys:
            raise BusinessError(f"Câu hỏi không hợp lệ: {q.get('key')}")
        if not str(q.get("title") or "").strip():
            raise BusinessError("Nội dung câu hỏi không được để trống")
    survey_services.config_store.update(data)
    return survey_services.get_config()


# ---------------------------------------------------------------- Cấu hình chung
def get_settings():
    data = settings_store.get()
    return {k: data.get(k) for k in SETTING_KEYS}


def save_settings(data):
    settings_store.update({k: v for k, v in data.items() if k in SETTING_KEYS})
    return get_settings()


# ---------------------------------------------------------------- Tài khoản cán bộ
def public_user(u):
    return {k: v for k, v in u.items() if k != "password_hash"}


def get_user(pk):
    u = users.get(pk)
    if not u:
        raise NotFound("Không tìm thấy tài khoản")
    return u


def list_users(keyword=None, role=None):
    rows = users.all()
    if role:
        rows = [u for u in rows if u.get("role") == role]
    if keyword:
        k = keyword.strip().lower()
        rows = [u for u in rows if k in f"{u.get('username', '')} {u.get('full_name', '')} {u.get('email', '')}".lower()]
    return [public_user(u) for u in sorted(rows, key=lambda r: r["id"])]


def _check_unique(data, pk=None):
    for field, label in (("username", "Tên đăng nhập"), ("email", "Email")):
        value = str(data.get(field) or "").strip().lower()
        if value and any(str(u.get(field) or "").lower() == value and u["id"] != pk for u in users.all()):
            raise BusinessError(f"{label} đã được dùng cho tài khoản khác")


def create_user(data):
    _check_unique(data)
    u = users.create({
        "username": data["username"].strip(), "password_hash": make_password(data["password"]),
        "full_name": data["full_name"].strip(), "email": data.get("email", "").strip().lower(),
        "phone": data.get("phone", ""), "role": data.get("role", "staff"),
        "is_active": 1, "status": "active", "last_login": None,
    })
    return public_user(u)


def update_user(pk, data, me_id):
    u = get_user(pk)
    if pk == me_id and (data.get("status") == "locked" or (data.get("role") and data["role"] != u["role"])):
        raise BusinessError("Không thể tự khóa hoặc tự đổi vai trò của chính mình")
    if u.get("role") == "admin" and (data.get("status") == "locked" or data.get("role", "admin") != "admin"):
        others = [x for x in users.all() if x["id"] != pk and x.get("role") == "admin" and x.get("status") != "locked"]
        if not others:
            raise BusinessError("Phải còn ít nhất một quản trị viên đang hoạt động")
    _check_unique(data, pk)
    changes = {k: v for k, v in data.items() if k in ("full_name", "email", "phone", "role", "status")}
    if "email" in changes:
        changes["email"] = changes["email"].strip().lower()
    if data.get("password"):
        changes["password_hash"] = make_password(data["password"])
    return public_user(users.update(pk, changes)) if changes else public_user(u)


def reset_password(pk):
    """Đặt mật khẩu tạm và gửi email cho cán bộ; trả mật khẩu tạm để quản trị viên báo trực tiếp nếu email lỗi."""
    u = get_user(pk)
    temp = "Bt" + secrets.token_urlsafe(6)
    users.update(pk, {"password_hash": make_password(temp)})
    sent = emails.send(u.get("email"), "Mật khẩu tạm khu vực cán bộ",
                       f"Xin chào {u.get('full_name') or u.get('username')},\n\n"
                       f"Mật khẩu tạm của tài khoản {u.get('username')} là: {temp}\n"
                       "Vui lòng đăng nhập và đổi mật khẩu sớm.")
    return {"success": True, "temp_password": temp, "email_sent": sent}
