#!/usr/bin/env bash
# Lệnh build trên Render (Build Command: bash build.sh). Chạy lại mỗi lần deploy, an toàn khi chạy nhiều lần.
set -o errexit

pip install -r requirements-render.txt
python manage.py ensure_database       # tạo CSDL DB_NAME nếu chưa có
python manage.py migrate --noinput     # tạo / cập nhật bảng
python manage.py seed_data --if-empty  # nạp dữ liệu mẫu ở lần đầu, các lần sau bỏ qua
