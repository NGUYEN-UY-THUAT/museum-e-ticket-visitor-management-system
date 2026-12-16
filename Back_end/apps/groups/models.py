from django.db import models
from django.utils import timezone

BIN = "utf8mb4_bin"  # so sánh phân biệt hoa/thường, có dấu (mã vé, email...) giống bản lưu trong RAM


class VisitorGroup(models.Model):
    """Bảng visitor_groups (đoàn khách). Trạng thái: uml/src/10_state_doan_khach.puml."""

    museum = models.ForeignKey("museums.Museum", on_delete=models.CASCADE, related_name="groups")
    group_name = models.CharField(max_length=200)
    leader_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20, db_collation=BIN, db_index=True)
    email = models.CharField(max_length=150, db_collation=BIN, db_index=True)
    size = models.PositiveIntegerField()
    visit_date = models.DateField()
    time_slot = models.CharField(max_length=20, null=True, blank=True)
    guide_required = models.BooleanField(default=False)
    note = models.TextField(blank=True, default="")
    status = models.CharField(max_length=10, default="pending",
                              choices=[("pending", "Chờ duyệt"), ("approved", "Đã duyệt"),
                                       ("visited", "Đã tham quan"), ("rejected", "Từ chối")])
    approved_by = models.ForeignKey("core.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="+",
                                       db_column="approved_by")
    processed_at = models.DateTimeField(null=True, blank=True)  # lúc cán bộ duyệt / từ chối
    staff_note = models.TextField(blank=True, default="")       # ghi chú / lý do từ chối của cán bộ
    visited_at = models.DateTimeField(null=True, blank=True)    # lúc đoàn vào cổng
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "visitor_groups"
        ordering = ["id"]
