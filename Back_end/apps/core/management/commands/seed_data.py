"""Nạp dữ liệu mẫu (giống bản lưu trong RAM / frontend) vào MySQL.

    python manage.py seed_data          # chỉ nạp khi CSDL còn trống
    python manage.py seed_data --reset  # xóa sạch dữ liệu các bảng rồi nạp lại
"""
from django.core.management.base import BaseCommand, CommandError

from apps.core import orm
from apps.core.store import use_database


class Command(BaseCommand):
    help = "Nạp dữ liệu mẫu (bảo tàng, loại vé, vé, sự kiện, đoàn khách...) vào MySQL"

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Xóa sạch dữ liệu hiện có rồi nạp lại")

    def handle(self, *args, reset=False, **options):
        if not use_database():
            raise CommandError("Đang dùng DATA_BACKEND=memory. Đặt DATA_BACKEND=mysql trong file .env trước.")
        if reset:
            orm.clear_all()
        elif orm.model_for("museums").objects.exists():
            raise CommandError("CSDL đã có dữ liệu. Thêm --reset để xóa và nạp lại dữ liệu mẫu.")
        orm.load_seed()
        counts = ", ".join(f"{t}: {orm.model_for(t).objects.count()}" for t in orm.SEED_ORDER)
        self.stdout.write(self.style.SUCCESS(f"Đã nạp dữ liệu mẫu ({counts})"))
