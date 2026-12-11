"""Nghiệp vụ vé điện tử phía khách tham quan:
loại vé, sức chứa khung giờ, đặt vé, thanh toán (giả lập), tra cứu, mã QR, yêu cầu đổi giờ / hủy vé.
Khớp TicketService, TimeSlotService ở frontend và sơ đồ trạng thái vé (uml/src/09_state_ve.puml)."""
from datetime import timedelta

from django.conf import settings

from apps.core import emails
from apps.core.exceptions import BusinessError, NotFound
from apps.core.store import Repository
from apps.core.utils import hours_until_open, now_iso, parse_date, random_code, refund_rate, today
from apps.museums.services import get_museum, is_open_on

ticket_types = Repository("ticket_types")
tickets = Repository("tickets")
time_slots = Repository("time_slots")
ticket_requests = Repository("ticket_requests")

# Trạng thái vé còn giữ chỗ trong khung giờ
HOLDING_STATUSES = ("pending", "paid", "used")
RULES = settings.MUSEUM


# ---------------------------------------------------------------- Loại vé
def list_types(museum_id=None):
    rows = ticket_types.filter(active=1)
    if museum_id:
        rows = [t for t in rows if t.get("museum_id") in (None, int(museum_id))]
    return sorted(rows, key=lambda t: t["id"])


def get_type(pk):
    t = ticket_types.get(pk)
    if not t or not t.get("active"):
        raise BusinessError("Loại vé không hợp lệ")
    return t


# ---------------------------------------------------------------- Sức chứa khung giờ
def slot_capacity(museum, day, slot):
    """Sức chứa + trạng thái khóa của 1 khung giờ: ô được cán bộ chỉnh (time_slots) hoặc mặc định của bảo tàng."""
    override = time_slots.first(museum_id=museum["id"], date=day.isoformat(), slot=slot)
    default = int(museum.get("slot_capacity") or RULES["DEFAULT_SLOT_CAPACITY"])
    if override:
        return int(override["capacity"]), bool(override.get("locked")), override["id"]
    return default, False, None


def booked_count(museum_id, day, slot, exclude_ticket_id=None):
    rows = tickets.filter(museum_id=int(museum_id), visit_date=day.isoformat(), time_slot=slot)
    return sum(t["quantity"] for t in rows if t["status"] in HOLDING_STATUSES and t["id"] != exclude_ticket_id)


def availability(museum_id, date_from, date_to):
    """Bảng sức chứa từng ngày × khung giờ (GET /api/time-slots). Tối đa 31 ngày."""
    museum = get_museum(museum_id)
    date_from, date_to = parse_date(date_from), parse_date(date_to)
    if date_to < date_from or (date_to - date_from).days > 30:
        raise BusinessError("Khoảng ngày không hợp lệ (tối đa 31 ngày)")
    cells, day = [], date_from
    while day <= date_to:
        closed = not is_open_on(museum, day)
        for slot in RULES["TIME_SLOTS"]:
            capacity, locked, override_id = slot_capacity(museum, day, slot)
            booked = 0 if closed else booked_count(museum["id"], day, slot)
            remaining = 0 if (closed or locked) else max(0, capacity - booked)
            cells.append({
                "date": day.isoformat(), "slot": slot, "capacity": capacity, "booked": booked,
                "remaining": remaining, "locked": locked, "closed": closed, "override_id": override_id,
                "level": "full" if remaining == 0 else ("busy" if booked / max(capacity, 1) >= 0.75 else "ok"),
            })
        day += timedelta(days=1)
    return cells


def ensure_bookable(museum, day, slot, quantity, exclude_ticket_id=None):
    """Kiểm tra ngày + khung giờ còn nhận khách. Dùng cho đặt vé, đổi giờ, đăng ký đoàn."""
    if day < today():
        raise BusinessError("Không thể chọn ngày trong quá khứ")
    if day > today() + timedelta(days=RULES["BOOKING_DAYS_AHEAD"]):
        raise BusinessError(f"Chỉ nhận đặt trước tối đa {RULES['BOOKING_DAYS_AHEAD']} ngày")
    if museum.get("status", "open") != "open":
        raise BusinessError("Bảo tàng đang tạm đóng cửa, chưa nhận đặt vé")
    if not is_open_on(museum, day):
        raise BusinessError("Bảo tàng không mở cửa vào ngày đã chọn")
    if not slot:
        return
    if slot not in RULES["TIME_SLOTS"]:
        raise BusinessError("Khung giờ không hợp lệ")
    capacity, locked, _ = slot_capacity(museum, day, slot)
    if locked:
        raise BusinessError("Khung giờ này đã tạm khóa, vui lòng chọn khung giờ khác")
    remaining = capacity - booked_count(museum["id"], day, slot, exclude_ticket_id)
    if quantity > remaining:
        raise BusinessError(f"Khung giờ {slot} chỉ còn {max(0, remaining)} chỗ")


# ---------------------------------------------------------------- Vé
def refresh_status(t):
    """Vé quá ngày tham quan mà chưa dùng -> hết hạn (expired)."""
    if t["status"] in ("pending", "paid") and parse_date(t["visit_date"]) < today():
        t = tickets.update(t["id"], {"status": "expired"})
    return t


def present(t):
    """Thêm thông tin hiển thị: tên loại vé, tên bảo tàng."""
    t = refresh_status(t)
    tt = ticket_types.get(t["ticket_type_id"])
    t["type_name"] = tt["name"] if tt else "Vé tham quan"
    try:
        t["museum_name"] = get_museum(t["museum_id"])["name"]
    except NotFound:
        t["museum_name"] = ""
    return t


def get_by_code(code):
    t = tickets.first(code=str(code).strip().upper())
    if not t:
        raise NotFound("Không tìm thấy vé")
    return t


def get_by_id(pk):
    t = tickets.get(pk)
    if not t:
        raise NotFound("Không tìm thấy vé")
    return t


def lookup(code="", email="", phone=""):
    """Tra cứu vé không cần tài khoản: theo mã vé, email hoặc số điện thoại."""
    if code:
        rows = tickets.filter(code=code.strip().upper())
    elif email:
        rows = tickets.filter(email=email.strip().lower())
    elif phone:
        rows = tickets.filter(phone=phone.replace(" ", ""))
    else:
        raise BusinessError("Nhập mã vé, email hoặc số điện thoại để tra cứu")
    return [present(t) for t in sorted(rows, key=lambda t: -t["id"])]


def tickets_of_customer(customer):
    rows = [t for t in tickets.all() if t.get("customer_id") == customer["id"] or t.get("email") == customer["email"]]
    return [present(t) for t in sorted(rows, key=lambda t: -t["id"])]


def book(data, customer=None):
    """Đặt vé. Server tự tính tổng tiền và sinh mã vé (không tin giá trị frontend gửi lên)."""
    museum = get_museum(data.get("museum_id") or 1)
    ttype = get_type(data["ticket_type_id"])
    if ttype.get("museum_id") not in (None, museum["id"]):
        raise BusinessError("Loại vé không áp dụng cho bảo tàng này")
    qty, day, slot = data["quantity"], data["visit_date"], data.get("time_slot") or None

    with tickets.atomic():  # kiểm tra chỗ trống và ghi vé liền một mạch
        ensure_bookable(museum, day, slot, qty)
        paid_now = RULES["MOCK_PAYMENT"] and data.get("status") == "paid" and data.get("payment_method") != "counter"
        t = tickets.create({
            "code": random_code("TK", 8, lambda c: tickets.exists(code=c)),
            "museum_id": museum["id"],
            "ticket_type_id": ttype["id"],
            "customer_id": customer["id"] if customer else None,
            "customer_name": data["customer_name"],
            "email": data["email"],
            "phone": data["phone"],
            "quantity": qty,
            "visit_date": day.isoformat(),
            "time_slot": slot,
            "total": int(ttype["price"]) * qty,
            "payment_method": data.get("payment_method") or "online",
            "status": "paid" if paid_now else "pending",
            "paid_at": now_iso() if paid_now else None,
            "used_at": None,
        })
    if t["status"] == "paid":
        send_ticket_email(t)
    return present(t)


def pay(code, method="online"):
    """Thanh toán giả lập (thay cho cổng VNPay / MoMo khi chưa tích hợp)."""
    if not RULES["MOCK_PAYMENT"]:
        raise BusinessError("Chưa tích hợp cổng thanh toán thật")
    t = refresh_status(get_by_code(code))
    if t["status"] == "paid":
        return present(t)
    if t["status"] != "pending":
        raise BusinessError("Vé không ở trạng thái chờ thanh toán")
    t = tickets.update(t["id"], {"status": "paid", "payment_method": method, "paid_at": now_iso()})
    send_ticket_email(t)
    return present(t)


def cancel_unpaid(code):
    """Khách bỏ đơn chưa thanh toán -> hủy, trả lại chỗ."""
    t = get_by_code(code)
    if t["status"] != "pending":
        raise BusinessError("Chỉ hủy trực tiếp được vé chưa thanh toán; vé đã thanh toán hãy gửi yêu cầu hủy")
    return present(tickets.update(t["id"], {"status": "cancelled"}))


def send_ticket_email(t):
    emails.send(
        t["email"],
        f"Vé điện tử {t['code']} - Bảo tàng Di sản",
        (
            f"Xin chào {t['customer_name']},\n\n"
            f"Mã vé: {t['code']}\nNgày tham quan: {t['visit_date']} {t.get('time_slot') or ''}\n"
            f"Số lượng: {t['quantity']}\nTổng tiền: {t['total']:,} đ\n\n"
            "Vui lòng xuất trình mã QR trong mục 'Vé của tôi' khi vào cổng.\n"
        ),
    )


# ---------------------------------------------------------------- Đổi giờ / hủy vé
def list_requests(ticket_code, status=None):
    filters = {"ticket_code": ticket_code.strip().upper()}
    if status:
        filters["status"] = status
    return sorted(ticket_requests.filter(**filters), key=lambda r: -r["id"])


def create_request(data):
    """Khách gửi yêu cầu đổi ngày/khung giờ hoặc hủy vé + hoàn tiền; cán bộ duyệt ở trang quản trị.
    Quy định (policies.html#refund): đổi giờ trước >= 24h; hủy trước >= 48h hoàn 100%, 24-48h hoàn 50%, < 24h không hoàn."""
    t = refresh_status(get_by_code(data["ticket_code"]))
    if data.get("ticket_id") and int(data["ticket_id"]) != t["id"]:
        raise BusinessError("Mã vé không khớp")
    if t["status"] != "paid":
        raise BusinessError("Chỉ vé đã thanh toán và chưa sử dụng mới được đổi / hủy")
    if ticket_requests.exists(ticket_id=t["id"], status="pending"):
        raise BusinessError("Vé này đang có một yêu cầu chờ xử lý")

    hours = hours_until_open(t["visit_date"])
    row = {"ticket_id": t["id"], "ticket_code": t["code"], "customer_name": t["customer_name"], "type": data["type"], "status": "pending"}

    if data["type"] == "change":
        if hours < RULES["CHANGE_MIN_HOURS"]:
            raise BusinessError(f"Chỉ đổi ngày / khung giờ trước ít nhất {RULES['CHANGE_MIN_HOURS']} giờ")
        new_day, new_slot = data["new_visit_date"], data["new_time_slot"]
        if new_day.isoformat() == t["visit_date"] and new_slot == t.get("time_slot"):
            raise BusinessError("Ngày và khung giờ mới trùng với vé hiện tại")
        ensure_bookable(get_museum(t["museum_id"]), new_day, new_slot, t["quantity"], exclude_ticket_id=t["id"])
        row.update({"new_visit_date": new_day.isoformat(), "new_time_slot": new_slot, "note": data.get("note", ""), "fee": 0})
    else:
        rate = refund_rate(hours)
        row.update({
            "reason": data.get("reason", ""), "refund_method": data.get("refund_method", "original"),
            "bank_name": data.get("bank_name", ""), "bank_account": data.get("bank_account", ""),
            "bank_holder": data.get("bank_holder", ""), "refund_rate": rate, "refund_amount": int(t["total"] * rate),
        })
    return ticket_requests.create(row)
