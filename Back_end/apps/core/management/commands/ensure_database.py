"""Tạo CSDL (DB_NAME) nếu chưa có, dùng khi deploy lên cloud (TiDB Cloud, MySQL...).

    python manage.py ensure_database

Kết nối tới máy chủ MySQL bằng thông tin trong settings.DATABASES nhưng không chọn CSDL,
rồi chạy CREATE DATABASE IF NOT EXISTS ... CHARACTER SET utf8mb4. Tài khoản cần quyền CREATE.
"""
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from apps.core.store import use_database


class Command(BaseCommand):
    help = "Tạo CSDL DB_NAME (utf8mb4) nếu chưa có"

    def handle(self, *args, **options):
        if not use_database():
            raise CommandError("Đang dùng DATA_BACKEND=memory, không cần tạo CSDL.")
        import config.db_mysql  # noqa: F401  (nạp MySQLdb, hoặc PyMySQL thay thế)
        import MySQLdb

        db = settings.DATABASES["default"]
        name = db["NAME"]
        if not name.replace("_", "").isalnum():
            raise CommandError(f"Tên CSDL không hợp lệ: {name}")
        kwargs = {"host": db["HOST"], "port": int(db["PORT"] or 3306), "user": db["USER"],
                  "password": db["PASSWORD"], "charset": "utf8mb4"}
        if "ssl" in db.get("OPTIONS", {}):
            kwargs["ssl"] = db["OPTIONS"]["ssl"]
        conn = MySQLdb.connect(**kwargs)
        try:
            cur = conn.cursor()
            cur.execute(f"CREATE DATABASE IF NOT EXISTS `{name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        finally:
            conn.close()
        self.stdout.write(self.style.SUCCESS(f"CSDL {name} đã sẵn sàng"))
