from django.db import models
from django.utils import timezone

BIN = "utf8mb4_bin"  # so sánh phân biệt hoa/thường, có dấu (mã vé, email...) giống bản lưu trong RAM


class User(models.Model):
    """Bảng users: tài khoản cán bộ / quản lý (khác tài khoản khách ở bảng customers)."""

    username = models.CharField(max_length=50, unique=True, null=True, blank=True, db_collation=BIN)
    password_hash = models.CharField(max_length=255, null=True, blank=True)
    full_name = models.CharField(max_length=100, blank=True, default="")
    email = models.CharField(max_length=150, blank=True, default="")
    phone = models.CharField(max_length=20, blank=True, default="")
    role = models.CharField(max_length=20, default="staff")  # admin | manager | staff
    is_active = models.BooleanField(default=True)
    status = models.CharField(max_length=10, default="active")  # active | locked
    last_login = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "users"
        ordering = ["id"]


class ConfigEntry(models.Model):
    """Bảng app_config: cấu hình dạng 1 bản ghi (settings, survey_config) lưu JSON theo tên."""

    name = models.CharField(max_length=50, unique=True)
    data = models.JSONField(default=dict)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "app_config"
