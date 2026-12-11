"""Tin nhắn từ trang Liên hệ (khớp SupportService ở frontend)."""
from apps.core import emails
from apps.core.store import Repository

messages = Repository("contact_messages")


def send_message(data):
    m = messages.create({**{k: v for k, v in data.items() if k != "send_copy"}, "status": "new"})
    if data.get("send_copy"):
        emails.send(m["email"], "Bảo tàng Di sản đã nhận tin nhắn của bạn",
                    f"Xin chào {m['full_name']},\n\nChúng tôi đã nhận được tin nhắn:\n\n{m['message']}\n\n"
                    "Bộ phận hỗ trợ sẽ phản hồi trong 1 - 2 ngày làm việc.\n")
    return m
