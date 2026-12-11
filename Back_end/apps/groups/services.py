"""Đặt vé đoàn (khớp VisitorService ở frontend, sơ đồ trạng thái uml/src/10_state_doan_khach.puml).
Đoàn mới tạo ở trạng thái "pending" để cán bộ duyệt."""
from datetime import timedelta

from django.conf import settings

from apps.core import emails
from apps.core.exceptions import BusinessError
from apps.core.store import Repository
from apps.core.utils import today
from apps.museums.services import get_museum, is_open_on

groups = Repository("visitor_groups")
RULES = settings.MUSEUM


def create_group(data):
    museum = get_museum(data.get("museum_id") or 1)
    day = data["visit_date"]
    if day < today() + timedelta(days=RULES["GROUP_MIN_DAYS_AHEAD"]):
        raise BusinessError(f"Đoàn khách cần đăng ký trước ít nhất {RULES['GROUP_MIN_DAYS_AHEAD']} ngày")
    if not is_open_on(museum, day):
        raise BusinessError("Bảo tàng không mở cửa vào ngày đã chọn")
    if groups.exists(phone=data["phone"], visit_date=day.isoformat(), status="pending"):
        raise BusinessError("Số điện thoại này đã có yêu cầu đoàn chờ duyệt cho ngày đã chọn")
    g = groups.create({
        "museum_id": museum["id"], "group_name": data["group_name"], "leader_name": data["leader_name"],
        "phone": data["phone"], "email": data["email"], "size": data["size"], "visit_date": day.isoformat(),
        "time_slot": data.get("time_slot") or None, "guide_required": int(data.get("guide_required", 0)),
        "note": data.get("note", ""), "status": "pending",
    })
    emails.send(g["email"], "Đã nhận yêu cầu đặt vé đoàn",
                f"Xin chào {g['leader_name']},\n\nBảo tàng đã nhận yêu cầu cho đoàn \"{g['group_name']}\" ({g['size']} khách) "
                f"ngày {g['visit_date']}. Cán bộ sẽ liên hệ xác nhận trong 1 ngày làm việc.\n")
    return g


def lookup(phone="", email=""):
    if phone:
        rows = groups.filter(phone=phone)
    elif email:
        rows = groups.filter(email=email.strip().lower())
    else:
        raise BusinessError("Nhập số điện thoại hoặc email để tra cứu đoàn")
    return sorted(rows, key=lambda g: -g["id"])
