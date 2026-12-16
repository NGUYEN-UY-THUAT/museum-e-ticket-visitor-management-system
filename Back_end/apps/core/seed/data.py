"""Dữ liệu mẫu (giống dữ liệu giả của frontend trong js/services/api.service.js) để chạy thử API.
Ngày tháng tính lùi / tiến so với hôm nay nên lúc nào chạy cũng có vé hôm nay, sự kiện sắp tới...
Tên trường trùng tên cột MySQL dự kiến (xem uml/src/12_erd.puml)."""
import json
from datetime import timedelta
from functools import lru_cache
from pathlib import Path

from django.contrib.auth.hashers import make_password
from django.utils import timezone

SEED_DIR = Path(__file__).resolve().parent


@lru_cache(maxsize=None)
def hashed(password):
    """Băm mật khẩu mẫu 1 lần cho mỗi lần chạy (PBKDF2 chậm, test nạp lại dữ liệu mẫu rất nhiều lần)."""
    return make_password(password)


def build_seed():
    today = timezone.localdate()

    def d(n):
        return (today + timedelta(days=n)).isoformat()

    museums = json.loads((SEED_DIR / "museums.json").read_text(encoding="utf-8"))

    def ticket(id, code, name, email, phone, type_id, qty, day, slot, status, created, museum_id=1, customer_id=None, **extra):
        price = {1: 50000, 2: 25000, 3: 0, 4: 35000}[type_id]
        return {
            "id": id, "code": code, "museum_id": museum_id, "ticket_type_id": type_id, "customer_id": customer_id,
            "customer_name": name, "email": email, "phone": phone, "quantity": qty, "visit_date": d(day),
            "time_slot": slot, "total": price * qty, "payment_method": "online", "status": status,
            "used_at": None, "created_at": d(created) + "T09:00:00", **extra,
        }

    return {
        "museums": museums,
        "ticket_types": [
            # museum_id = None: áp dụng cho mọi bảo tàng
            {"id": 1, "museum_id": None, "name": "Người lớn", "price": 50000, "description": "Từ 16 tuổi trở lên", "active": 1},
            {"id": 2, "museum_id": None, "name": "Học sinh - Sinh viên", "price": 25000, "description": "Xuất trình thẻ HS/SV", "active": 1},
            {"id": 3, "museum_id": None, "name": "Trẻ em", "price": 0, "description": "Dưới 6 tuổi", "active": 1},
            {"id": 4, "museum_id": None, "name": "Vé đoàn (mỗi người)", "price": 35000, "description": "Đoàn từ 15 người", "active": 1},
        ],
        "tickets": [
            ticket(1, "TK7A1X9QZ2", "Nguyễn Văn An", "an@gmail.com", "0901234567", 1, 2, 0, "08:00 - 10:00", "paid", -1, customer_id=1),
            ticket(2, "TK8B2Y0RW3", "Trần Thị Bình", "binh@gmail.com", "0912345678", 2, 1, 0, "08:00 - 10:00", "used", -2, used_at=d(0) + "T09:15:00"),
            ticket(3, "TK9C3Z1SV4", "Lê Hoàng Cường", "cuong@gmail.com", "0987654321", 1, 3, 2, "10:00 - 12:00", "pending", 0),
            ticket(4, "TK0D4A2TU5", "Phạm Minh Dũng", "dung@gmail.com", "0934567890", 3, 1, -3, "10:00 - 12:00", "expired", -5),
            ticket(5, "TK5E6F7GH8", "Nguyễn Văn An", "an@gmail.com", "0901234567", 2, 2, 5, "13:30 - 15:30", "paid", -1, customer_id=1),
            ticket(6, "TK6H7J8KL9", "Đoàn Thu Hà", "thuha.doan@gmail.com", "0912443882", 1, 4, 4, "13:30 - 15:30", "paid", -2),
            ticket(7, "TK7M8N9PQ1", "Lê Hoàng Nam", "nam.le@gmail.com", "0938991002", 2, 3, 2, "08:00 - 10:00", "paid", -3),
            ticket(8, "TK8R9S1TU2", "Vũ Đức Minh", "minh.vu@gmail.com", "0971554219", 1, 2, 6, "10:00 - 12:00", "paid", 0),
            ticket(9, "TK9V1W2XY3", "Trần Thị Hà", "ha.tran@gmail.com", "0904776331", 1, 1, 1, "15:30 - 17:00", "pending", 0),
        ],
        "time_slots": [],  # chỉ lưu ô được cán bộ điều chỉnh: {museum_id, date, slot, capacity, locked}
        "ticket_requests": [
            {"id": 1, "ticket_id": 6, "ticket_code": "TK6H7J8KL9", "customer_name": "Đoàn Thu Hà", "type": "cancel",
             "reason": "Gia đình có việc đột xuất", "refund_method": "bank", "bank_name": "MB Bank",
             "bank_account": "982019948211", "bank_holder": "DOAN THU HA", "refund_rate": 1, "refund_amount": 200000,
             "status": "pending", "created_at": d(-1) + "T10:14:00"},
        ],
        "events": [
            {"id": 1, "museum_id": 1, "title": "Triển lãm Gốm cổ Việt Nam", "description": "Trưng bày hơn 200 hiện vật gốm từ thế kỷ XI-XIX.",
             "location": "Phòng trưng bày 2", "start_time": d(3) + "T09:00", "end_time": d(3) + "T17:00", "capacity": 100, "registered": 11, "status": "upcoming"},
            {"id": 2, "museum_id": 1, "title": "Tọa đàm: Di sản văn hóa số", "description": "Chia sẻ về số hóa hiện vật bảo tàng.",
             "location": "Hội trường", "start_time": d(7) + "T14:00", "end_time": d(7) + "T16:30", "capacity": 60, "registered": 1, "status": "upcoming"},
            {"id": 3, "museum_id": 1, "title": "Workshop vẽ tranh Đông Hồ", "description": "Trải nghiệm in tranh dân gian.",
             "location": "Sân trong", "start_time": d(-4) + "T08:30", "end_time": d(-4) + "T11:30", "capacity": 30, "registered": 30, "status": "finished"},
        ],
        "event_registrations": [
            {"id": i + 1, "event_id": e, "full_name": n, "email": m, "phone": p, "attendees": a, "code": c,
             "checked_in": 0, "created_at": d(-1 - i % 3) + "T08:00:00"}
            for i, (e, n, m, p, a, c) in enumerate([
                (1, "Nguyễn Văn An", "an@gmail.com", "0901234567", 2, "EV1K2L3M"),
                (1, "Trần Hà", "ha.tran@gmail.com", "0904776331", 1, "EV2N4P6Q"),
                (1, "Lê Minh", "minh.le@gmail.com", "0911223344", 3, "EV3R5S7T"),
                (1, "Mai Lan", "lan.mai@gmail.com", "0922334455", 2, "EV4U6V8W"),
                (1, "Hoàng Vy", "vy.hoang@gmail.com", "0933445566", 1, "EV5X7Y9Z"),
                (1, "Đỗ Quang", "quang.do@gmail.com", "0944556677", 2, "EV6A8B1C"),
                (2, "Phan Thanh Tâm", "tam.phan@gmail.com", "0955667788", 1, "EV7D9E2F"),
            ])
        ],
        "visitor_groups": [
            {"id": 1, "museum_id": 1, "group_name": "Trường THPT Chu Văn An", "leader_name": "Cô Hoa", "phone": "0909111222",
             "email": "hoa@cva.edu.vn", "size": 40, "visit_date": d(5), "time_slot": "08:00 - 10:00", "guide_required": 1,
             "note": "Cần thuyết minh tiếng Việt", "status": "approved", "created_at": d(-3) + "T08:00:00"},
            {"id": 2, "museum_id": 1, "group_name": "Đoàn du lịch Sài Gòn Tourist", "leader_name": "Anh Tuấn", "phone": "0909333444",
             "email": "tuan@sgt.vn", "size": 25, "visit_date": d(1), "time_slot": "10:00 - 12:00", "guide_required": 1,
             "note": "Khách nước ngoài, cần thuyết minh tiếng Anh", "status": "pending", "created_at": d(-1) + "T08:00:00"},
        ],
        "surveys": [
            {"id": 1, "museum_id": 1, "ticket_code": "TK8B2Y0RW3", "full_name": "Trần Thị Bình", "overall": 5, "exhibits": 5,
             "staff": 4, "facilities": 4, "comment": "Hiện vật rất đẹp, nhân viên nhiệt tình.", "created_at": d(0) + "T11:00:00"},
        ],
        "customers": [
            {"id": 1, "full_name": "Nguyễn Văn An", "email": "an@gmail.com", "phone": "0901234567",
             "password_hash": hashed("123456"), "google_id": None, "created_at": d(-30) + "T08:00:00"},
        ],
        # Tài khoản cán bộ (bảng users). Mật khẩu mẫu giống frontend: admin/admin123, staff/staff123
        "users": [
            {"id": i + 1, "username": u, "password_hash": hashed(pw), "full_name": n, "email": m, "phone": p, "role": r,
             "is_active": 1, "status": st, "last_login": None, "created_at": d(-100 + i) + "T08:00:00"}
            for i, (u, pw, n, m, p, r, st) in enumerate([
                ("admin", "admin123", "Lê An", "an.le@baotangdisan.vn", "0903111222", "admin", "active"),
                ("staff", "staff123", "Trần Đức Hải", "hai.tran@baotangdisan.vn", "0903222333", "staff", "active"),
                ("manager", "manager123", "Nguyễn Thị Mai", "mai.nguyen@baotangdisan.vn", "0903333444", "manager", "active"),
                ("linh.vu", "staff123", "Vũ Tuấn Linh", "linh.vu@baotangdisan.vn", "0903666777", "staff", "locked"),
            ])
        ],
        # Lịch sử soát vé tại cổng
        "checkins": [
            {"id": 1, "ticket_id": 2, "code": "TK8B2Y0RW3", "gate": "Cổng chính", "checked_by": 2, "result": "ok",
             "checked_at": d(0) + "T09:15:00"},
        ],
        "contact_messages": [],
        # Bảng cấu hình 1 bản ghi
        "settings": {
            "museum_name": "Cổng Vé Bảo tàng Di sản Quốc gia", "address": "01 Tràng Tiền, Quận Hoàn Kiếm, TP. Hà Nội",
            "hotline": "1900 8899", "email": "hotro@baotangdisan.gov.vn", "slot_capacity": 60, "open_time": "08:00",
            "close_time": "17:00", "closed_day": "Thứ Hai", "daily_capacity": 1500,
        },
        "survey_config": {},
    }
