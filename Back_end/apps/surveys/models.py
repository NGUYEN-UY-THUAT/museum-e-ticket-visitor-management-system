from django.db import models
from django.utils import timezone

BIN = "utf8mb4_bin"  # so sánh phân biệt hoa/thường, có dấu (mã vé, email...) giống bản lưu trong RAM


class Survey(models.Model):
    """Bảng surveys (khảo sát mức độ hài lòng)."""

    museum = models.ForeignKey("museums.Museum", on_delete=models.CASCADE, related_name="surveys")
    ticket_code = models.CharField(max_length=20, blank=True, default="", db_collation=BIN, db_index=True)
    full_name = models.CharField(max_length=100, blank=True, default="")
    overall = models.PositiveSmallIntegerField(null=True, blank=True)
    exhibits = models.PositiveSmallIntegerField(null=True, blank=True)
    staff = models.PositiveSmallIntegerField(null=True, blank=True)
    facilities = models.PositiveSmallIntegerField(null=True, blank=True)
    comment = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "surveys"
        ordering = ["id"]
