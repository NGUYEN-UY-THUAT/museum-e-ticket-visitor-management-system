from django.db import models
from django.utils import timezone


class Museum(models.Model):
    """Bảng museums."""

    name = models.CharField(max_length=200)
    city_code = models.CharField(max_length=20, blank=True, default="")
    category_code = models.CharField(max_length=20, blank=True, default="")
    badge_label = models.CharField(max_length=100, blank=True, default="")
    badge_icon = models.CharField(max_length=50, blank=True, default="")
    description = models.TextField(blank=True, default="")
    address = models.CharField(max_length=255, blank=True, default="")
    open_time = models.TimeField(default="08:00")
    close_time = models.TimeField(default="17:00")
    open_days = models.JSONField(default=list)  # thứ trong tuần mở cửa, 0 = Chủ nhật (giống JS getDay)
    min_price = models.DecimalField(max_digits=12, decimal_places=0, default=0)
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=0)
    review_count = models.IntegerField(default=0)
    image_url = models.CharField(max_length=500, blank=True, default="")
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=[("open", "Mở cửa"), ("closed", "Tạm đóng")], default="open")
    slot_capacity = models.PositiveIntegerField(default=60)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = "museums"
        ordering = ["id"]

    def __str__(self):
        return self.name
