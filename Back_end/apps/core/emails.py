"""Gửi email cho khách. Chưa cấu hình SMTP thì nội dung email được in ra terminal của runserver."""
import logging

from django.core.mail import send_mail

logger = logging.getLogger(__name__)


def send(to, subject, body):
    if not to:
        return False
    try:
        send_mail(subject, body, None, [to], fail_silently=False)
        return True
    except Exception as exc:  # email lỗi không làm hỏng việc đặt vé
        logger.warning("Không gửi được email tới %s: %s", to, exc)
        return False
