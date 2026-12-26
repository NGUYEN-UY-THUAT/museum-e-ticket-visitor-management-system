# Đưa backend lên mạng: Render (Django) + TiDB Cloud (MySQL)

Cả hai đều có gói miễn phí, không cần thẻ thanh toán. Làm xong thì web chạy cả khi máy bạn tắt.

| Phần | Đặt ở đâu | Ghi chú gói free |
|---|---|---|
| Frontend | InfinityFree (`vnmuseum.site.je`), như hiện tại | Không đổi |
| Backend Django | [Render](https://render.com) – Web Service | Không ai dùng 15 phút thì tự "ngủ", lần mở sau chờ khoảng 1 phút. 750 giờ/tháng. Không có Shell. Chặn cổng gửi email (25, 465, 587). |
| CSDL | [TiDB Cloud](https://tidbcloud.com) – Starter | Tương thích MySQL 8, miễn phí 5 GiB, cổng 4000, bắt buộc kết nối TLS. |

> Aiven đã bỏ gói MySQL miễn phí (không tạo mới được từ 06/11/2026), nên dùng TiDB Cloud thay thế.
> Backend đã được chạy thử với TiDB 8.5: `migrate`, `seed_data` và toàn bộ 94 test đều qua.

---

## Bước 1. Tạo CSDL trên TiDB Cloud

1. Vào https://tidbcloud.com → **Sign up** (đăng nhập bằng Google hoặc GitHub cho nhanh).
2. Tạo một instance **Starter** (miễn phí). Region chọn gần Việt Nam nhất, ví dụ **Singapore (ap-southeast-1)**.
3. Mở instance vừa tạo → bấm **Connect** (góc trên bên phải):
   - **Connection Type**: `Public`
   - **Connect With**: `General`
   - **Operating System**: `Debian / Ubuntu` (Render chạy Linux)
   - Bấm **Generate Password** và **chép mật khẩu lại ngay** (chỉ hiện một lần).
4. Ghi lại 4 giá trị trong hộp thoại đó:
   - `HOST`: dạng `gateway01.ap-southeast-1.prod.aws.tidbcloud.com`
   - `PORT`: `4000`
   - `USER`: dạng `xxxxxxxx.root` (có phần chữ số ở trước dấu chấm, phải chép đủ)
   - `PASSWORD`: mật khẩu vừa tạo

Không cần tự tạo CSDL `museum_db`: lệnh build ở Bước 2 tự tạo, tự tạo bảng và nạp dữ liệu mẫu.

## Bước 2. Tạo Web Service trên Render

1. Vào https://render.com → **Get Started** → đăng nhập bằng **GitHub** (tài khoản sở hữu repo).
2. **New** → **Web Service** → chọn repo `museum-e-ticket-visitor-management-system`
   (nếu không thấy repo: bấm **Configure account** và cho Render truy cập repo này).
3. Điền form:

   | Ô | Giá trị |
   |---|---|
   | Name | `museum-api` (tên này thành địa chỉ `https://museum-api.onrender.com`; nếu bị trùng Render sẽ thêm đuôi) |
   | Region | **Singapore** (cùng chỗ với TiDB cho nhanh) |
   | Branch | `main` |
   | Root Directory | `Back_end` |
   | Runtime / Language | `Python 3` |
   | Build Command | `bash build.sh` |
   | Start Command | `gunicorn config.wsgi --workers 1 --threads 4 --timeout 120` |
   | Instance Type | **Free** |

4. Kéo xuống **Environment Variables**, thêm từng dòng (bấm **Add Environment Variable**):

   | Key | Value |
   |---|---|
   | `DJANGO_SECRET_KEY` | bấm **Generate** bên cạnh ô Value (Render tự sinh chuỗi ngẫu nhiên) |
   | `DJANGO_DEBUG` | `0` |
   | `DATA_BACKEND` | `mysql` |
   | `DB_HOST` | HOST của TiDB |
   | `DB_PORT` | `4000` |
   | `DB_USER` | USER của TiDB (dạng `xxxxxxxx.root`) |
   | `DB_PASSWORD` | PASSWORD của TiDB |
   | `DB_NAME` | `museum_db` |
   | `DB_SSL` | `1` |
   | `DB_CONN_MAX_AGE` | `60` |
   | `CORS_ALLOWED_ORIGINS` | `https://vnmuseum.site.je,http://vnmuseum.site.je` |
   | `MOCK_PAYMENT` | `1` |

   Không cần đặt `DJANGO_ALLOWED_HOSTS`: backend tự nhận tên miền `.onrender.com` của Render.

5. Bấm **Deploy Web Service**. Xem tab **Logs**, lần đầu mất khoảng 3–5 phút. Thành công khi thấy:
   ```
   CSDL museum_db đã sẵn sàng
   Applying ... OK
   Đã nạp dữ liệu mẫu (museums: 12, ...)
   ==> Your service is live
   ```
6. Mở `https://<tên-service>.onrender.com/api/health`, thấy `{"status": "ok", "data_backend": "mysql"}` là xong.

Mỗi lần merge code mới vào `main`, Render tự deploy lại. Lệnh build chạy lại `migrate` (bảng mới nếu có)
nhưng **không** nạp lại dữ liệu mẫu, nên dữ liệu thật không bị mất.

## Bước 3. Cho frontend gọi backend thật

Trên InfinityFree, sửa file `htdocs/js/config/api.config.js`:

```js
BASE_URL: "https://<tên-service>.onrender.com/api",
TIMEOUT: 60000,   // Render free "ngủ" sau 15 phút, lần gọi đầu có thể mất ~1 phút
USE_MOCK: false,
```

Lưu lại, mở `vnmuseum.site.je` và tải lại trang (Ctrl + F5). Lần đầu có thể chờ khoảng 1 phút vì backend đang thức dậy.

## Bước 4. Đổi mật khẩu tài khoản mẫu (quan trọng)

Dữ liệu mẫu có tài khoản cán bộ với mật khẩu ai cũng biết (repo công khai):
`admin / admin123`, `manager / manager123`, `staff / staff123`, và khách `an@gmail.com / 123456`.
Sau khi chạy được, đăng nhập `admin` ở trang quản trị → **Quản lý tài khoản cán bộ** → đặt lại mật khẩu cho
`admin`, `manager`, `staff`, rồi báo mật khẩu mới cho thầy cô / nhóm. Tài khoản khách mẫu chỉ xem được vé của chính nó nên để demo cũng được.

---

## Gặp lỗi thì xem ở đâu

| Hiện tượng | Nguyên nhân thường gặp | Cách sửa |
|---|---|---|
| Log build báo `Access denied for user` | Sai `DB_USER` / `DB_PASSWORD` (thiếu phần `xxxxxxxx.` trước `root`) | Chép lại từ hộp thoại **Connect** của TiDB, sửa ở tab **Environment** của Render, rồi **Manual Deploy** |
| Log báo `SSL is required` hoặc `certificate verify failed` | Thiếu `DB_SSL=1` | Thêm biến `DB_SSL` = `1` |
| Web báo lỗi kết nối / CORS trong Console (F12) | `CORS_ALLOWED_ORIGINS` không khớp địa chỉ frontend | Đặt đúng địa chỉ trên thanh địa chỉ trình duyệt, gồm `http://` hoặc `https://`, không có `/` ở cuối |
| `Bad Request (400)` khi mở link backend | Mở bằng tên miền khác `.onrender.com` | Thêm tên miền đó vào `DJANGO_ALLOWED_HOSTS` |
| Lần đầu mở web rất chậm hoặc báo hết thời gian | Render free đang "ngủ" | Chờ ~1 phút rồi tải lại; nhớ để `TIMEOUT: 60000` |
| Quên mật khẩu không nhận được email OTP | Render free chặn cổng gửi email | Giới hạn của gói free; OTP chỉ in ra tab **Logs** của Render |

## Ghi chú kỹ thuật

- `build.sh`: cài `requirements-render.txt` (thêm PyMySQL, gunicorn, certifi), chạy `ensure_database` (tạo CSDL nếu chưa có),
  `migrate`, `seed_data --if-empty` (chỉ nạp dữ liệu mẫu khi CSDL trống).
- `config/db_mysql`: với TiDB, khóa ngoại được thêm bằng câu `ALTER TABLE` riêng, vì TiDB không cho một câu vừa thêm cột vừa thêm khóa ngoại.
- Chỉ chạy **1 worker** gunicorn vì mã OTP lưu trong RAM của tiến trình; nhiều worker thì OTP gửi ở worker này, kiểm tra ở worker khác sẽ sai.
- TiDB cấp `id` tự tăng theo từng khối, nên `id` của bản ghi mới có thể nhảy (vd. từ 12 lên 30001). Không ảnh hưởng chức năng; mã vé vẫn là `TK…`.
- Muốn xóa hết và nạp lại dữ liệu mẫu: Render free không có Shell, nên chạy trên máy mình với `.env` trỏ tới TiDB
  (`DATA_BACKEND=mysql`, `DB_SSL=1`, các `DB_*` như trên, `pip install -r requirements-render.txt`) rồi `python manage.py seed_data --reset`.
