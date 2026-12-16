from django.db import models
from django.utils import timezone

BIN = "utf8mb4_bin"  # so sánh phân biệt hoa/thường, có dấu (mã vé, email...) giống bản lưu trong RAM


class TicketType(models.Model):
    """Bảng ticket_types. museum = NULL: áp dụng cho mọi bảo tàng."""

    museum = models.ForeignKey("museums.Museum", null=True, blank=True, on_delete=models.CASCADE, related_name="ticket_types")
    name = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=12, decimal_places=0)
    description = models.TextField(blank=True, default="")
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "ticket_types"
        ordering = ["id"]


class TimeSlot(models.Model):
    """Bảng time_slots: chỉ lưu các ô (ngày × khung giờ) được cán bộ chỉnh sức chứa hoặc khóa."""

    museum = models.ForeignKey("museums.Museum", on_delete=models.CASCADE, related_name="time_slots")
    date = models.DateField()
    slot = models.CharField(max_length=20)
    capacity = models.PositiveIntegerField()
    locked = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "time_slots"
        ordering = ["id"]
        constraints = [models.UniqueConstraint(fields=["museum", "date", "slot"], name="uq_time_slot")]


class Ticket(models.Model):
    """Bảng tickets (vé điện tử). Trạng thái: uml/src/09_state_ve.puml."""

    STATUSES = [("pending", "Chờ thanh toán"), ("paid", "Đã thanh toán"), ("used", "Đã sử dụng"),
                ("cancelled", "Đã hủy"), ("expired", "Hết hạn")]

    code = models.CharField(max_length=20, unique=True, db_collation=BIN)
    museum = models.ForeignKey("museums.Museum", on_delete=models.PROTECT, related_name="tickets")
    ticket_type = models.ForeignKey(TicketType, on_delete=models.PROTECT, related_name="tickets")
    customer = models.ForeignKey("customers.Customer", null=True, blank=True, on_delete=models.SET_NULL, related_name="tickets")
    customer_name = models.CharField(max_length=100)
    email = models.CharField(max_length=150, db_collation=BIN, db_index=True)
    phone = models.CharField(max_length=20, db_collation=BIN, db_index=True)
    quantity = models.PositiveIntegerField()
    visit_date = models.DateField()
    time_slot = models.CharField(max_length=20, null=True, blank=True)
    total = models.DecimalField(max_digits=12, decimal_places=0)
    payment_method = models.CharField(max_length=20, default="online")
    status = models.CharField(max_length=10, choices=STATUSES, default="pending")
    paid_at = models.DateTimeField(null=True, blank=True)
    used_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "tickets"
        ordering = ["id"]
        indexes = [models.Index(fields=["museum", "visit_date", "time_slot"], name="idx_ticket_slot")]


class TicketRequest(models.Model):
    """Bảng ticket_requests: yêu cầu đổi ngày/khung giờ (change) hoặc hủy vé + hoàn tiền (cancel)."""

    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name="requests")
    ticket_code = models.CharField(max_length=20, db_collation=BIN, db_index=True)
    customer_name = models.CharField(max_length=100, blank=True, default="")
    type = models.CharField(max_length=10, choices=[("change", "Đổi ngày/giờ"), ("cancel", "Hủy vé")])
    # Đổi ngày / khung giờ
    new_visit_date = models.DateField(null=True, blank=True)
    new_time_slot = models.CharField(max_length=20, null=True, blank=True)
    note = models.TextField(blank=True, default="")
    fee = models.DecimalField(max_digits=12, decimal_places=0, default=0)
    # Hủy vé + hoàn tiền
    reason = models.TextField(blank=True, default="")
    refund_method = models.CharField(max_length=20, blank=True, default="")
    bank_name = models.CharField(max_length=100, blank=True, default="")
    bank_account = models.CharField(max_length=50, blank=True, default="")
    bank_holder = models.CharField(max_length=100, blank=True, default="")
    refund_rate = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    refund_amount = models.DecimalField(max_digits=12, decimal_places=0, null=True, blank=True)
    # Xử lý của cán bộ
    status = models.CharField(max_length=10, choices=[("pending", "Chờ duyệt"), ("approved", "Đã duyệt"), ("rejected", "Từ chối")],
                              default="pending")
    processed_by = models.ForeignKey("core.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="+",
                                        db_column="processed_by")
    processed_at = models.DateTimeField(null=True, blank=True)
    staff_note = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "ticket_requests"
        ordering = ["id"]


class Checkin(models.Model):
    """Bảng checkins: lịch sử soát vé tại cổng (dùng cho phía cán bộ)."""

    ticket = models.ForeignKey(Ticket, null=True, blank=True, on_delete=models.SET_NULL, related_name="checkins")
    code = models.CharField(max_length=20, db_collation=BIN)
    gate = models.CharField(max_length=20, blank=True, default="")
    checked_by = models.ForeignKey("core.User", null=True, blank=True, on_delete=models.SET_NULL, related_name="+",
                                      db_column="checked_by")
    result = models.CharField(max_length=20)  # ok, not_found, used, cancelled, unpaid, wrong_date
    checked_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "checkins"
        ordering = ["id"]
