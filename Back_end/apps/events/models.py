from django.db import models
from django.utils import timezone

BIN = "utf8mb4_bin"  # so sánh phân biệt hoa/thường, có dấu (mã vé, email...) giống bản lưu trong RAM


class Event(models.Model):
    """Bảng events. Trạng thái: uml/src/11_state_su_kien.puml."""

    museum = models.ForeignKey("museums.Museum", on_delete=models.CASCADE, related_name="events")
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, default="")
    location = models.CharField(max_length=200, blank=True, default="")
    image_url = models.CharField(max_length=500, blank=True, default="")
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    capacity = models.PositiveIntegerField()
    registered = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=10, default="upcoming",
                              choices=[("upcoming", "Sắp diễn ra"), ("ongoing", "Đang diễn ra"),
                                       ("finished", "Đã kết thúc"), ("cancelled", "Đã hủy")])
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "events"
        ordering = ["id"]


class EventRegistration(models.Model):
    """Bảng event_registrations."""

    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="registrations")
    code = models.CharField(max_length=20, unique=True, db_collation=BIN)
    full_name = models.CharField(max_length=100)
    email = models.CharField(max_length=150, db_collation=BIN)
    phone = models.CharField(max_length=20, blank=True, default="")
    attendees = models.PositiveIntegerField(default=1)
    checked_in = models.BooleanField(default=False)
    checked_in_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "event_registrations"
        ordering = ["id"]
