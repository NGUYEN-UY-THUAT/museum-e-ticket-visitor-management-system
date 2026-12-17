# File SQL của CSDL `museum_db`

Xuất bằng `mysqldump` từ MariaDB sau khi chạy `python manage.py migrate` + `python manage.py seed_data`
trên code hiện tại. Nguồn gốc cấu trúc bảng vẫn là `apps/<app>/models.py` + `migrations/`; khi sửa model
nhớ xuất lại 2 file này.

| File | Nội dung |
|---|---|
| `museum_db_schema.sql` | Chỉ cấu trúc: 22 bảng (13 bảng nghiệp vụ + bảng hệ thống của Django như `django_migrations`) |
| `museum_db_full.sql` | Cấu trúc + dữ liệu mẫu (12 bảo tàng, 9 vé, 3 sự kiện, 4 tài khoản cán bộ, 1 khách...) |

## Import bằng phpMyAdmin
1. Tạo CSDL `museum_db`, bảng mã `utf8mb4_unicode_ci`.
2. Chọn `museum_db` → tab **Import** → chọn `museum_db_full.sql` → **Import**.
3. Trong `Back_end/.env` đặt `DATA_BACKEND=mysql` rồi `python manage.py runserver`
   (không cần chạy `migrate` / `seed_data` vì file đã có sẵn bảng `django_migrations` và dữ liệu).

## Import bằng dòng lệnh
```bat
mysql -u root -p museum_db < sql\museum_db_full.sql
```

## Xuất lại sau khi sửa model
```bat
mysqldump -u root -p --no-data --skip-comments museum_db > sql\museum_db_schema.sql
mysqldump -u root -p --skip-comments museum_db > sql\museum_db_full.sql
```
