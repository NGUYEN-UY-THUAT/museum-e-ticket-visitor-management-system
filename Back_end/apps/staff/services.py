"""Nghiệp vụ của cán bộ tại cổng và quầy vé:
- Đăng nhập cán bộ (bảng users).
- Soát vé QR tại cổng, ghi lịch sử vào bảng checkins.
- Duyệt / từ chối đoàn khách, xác nhận đoàn đã vào cổng (uml/src/10_state_doan_khach.puml).
- Tại quầy: thu tiền vé chờ thanh toán, đổi ngày / khung giờ, hủy vé + hoàn tiền,
  duyệt / từ chối yêu cầu đổi giờ / hủy vé khách gửi online (bảng ticket_requests).

Quy định đổi / hủy giống phía khách (policies.html#refund): đổi giờ trước >= 24h; hủy trước >= 48h hoàn 100%,
24-48h hoàn 50%, < 24h không hoàn. Hủy tại quầy vẫn tính tỉ lệ hoàn theo đúng quy định."""
import re

from django.conf import settings
from django.contrib.auth.hashers import check_password

from apps.core import emails
from apps.core.exceptions import BusinessError, NotFound
from apps.core.store import Repository
from apps.core.utils import hours_until_open, now_iso, parse_date, refund_rate, today
from apps.museums.services import get_museum, is_open_on
from apps.tickets import services as ticket_services

from .authentication import is_usable, issue_token

users = Repository("users")
tickets = Repository("tickets")
checkins = Repository("checkins")
ticket_requests = Repository("ticket_requests")
groups = Repository("visitor_groups")
RULES = settings.MUSEUM

CODE_RE = re.compile(r"TK[A-Z0-9]{4,}")
CHECKIN_MESSAGES = {
    "not_found": "Không tìm thấy vé",
    "used": "Vé đã được sử dụng",
    "cancelled": "Vé đã bị hủy",
    "unpaid": "Vé chưa thanh toán",
    "wrong_date": "Vé không dùng cho hôm nay",
}


# ---------------------------------------------------------------- Đăng nhập
def public_user(u):
    """Bỏ mật khẩu băm trước khi trả về frontend."""
    return {k: v for k, v in u.items() if k != "password_hash"}


def login(account, password):
    """Đăng nhập bằng tên đăng nhập hoặc email. Trả về {token, user} như AuthService.login của frontend."""
    key = str(account or "").strip().lower()
    user = next((u for u in users.all()
                 if key and key in ((u.get("username") or "").lower(), (u.get("email") or "").lower())), None)
    if not user or not user.get("password_hash") or not check_password(password, user["password_hash"]):
        raise BusinessError("Sai tên đăng nhập hoặc mật khẩu")
    if user.get("status") == "locked" or user.get("is_active") not in (True, 1):
        raise BusinessError("Tài khoản cán bộ này đã bị khóa, vui lòng liên hệ quản trị viên")
    if not is_usable(user):
        raise BusinessError("Tài khoản không có quyền vào khu vực cán bộ")
    user = users.update(user["id"], {"last_login": now_iso()})
    return {"token": issue_token(user), "user": public_user(user)}


# ---------------------------------------------------------------- Soát vé tại cổng
def extract_code(raw):
    """Nội dung QR có thể là mã vé (TK...) hoặc đường dẫn chứa mã vé."""
    text = str(raw or "").strip().upper()
    found = CODE_RE.search(text)
    return found.group(0) if found else text


def scan(raw_code, gate, staff):
    """Soát 1 vé: kiểm tra trạng thái + ngày tham quan, hợp lệ thì chuyển vé sang "used".
    Lần soát nào (kể cả không hợp lệ) cũng ghi vào checkins để thống kê lượt vào và tra soát."""
    code = extract_code(raw_code)
    if not code:
        raise BusinessError("Vui lòng quét hoặc nhập mã vé")
    with tickets.atomic():  # 2 cổng quét cùng 1 vé cùng lúc: chỉ 1 lượt được vào
        t = tickets.first(code=code)
        if t:
            t = ticket_services.refresh_status(t)
        if not t:
            result = "not_found"
        elif t["status"] == "used":
            result = "used"
        elif t["status"] == "cancelled":
            result = "cancelled"
        elif t["status"] == "pending":
            result = "unpaid"
        elif t["status"] == "expired" or parse_date(t["visit_date"]) != today():
            result = "wrong_date"
        else:
            result = "ok"
            t = tickets.update(t["id"], {"status": "used", "used_at": now_iso()})
        log = checkins.create({"ticket_id": t["id"] if t else None, "code": code[:20], "gate": gate or "",
                               "checked_by": staff["id"], "result": result, "checked_at": now_iso()})

    if result == "ok":
        message = f"Hợp lệ - {t['quantity']} khách"
    elif result == "used":
        message = f"Vé đã được sử dụng lúc {t.get('used_at') or ''}".strip()
    elif result == "wrong_date":
        message = f"Vé dành cho ngày {t['visit_date']}"
    else:
        message = CHECKIN_MESSAGES[result]
    return {"ok": result == "ok", "result": result, "message": message,
            "ticket": ticket_services.present(t) if t else None, "checkin": log}


def list_checkins(day=None, gate="", result=""):
    """Lịch sử soát vé, mới nhất trước. Mặc định là hôm nay."""
    day = (parse_date(day) if day else today()).isoformat()
    names = {u["id"]: u.get("full_name") or u.get("username") for u in users.all()}
    rows = []
    for c in checkins.filter(checked_at=lambda v: str(v or "").startswith(day)):
        if (gate and c.get("gate") != gate) or (result and c.get("result") != result):
            continue
        rows.append({**c, "staff_name": names.get(c.get("checked_by"), "")})
    return sorted(rows, key=lambda c: (c.get("checked_at") or "", c["id"]), reverse=True)


def checkin_summary(day=None):
    """Số lượt soát / số khách đã vào trong ngày (cho màn hình cổng)."""
    rows = list_checkins(day)
    ok = [c for c in rows if c["result"] == "ok"]
    visitors = 0
    for c in ok:
        t = tickets.get(c["ticket_id"]) if c.get("ticket_id") else None
        visitors += t["quantity"] if t else 0
    return {"date": (parse_date(day) if day else today()).isoformat(), "scans": len(rows),
            "valid": len(ok), "invalid": len(rows) - len(ok), "visitors": visitors}


# ---------------------------------------------------------------- Đoàn khách
def notify(to, subject, body):
    """Email báo khách / trưởng đoàn (chưa cấu hình SMTP thì in ra terminal). Không có email thì bỏ qua."""
    if to:
        emails.send(to, subject, body)


def get_group(pk):
    g = groups.get(pk)
    if not g:
        raise NotFound("Không tìm thấy đoàn khách")
    return g


def list_groups(status="", day="", keyword=""):
    rows = groups.all()
    if status:
        rows = [g for g in rows if g["status"] == status]
    if day:
        rows = [g for g in rows if g["visit_date"] == parse_date(day).isoformat()]
    if keyword:
        k = keyword.strip().lower()
        rows = [g for g in rows if any(k in str(g.get(f) or "").lower() for f in ("group_name", "leader_name", "phone", "email"))]
    # chờ duyệt lên đầu, rồi theo ngày tham quan gần nhất
    return sorted(rows, key=lambda g: (g["status"] != "pending", g["visit_date"], g["id"]))


def approve_group(pk, staff, note=""):
    """Duyệt đoàn: chỉ đoàn đang chờ, ngày tham quan chưa qua, bảo tàng mở cửa và khung giờ còn đủ chỗ."""
    g = get_group(pk)
    if g["status"] != "pending":
        raise BusinessError("Chỉ duyệt được đoàn đang chờ duyệt")
    day = parse_date(g["visit_date"])
    if day < today():
        raise BusinessError("Ngày tham quan của đoàn đã qua, không thể duyệt")
    museum = get_museum(g["museum_id"])
    slot = g.get("time_slot")
    if slot:
        capacity, locked, _ = ticket_services.slot_capacity(museum, day, slot)
        if locked:
            raise BusinessError(f"Khung giờ {slot} đang tạm khóa")
        others = sum(x["size"] for x in groups.filter(museum_id=g["museum_id"], visit_date=g["visit_date"],
                                                      time_slot=slot, status="approved"))
        remaining = capacity - ticket_services.booked_count(museum["id"], day, slot) - others
        if g["size"] > remaining:
            raise BusinessError(f"Khung giờ {slot} chỉ còn {max(0, remaining)} chỗ, không đủ cho đoàn {g['size']} khách")
    g = groups.update(g["id"], {"status": "approved", "approved_by": staff["id"], "processed_at": now_iso(),
                                "staff_note": note or ""})
    notify(g["email"], f"Đã duyệt lịch tham quan của đoàn {g['group_name']}",
           f"Xin chào {g['leader_name']},\n\nBảo tàng đã duyệt lịch tham quan cho đoàn \"{g['group_name']}\" ({g['size']} khách) "
           f"ngày {g['visit_date']} {g.get('time_slot') or ''}.\n{note or ''}\n")
    return g


def reject_group(pk, staff, reason):
    g = get_group(pk)
    if g["status"] != "pending":
        raise BusinessError("Chỉ từ chối được đoàn đang chờ duyệt")
    if not str(reason or "").strip():
        raise BusinessError("Vui lòng nhập lý do từ chối")
    g = groups.update(g["id"], {"status": "rejected", "approved_by": staff["id"], "processed_at": now_iso(),
                                "staff_note": reason.strip()})
    notify(g["email"], f"Chưa thể nhận đoàn {g['group_name']}",
           f"Xin chào {g['leader_name']},\n\nRất tiếc bảo tàng chưa thể nhận đoàn \"{g['group_name']}\" ngày {g['visit_date']}.\n"
           f"Lý do: {g['staff_note']}\nVui lòng liên hệ hotline hoặc đăng ký ngày khác.\n")
    return g


def checkin_group(pk, staff, gate=""):
    """Đoàn đã duyệt đến cổng đúng ngày -> "visited"."""
    g = get_group(pk)
    if g["status"] == "visited":
        raise BusinessError("Đoàn này đã vào cổng")
    if g["status"] != "approved":
        raise BusinessError("Đoàn chưa được duyệt")
    if g["visit_date"] != today().isoformat():
        raise BusinessError(f"Đoàn đăng ký tham quan ngày {g['visit_date']}")
    return groups.update(g["id"], {"status": "visited", "visited_at": now_iso()})


def update_group(pk, data):
    """Sửa thông tin đoàn chưa tham quan / chưa bị từ chối. Đổi ngày tham quan phải đúng ngày mở cửa."""
    g = get_group(pk)
    if g["status"] not in ("pending", "approved"):
        raise BusinessError("Chỉ sửa được đoàn đang chờ duyệt hoặc đã duyệt")
    changes = {k: v for k, v in data.items() if k in ("group_name", "leader_name", "phone", "email", "size", "visit_date",
                                                      "time_slot", "guide_required", "note")}
    if "visit_date" in changes:
        day = changes["visit_date"]
        if day.isoformat() != g["visit_date"]:
            if day < today():
                raise BusinessError("Ngày tham quan không được ở quá khứ")
            if not is_open_on(get_museum(g["museum_id"]), day):
                raise BusinessError("Bảo tàng không mở cửa vào ngày đã chọn")
        changes["visit_date"] = day.isoformat()
    if "guide_required" in changes:
        changes["guide_required"] = int(changes["guide_required"])
    if "time_slot" in changes:
        changes["time_slot"] = changes["time_slot"] or None
    return groups.update(g["id"], changes)


# ---------------------------------------------------------------- Tại quầy: bán vé, thu tiền, đổi giờ, hủy vé
def list_tickets(status="", day="", keyword=""):
    """Danh sách vé cho trang quản trị (mới nhất trước), lọc theo trạng thái / ngày tham quan / từ khóa."""
    rows = tickets.all()
    if status:
        rows = [t for t in rows if t["status"] == status]
    if day:
        rows = [t for t in rows if t["visit_date"] == parse_date(day).isoformat()]
    if keyword:
        k = keyword.strip().lower()
        rows = [t for t in rows if any(k in str(t.get(f) or "").lower() for f in ("code", "customer_name", "email", "phone"))]
    return [ticket_services.present(t) for t in sorted(rows, key=lambda t: -t["id"])]


def counter_sell(data, staff):
    """Bán vé tại quầy: kiểm tra chỗ như đặt online, khách trả tiền ngay -> vé "paid", payment_method "counter"."""
    t = ticket_services.book({**data, "payment_method": "counter", "status": ""})
    return counter_pay(t["code"], staff)


def counter_pay(code, staff):
    """Khách đặt online chọn "thanh toán tại quầy" (hoặc vừa mua tại quầy): cán bộ thu tiền -> vé "paid"."""
    t = ticket_services.refresh_status(ticket_services.get_by_code(code))
    if t["status"] != "pending":
        raise BusinessError("Vé không ở trạng thái chờ thanh toán")
    t = tickets.update(t["id"], {"status": "paid", "payment_method": "counter", "paid_at": now_iso()})
    if t.get("email"):
        ticket_services.send_ticket_email(t)
    return ticket_services.present(t)


def _paid_ticket(code):
    t = ticket_services.refresh_status(ticket_services.get_by_code(code))
    if t["status"] != "paid":
        raise BusinessError("Chỉ vé đã thanh toán và chưa sử dụng mới được đổi / hủy")
    return t


def _apply_change(t, new_day, new_slot):
    if new_day.isoformat() == t["visit_date"] and new_slot == t.get("time_slot"):
        raise BusinessError("Ngày và khung giờ mới trùng với vé hiện tại")
    if hours_until_open(t["visit_date"]) < RULES["CHANGE_MIN_HOURS"]:
        raise BusinessError(f"Chỉ đổi ngày / khung giờ trước ít nhất {RULES['CHANGE_MIN_HOURS']} giờ")
    ticket_services.ensure_bookable(get_museum(t["museum_id"]), new_day, new_slot, t["quantity"], exclude_ticket_id=t["id"])
    return tickets.update(t["id"], {"visit_date": new_day.isoformat(), "time_slot": new_slot})


def _refund_of(t):
    rate = refund_rate(hours_until_open(t["visit_date"]))
    return rate, int(t["total"] * rate)


def _pending_request(t):
    return ticket_requests.first(ticket_id=t["id"], status="pending")


def counter_change(code, new_day, new_slot, staff, note=""):
    """Khách đến quầy xin đổi ngày / khung giờ: đổi ngay và lưu lại 1 yêu cầu đã duyệt để tra soát."""
    t = _paid_ticket(code)
    if _pending_request(t):
        raise BusinessError("Vé này đang có một yêu cầu chờ xử lý, hãy duyệt hoặc từ chối yêu cầu đó trước")
    with tickets.atomic():
        old_day, old_slot = t["visit_date"], t.get("time_slot")
        t = _apply_change(t, new_day, new_slot)
        req = ticket_requests.create({
            "ticket_id": t["id"], "ticket_code": t["code"], "customer_name": t["customer_name"], "type": "change",
            "new_visit_date": t["visit_date"], "new_time_slot": new_slot, "fee": 0,
            "note": note or f"Đổi tại quầy (từ {old_day} {old_slot or ''})".strip(),
            "status": "approved", "processed_by": staff["id"], "processed_at": now_iso(),
        })
    return {"ticket": ticket_services.present(t), "request": req}


def counter_cancel(code, staff, reason="", refund_method="cash"):
    """Khách đến quầy xin hủy vé: hủy ngay, hoàn tiền theo quy định (lưu số tiền hoàn trong ticket_requests)."""
    t = _paid_ticket(code)
    if _pending_request(t):
        raise BusinessError("Vé này đang có một yêu cầu chờ xử lý, hãy duyệt hoặc từ chối yêu cầu đó trước")
    rate, amount = _refund_of(t)
    with tickets.atomic():
        t = tickets.update(t["id"], {"status": "cancelled"})
        req = ticket_requests.create({
            "ticket_id": t["id"], "ticket_code": t["code"], "customer_name": t["customer_name"], "type": "cancel",
            "reason": reason or "Hủy tại quầy", "refund_method": refund_method or "cash",
            "refund_rate": rate, "refund_amount": amount,
            "status": "approved", "processed_by": staff["id"], "processed_at": now_iso(),
        })
    return {"ticket": ticket_services.present(t), "request": req}


# ---------------------------------------------------------------- Duyệt yêu cầu đổi giờ / hủy vé (khách gửi online)
def list_requests(status="", type=""):
    rows = ticket_requests.all()
    if status:
        rows = [r for r in rows if r["status"] == status]
    if type:
        rows = [r for r in rows if r["type"] == type]
    return sorted(rows, key=lambda r: (r["status"] != "pending", -r["id"]))


def _get_pending_request(pk):
    r = ticket_requests.get(pk)
    if not r:
        raise NotFound("Không tìm thấy yêu cầu")
    if r["status"] != "pending":
        raise BusinessError("Yêu cầu này đã được xử lý")
    return r


def approve_request(pk, staff, note=""):
    """Đổi giờ: kiểm tra lại chỗ trống rồi cập nhật vé. Hủy: vé "cancelled", số tiền hoàn tính lại theo thời điểm duyệt
    nhưng không thấp hơn lúc khách gửi yêu cầu (khách không bị thiệt vì cán bộ duyệt chậm)."""
    r = _get_pending_request(pk)
    t = ticket_services.refresh_status(ticket_services.get_by_id(r["ticket_id"]))
    if t["status"] != "paid":
        raise BusinessError("Vé không còn ở trạng thái đã thanh toán, hãy từ chối yêu cầu này")
    done = {"status": "approved", "processed_by": staff["id"], "processed_at": now_iso(), "staff_note": note or ""}
    with tickets.atomic():
        if r["type"] == "change":
            t = _apply_change(t, parse_date(r["new_visit_date"]), r["new_time_slot"])
        else:
            rate, amount = _refund_of(t)
            if (r.get("refund_amount") or 0) > amount:
                rate, amount = r.get("refund_rate"), r["refund_amount"]
            t = tickets.update(t["id"], {"status": "cancelled"})
            done.update({"refund_rate": rate, "refund_amount": amount})
        r = ticket_requests.update(r["id"], done)
    if r["type"] == "change":
        text = f"Vé {t['code']} đã được đổi sang ngày {t['visit_date']} {t.get('time_slot') or ''}."
    else:
        text = f"Vé {t['code']} đã được hủy. Số tiền hoàn: {int(r.get('refund_amount') or 0):,} đ."
    notify(t["email"], f"Yêu cầu của vé {t['code']} đã được duyệt", f"Xin chào {t['customer_name']},\n\n{text}\n")
    return {"ticket": ticket_services.present(t), "request": r}


def reject_request(pk, staff, reason):
    r = _get_pending_request(pk)
    if not str(reason or "").strip():
        raise BusinessError("Vui lòng nhập lý do từ chối")
    r = ticket_requests.update(r["id"], {"status": "rejected", "processed_by": staff["id"], "processed_at": now_iso(),
                                         "staff_note": reason.strip()})
    t = ticket_services.get_by_id(r["ticket_id"])
    notify(t["email"], f"Yêu cầu của vé {t['code']} chưa được chấp nhận",
           f"Xin chào {t['customer_name']},\n\nYêu cầu {'đổi ngày / khung giờ' if r['type'] == 'change' else 'hủy vé'} của vé {t['code']} "
           f"chưa được chấp nhận.\nLý do: {r['staff_note']}\nVé của bạn vẫn giữ nguyên.\n")
    return r


# ---------------------------------------------------------------- Điểm danh khách dự sự kiện
event_registrations = Repository("event_registrations")
events = Repository("events")
EVENT_CODE_RE = re.compile(r"EV[A-Z0-9]{4,}")


def list_event_registrations(event_id, keyword=""):
    if not events.get(event_id):
        raise NotFound("Không tìm thấy sự kiện")
    rows = event_registrations.filter(event_id=event_id)
    k = str(keyword or "").strip().lower()
    if k:
        rows = [r for r in rows if k in f"{r.get('full_name', '')} {r.get('email', '')} {r.get('code', '')} {r.get('phone', '')}".lower()]
    return sorted(rows, key=lambda r: r["id"], reverse=True)


def event_checkin(raw_code, event_id):
    """Điểm danh 1 mã đăng ký cho sự kiện đang chọn: {ok, result, message, registration, event_title}."""
    text = str(raw_code or "").strip().upper()
    found = EVENT_CODE_RE.search(text)
    code = found.group(0) if found else text
    if not code:
        raise BusinessError("Vui lòng quét hoặc nhập mã đăng ký")
    with event_registrations.atomic():
        r = event_registrations.first(code=code)
        if not r:
            return {"ok": False, "result": "not_found", "message": f"Mã “{code}” không có trong hệ thống", "registration": None}
        ev = events.get(r["event_id"])
        if int(r["event_id"]) != int(event_id):
            return {"ok": False, "result": "other_event", "message": "Mã thuộc sự kiện khác",
                    "registration": r, "event_title": ev["title"] if ev else ""}
        if ev and ev.get("status") == "cancelled":
            return {"ok": False, "result": "cancelled", "message": "Sự kiện đã bị hủy", "registration": r}
        if r.get("checked_in") in (True, 1):
            return {"ok": False, "result": "already", "message": "Khách đã điểm danh trước đó", "registration": r}
        r = event_registrations.update(r["id"], {"checked_in": 1, "checked_in_at": now_iso()})
    return {"ok": True, "result": "ok", "message": "Điểm danh thành công", "registration": r}


def undo_event_checkin(pk):
    r = event_registrations.get(pk)
    if not r:
        raise NotFound("Không tìm thấy mã đăng ký")
    return event_registrations.update(pk, {"checked_in": 0, "checked_in_at": None})
