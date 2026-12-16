from django.db import models
from django.utils import timezone


class ContactMessage(models.Model):
    """Bảng contact_messages (tin nhắn trang Liên hệ)."""

    full_name = models.CharField(max_length=100)
    email = models.CharField(max_length=150)
    phone = models.CharField(max_length=20, blank=True, default="")
    topic = models.CharField(max_length=50, blank=True, default="")
    ticket_code = models.CharField(max_length=20, blank=True, default="")
    message = models.TextField()
    status = models.CharField(max_length=10, default="new")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "contact_messages"
        ordering = ["id"]
