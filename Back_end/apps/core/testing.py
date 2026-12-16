"""Lớp test dùng chung: nạp lại dữ liệu mẫu trước mỗi test.

DATA_BACKEND=memory: không cần cơ sở dữ liệu.
DATA_BACKEND=mysql : Django tạo CSDL test riêng (test_museum_db), mỗi test xóa sạch bảng rồi nạp lại dữ liệu mẫu."""
from datetime import timedelta

from django.test import SimpleTestCase
from rest_framework.test import APIClient

from .store import reset_store, use_database
from .utils import js_weekday, today


class ApiTestCase(SimpleTestCase):
    databases = {"default"} if use_database() else set()

    def setUp(self):
        reset_store()
        self.client = APIClient()

    def post(self, url, data=None, **kw):
        return self.client.post(url, data or {}, format="json", **kw)

    @staticmethod
    def next_open_day(min_days=1, open_days=(2, 3, 4, 5, 6, 0)):
        """Ngày gần nhất (sau min_days ngày) mà bảo tàng 1 mở cửa (đóng thứ Hai)."""
        d = today() + timedelta(days=min_days)
        while js_weekday(d) not in open_days:
            d += timedelta(days=1)
        return d
