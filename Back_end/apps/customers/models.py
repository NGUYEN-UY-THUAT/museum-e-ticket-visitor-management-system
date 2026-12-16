from django.db import models
from django.utils import timezone

BIN = "utf8mb4_bin"  # so sánh phân biệt hoa/thường, có dấu (mã vé, email...) giống bản lưu trong RAM


class Customer(models.Model):
    """Bảng customers (tài khoản khách tham quan). Mật khẩu băm PBKDF2."""

    full_name = models.CharField(max_length=100)
    email = models.CharField(max_length=150, unique=True, db_collation=BIN)
    phone = models.CharField(max_length=20, blank=True, default="", db_collation=BIN, db_index=True)  # khách Google có thể để trống
    password_hash = models.CharField(max_length=255, null=True, blank=True)
    google_id = models.CharField(max_length=100, null=True, blank=True, db_collation=BIN, db_index=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "customers"
        ordering = ["id"]
