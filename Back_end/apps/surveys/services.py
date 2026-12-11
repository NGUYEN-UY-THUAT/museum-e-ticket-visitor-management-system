"""Khảo sát mức độ hài lòng (khớp SurveyService ở frontend)."""
import copy

from apps.core.exceptions import BusinessError
from apps.core.store import KeyValue, Repository
from apps.tickets.services import get_by_code

surveys = Repository("surveys")
config_store = KeyValue("survey_config")

DEFAULT_CONFIG = {
    "title": "Khảo sát trải nghiệm tham quan",
    "intro": "Cảm ơn quý khách đã ghé thăm bảo tàng. Xin dành 1 phút chia sẻ cảm nhận để chúng tôi phục vụ tốt hơn.",
    "questions": [
        {"key": "overall", "type": "rating", "title": "Quý khách đánh giá chung chuyến tham quan thế nào?", "hint": "", "required": True, "enabled": True},
        {"key": "exhibits", "type": "rating", "title": "Hiện vật và cách trưng bày có hấp dẫn không?", "hint": "Bao gồm bảng chú thích, ánh sáng, bố cục phòng trưng bày.", "required": True, "enabled": True},
        {"key": "staff", "type": "rating", "title": "Thái độ phục vụ của nhân viên bảo tàng?", "hint": "Nhân viên soát vé, thuyết minh, bảo vệ.", "required": True, "enabled": True},
        {"key": "facilities", "type": "rating", "title": "Cơ sở vật chất (lối đi, nhà vệ sinh, chỗ nghỉ) có thuận tiện không?", "hint": "", "required": False, "enabled": True},
        {"key": "comment", "type": "text", "title": "Quý khách có góp ý gì thêm cho bảo tàng?", "hint": "Không bắt buộc.", "placeholder": "Nhập góp ý của quý khách...", "required": False, "enabled": True},
    ],
    "star_labels": ["Rất không hài lòng", "Chưa hài lòng", "Bình thường", "Hài lòng", "Rất hài lòng"],
}


def get_config():
    c = config_store.get()
    return c if c.get("questions") else copy.deepcopy(DEFAULT_CONFIG)


def submit(data):
    """Nếu có mã vé: vé phải đã qua cổng (used) và mỗi vé chỉ khảo sát 1 lần."""
    config = get_config()
    for q in config["questions"]:
        if q["type"] == "rating" and q.get("enabled") and q.get("required") and not data.get(q["key"]):
            raise BusinessError(f"Vui lòng chấm điểm: {q['title']}")
    museum_id, code = data.get("museum_id") or 1, (data.get("ticket_code") or "").strip().upper()
    if code:
        t = get_by_code(code)
        if t["status"] != "used":
            raise BusinessError("Chỉ khảo sát được sau khi đã vào tham quan bằng vé này")
        if surveys.exists(ticket_code=code):
            raise BusinessError("Vé này đã được khảo sát, cảm ơn quý khách")
        museum_id = t["museum_id"]
    return surveys.create({
        "museum_id": museum_id, "ticket_code": code, "full_name": data.get("full_name") or "Ẩn danh",
        "overall": data.get("overall"), "exhibits": data.get("exhibits"), "staff": data.get("staff"),
        "facilities": data.get("facilities"), "comment": data.get("comment", ""),
    })
