# Backend – Hệ thống vé điện tử & quản lý khách tham quan bảo tàng

Django 5.2 + Django REST Framework + MySQL / MariaDB. Hiện có các API phía khách tham quan.

Nơi lưu dữ liệu chọn bằng `DATA_BACKEND` trong file `.env`:

| `DATA_BACKEND` | Lưu ở đâu | Khi nào dùng |
|---|---|---|
| `memory` (mặc định) | RAM, nạp sẵn dữ liệu mẫu; tắt server là mất dữ liệu mới | Chạy thử nhanh, không cần cài CSDL |
| `mysql` | MySQL 8 hoặc MariaDB (kể cả MariaDB 10.4 của XAMPP) | Chạy thật, xem dữ liệu bằng phpMyAdmin |

Hai chế độ trả về dữ liệu cùng dạng, service / serializer / view không phân biệt (xem `apps/core/store.py` và `apps/core/orm.py`).

## Chạy thử (Windows)

```bat
cd Back_end
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py runserver
```

Mở http://127.0.0.1:8000/api/health thấy `{"status": "ok"}` là chạy được.
Chạy kiểm thử tự động: `python manage.py test` (93 test; với `DATA_BACKEND=memory` không cần CSDL).

## Chạy với MySQL bằng XAMPP (Windows)

1. Mở **XAMPP Control Panel**, bấm **Start** ở dòng **MySQL** (và **Apache** nếu muốn dùng phpMyAdmin).
2. Vào http://localhost/phpmyadmin → tab **SQL**, chạy:
   ```sql
   CREATE DATABASE museum_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
   (hoặc **New** → tên `museum_db`, bảng mã `utf8mb4_unicode_ci` → **Create**). Bảng mã utf8mb4 để lưu đúng tiếng Việt.
3. Sửa file `.env`:
   ```ini
   DATA_BACKEND=mysql
   DB_NAME=museum_db
   DB_USER=root
   DB_PASSWORD=
   DB_HOST=127.0.0.1
   DB_PORT=3306
   ```
   (XAMPP mặc định tài khoản `root`, mật khẩu trống. Nếu đã đặt mật khẩu cho root thì điền vào `DB_PASSWORD`.)
4. Cài driver, tạo bảng và nạp dữ liệu mẫu:
   ```bat
   pip install -r requirements-mysql.txt
   python manage.py migrate
   python manage.py seed_data
   python manage.py runserver
   ```
   `seed_data` chỉ nạp khi CSDL còn trống; muốn xóa hết và nạp lại thì chạy `python manage.py seed_data --reset`.
   Không muốn chạy lệnh thì có thể import sẵn file `sql/museum_db_full.sql` (cấu trúc + dữ liệu mẫu) bằng phpMyAdmin, xem `sql/README.md`.
5. Mở phpMyAdmin → `museum_db` sẽ thấy các bảng `museums`, `tickets`, `events`... Đặt vé trên web xong bấm lại bảng `tickets` là thấy vé mới.

Lưu ý:
- **Phiên bản:** XAMPP 8.x đi kèm MariaDB 10.4 (xem ở phpMyAdmin → trang chủ, mục *Database server*). Django 5.2 bản gốc đòi MariaDB ≥ 10.5 và báo lỗi `MariaDB 10.5 or later is required`; dự án dùng backend riêng `config/db_mysql` để chạy được cả 10.4 (đã thử với MariaDB 10.4.34, MariaDB 10.11 và MySQL 8.0). Không cần nâng cấp XAMPP.
- **Cài `mysqlclient` bị lỗi** (thường do Python quá mới): `pip install pymysql`, backend tự dùng PyMySQL thay thế.
- **Giờ trong CSDL** (`created_at`, `paid_at`...) lưu theo giờ UTC (chậm 7 tiếng so với giờ Việt Nam); API trả về đã đổi sang giờ Việt Nam.
- **Chạy test với MySQL:** `python manage.py test` sẽ tự tạo CSDL tạm `test_museum_db` rồi xóa khi xong (tài khoản cần quyền CREATE DATABASE, `root` của XAMPP có sẵn). Đặt `DATA_BACKEND=memory` thì test chạy không cần CSDL.
- **Sửa model** (thêm cột / bảng): sửa `apps/<app>/models.py` → `python manage.py makemigrations` → `python manage.py migrate`, rồi commit cả file trong `migrations/`.

## Đưa lên mạng (Render + TiDB Cloud, miễn phí)

Xem [DEPLOY.md](DEPLOY.md): hướng dẫn từng bước tạo CSDL trên TiDB Cloud, Web Service trên Render và trỏ frontend tới backend.

## Cơ sở dữ liệu

Các bảng (tên bảng trùng tên dùng trong `Repository("...")` và ERD `uml/src/12_erd.puml`):

| Bảng | Model | Nội dung |
|---|---|---|
| `museums` | `museums.Museum` | Bảo tàng, giờ mở cửa, ngày mở cửa (`open_days` JSON), sức chứa mỗi khung giờ |
| `ticket_types` | `tickets.TicketType` | Loại vé, giá (`museum_id` NULL = áp dụng mọi bảo tàng) |
| `time_slots` | `tickets.TimeSlot` | Ô (ngày × khung giờ) được cán bộ chỉnh sức chứa / khóa |
| `tickets` | `tickets.Ticket` | Vé điện tử: mã `TK…` (duy nhất), trạng thái pending / paid / used / cancelled / expired |
| `ticket_requests` | `tickets.TicketRequest` | Yêu cầu đổi ngày-giờ / hủy vé hoàn tiền |
| `checkins` | `tickets.Checkin` | Lịch sử soát vé tại cổng (cho phía cán bộ) |
| `events`, `event_registrations` | `events.Event`, `events.EventRegistration` | Sự kiện và đăng ký tham dự (mã `EV…`) |
| `visitor_groups` | `groups.VisitorGroup` | Đoàn khách |
| `surveys` | `surveys.Survey` | Phiếu khảo sát |
| `customers` | `customers.Customer` | Tài khoản khách (mật khẩu băm PBKDF2) |
| `users` | `core.User` | Tài khoản cán bộ / quản lý (mật khẩu băm PBKDF2, `role`: staff / manager / admin, `status`: active / locked) |
| `contact_messages` | `support.ContactMessage` | Tin nhắn trang Liên hệ |
| `app_config` | `core.ConfigEntry` | Cấu hình dạng JSON: `settings`, `survey_config` |

Mã vé, email, số điện thoại dùng bảng mã `utf8mb4_bin` (phân biệt hoa thường, có dấu) để tra cứu chính xác.
Django còn tạo vài bảng hệ thống (`django_migrations`, `auth_*`, `django_content_type`), không cần quan tâm.

**Nối với frontend:** `Front_end/js/config/api.config.js` để sẵn `USE_MOCK: false`
(`BASE_URL` đã là `http://localhost:8000/api`). Mở frontend bằng Live Server (cổng 5500).

Dữ liệu mẫu (kể cả tài khoản khách để thử) nằm trong `apps/core/seed/data.py`. Email (OTP, vé) chưa cấu hình SMTP thì in ra cửa sổ terminal đang chạy server.

## Hướng dẫn cho nhóm

- **Lưu dữ liệu:** service luôn gọi `Repository("<tên bảng>")` (`all / filter / first / exists / get / create / update / delete / atomic`), không import model trực tiếp; như vậy code chạy được cả `memory` lẫn `mysql`. Ghi cột chưa có trong model sẽ báo lỗi rõ tên cột: thêm cột vào `models.py` rồi `makemigrations`.
- Trước khi mở PR, chạy `python manage.py test` ở **cả hai** chế độ (`DATA_BACKEND=memory` và `DATA_BACKEND=mysql`).
- **Làm phía cán bộ:** tạo app mới (ví dụ `apps/staff`, `apps/checkins`), thêm vào `INSTALLED_APPS` và `config/urls.py`. Dùng lại `services` sẵn có (ví dụ `apps.tickets.services.get_by_code` để soát vé). Endpoint frontend quản trị đang gọi nằm trong `Front_end/js/config/api.config.js`.
- Mỗi thay đổi thêm test vào `tests.py` của app và chạy `python manage.py test` trước khi mở PR.
- Không commit file `.env` (đã có trong `.gitignore`); thêm biến mới thì ghi vào `.env.example`.

## Cấu trúc thư mục

```
Back_end/
├── manage.py
├── requirements.txt          # thư viện chính
├── requirements-mysql.txt    # cài thêm mysqlclient khi dùng MySQL / MariaDB
├── .env.example              # mẫu cấu hình (chép thành .env)
├── config/
│   ├── settings.py           # cấu hình: CORS, JWT, email, DATA_BACKEND (memory | mysql), quy định nghiệp vụ
│   ├── db_mysql/             # backend MySQL của Django, chạy được cả MariaDB 10.4 (XAMPP)
│   ├── urls.py               # gom URL các app dưới /api/
│   └── wsgi.py, asgi.py
└── apps/
    ├── core/                 # dùng chung
    │   ├── store.py          # lớp lưu trữ (Repository): RAM hoặc MySQL tùy DATA_BACKEND
    │   ├── orm.py            # Repository dùng Django ORM (MySQL), nạp dữ liệu mẫu vào CSDL
    │   ├── models.py         # bảng users (cán bộ), app_config (cấu hình)
    │   ├── management/commands/seed_data.py  # python manage.py seed_data [--reset]
    │   ├── seed/             # dữ liệu mẫu (data.py, museums.json)
    │   ├── exceptions.py     # lỗi trả về dạng {"message": "..."} cho frontend
    │   ├── qr.py             # sinh ảnh mã QR (PNG/SVG)
    │   ├── emails.py         # gửi email
    │   ├── utils.py          # sinh mã vé, bỏ dấu tiếng Việt, tính giờ hoàn vé...
    │   └── views.py, urls.py # /health, /settings, /options
    ├── museums/              # danh sách, tìm kiếm, lọc, sắp xếp, chi tiết bảo tàng
    ├── tickets/              # loại vé, sức chứa khung giờ, đặt vé, thanh toán giả lập, tra cứu, QR, đổi/hủy vé
    ├── events/               # sự kiện, đăng ký tham dự, QR điểm danh
    ├── groups/               # đặt vé đoàn
    ├── surveys/              # khảo sát mức độ hài lòng
    ├── customers/            # tài khoản khách: đăng ký, đăng nhập (JWT), Google, quên mật khẩu OTP, hồ sơ
    ├── support/              # tin nhắn trang Liên hệ
    └── staff/                # cán bộ tại cổng và quầy: đăng nhập, soát vé QR, duyệt đoàn, đổi / hủy / hoàn vé
```

Mỗi app chia theo lớp: `urls.py` (đường dẫn) → `views.py` (nhận request, trả JSON) →
`serializers.py` (kiểm tra dữ liệu) → `services.py` (quy tắc nghiệp vụ) → `Repository` (lưu trữ) → `models.py` (bảng MySQL, `migrations/`). `tests.py` là kiểm thử.

## Danh sách API (tiền tố `/api`)

| Phương thức | Đường dẫn | Chức năng |
|---|---|---|
| GET | `/health` | Kiểm tra server |
| GET | `/settings` | Thông tin chung (giờ mở cửa, hotline...) |
| GET | `/options` | Khung giờ, quy định đặt / hoàn vé, quy mô đoàn |
| GET | `/museums?keyword=&city=&type=&sort=&openNow=&lat=&lng=&page=&pageSize=` | Danh sách bảo tàng → `{items,total,page,pageSize,totalPages}` |
| GET | `/museums/stats` | `{partner_count, museum_count}` |
| GET | `/museums/<id>` | Chi tiết bảo tàng |
| GET | `/ticket-types?museum_id=` | Loại vé đang bán |
| GET | `/time-slots?museum_id=&date=` (hoặc `&from=&to=`) | Sức chứa, số đã đặt, số còn lại từng khung giờ |
| POST | `/tickets` | Đặt vé (server tự tính tiền, sinh mã `TK…`, kiểm tra ngày mở cửa + sức chứa) |
| GET | `/tickets?code=` \| `?email=` \| `?phone=` | Tra cứu vé không cần tài khoản |
| GET | `/tickets/<id>`, `/tickets/code/<mã>` | Chi tiết vé (kèm `qr_url`) |
| GET | `/tickets/<mã>/qr[?format=svg]` | Ảnh mã QR của vé |
| POST | `/tickets/<mã>/pay` | Thanh toán giả lập: chờ thanh toán → đã thanh toán |
| POST | `/tickets/<mã>/cancel` | Hủy đơn chưa thanh toán |
| GET/POST | `/ticket-requests` (`?ticket_code=&status=`) | Xem / gửi yêu cầu đổi giờ – hủy vé hoàn tiền |
| GET | `/events?status=&museum_id=`, `/events/<id>` | Sự kiện (trạng thái tính theo thời gian, kèm số chỗ còn) |
| POST | `/event-registrations` | Đăng ký tham dự → mã `EV…` |
| GET | `/event-registrations/<mã>`, `/event-registrations/<mã>/qr` | Xem đăng ký, QR điểm danh |
| POST | `/event-registrations/<mã>/cancel` | Hủy đăng ký `{email}` |
| GET/POST | `/groups` (`?phone=` \| `?email=`) | Tra cứu / gửi yêu cầu đặt vé đoàn (chờ duyệt) |
| GET | `/survey-config` | Bộ câu hỏi khảo sát |
| POST | `/surveys` | Gửi phiếu khảo sát |
| POST | `/contact-messages` | Gửi tin nhắn hỗ trợ |
| POST | `/customers/register`, `/customers/login`, `/customers/google` | Đăng ký / đăng nhập → `{token, customer}` |
| POST | `/customers/forgot-password`, `/customers/reset-password` | Quên mật khẩu bằng mã OTP qua email |
| GET/PUT | `/customers/me` | Hồ sơ (cần `Authorization: Bearer <token>`) |
| POST | `/customers/me/password` | Đổi mật khẩu |
| GET | `/customers/me/tickets` | Vé của tôi |

### API cán bộ tại cổng và quầy (`apps/staff`)

Đăng nhập bằng `POST /auth/login`, các API còn lại gửi kèm `Authorization: Bearer <token>` (token cán bộ; token khách bị từ chối với mã 401).
Tài khoản mẫu: `staff / staff123` (cán bộ), `manager / manager123` (quản lý), `admin / admin123` (quản trị); `linh.vu` đang bị khóa.
Token mang claim `staff_id` và `role` nên API phía quản lý dùng chung được token này.

| Phương thức | Đường dẫn | Chức năng |
|---|---|---|
| POST | `/auth/login` | `{username, password}` (username hoặc email) → `{token, user}`; tài khoản bị khóa báo lỗi |
| GET | `/auth/me` | Cán bộ đang đăng nhập |
| POST | `/staff/checkins` | Quét QR `{code, gate}` → `{ok, result, message, ticket, checkin}`; `result`: ok / used / cancelled / unpaid / wrong_date / not_found. Hợp lệ thì vé chuyển "Đã sử dụng" |
| GET | `/staff/checkins?date=&gate=&result=` | Lịch sử soát vé (mặc định hôm nay, kèm tên cán bộ) |
| GET | `/staff/checkins/summary?date=` | Số lượt soát, hợp lệ / không hợp lệ, số khách đã vào |
| GET | `/staff/groups?status=&date=&keyword=`, `/staff/groups/<id>` | Danh sách đoàn (chờ duyệt lên đầu) |
| POST | `/staff/groups/<id>/approve` `{note}` | Duyệt đoàn: ngày chưa qua, khung giờ không khóa và còn đủ chỗ |
| POST | `/staff/groups/<id>/reject` `{reason}` | Từ chối (bắt buộc lý do) |
| POST | `/staff/groups/<id>/checkin` `{gate}` | Đoàn đã duyệt vào cổng đúng ngày → "Đã tham quan" |
| GET | `/staff/tickets?status=&date=&keyword=` | Danh sách vé cho trang quản trị (mới nhất trước) |
| POST | `/staff/tickets` | Bán vé tại quầy: kiểm tra chỗ như đặt online, thu tiền ngay (email không bắt buộc) |
| PUT | `/staff/groups/<id>` | Sửa thông tin đoàn chờ duyệt / đã duyệt |
| POST | `/staff/tickets/<mã>/pay` | Thu tiền tại quầy: vé chờ thanh toán → đã thanh toán |
| POST | `/staff/tickets/<mã>/change` `{new_visit_date, new_time_slot, note}` | Đổi ngày / khung giờ tại quầy (đúng quy định 24 giờ, còn chỗ) |
| POST | `/staff/tickets/<mã>/cancel` `{reason, refund_method}` | Hủy vé tại quầy, tiền hoàn theo quy định (`refund_method`: cash / original / bank) |
| GET | `/staff/ticket-requests?status=&type=` | Yêu cầu đổi giờ / hủy vé của khách (chờ duyệt lên đầu) |
| POST | `/staff/ticket-requests/<id>/approve` `{note}` | Duyệt: đổi giờ thì kiểm tra lại chỗ trống rồi cập nhật vé; hủy thì vé "Đã hủy" + số tiền hoàn |
| POST | `/staff/ticket-requests/<id>/reject` `{reason}` | Từ chối (bắt buộc lý do), vé giữ nguyên |

Duyệt / từ chối đoàn và yêu cầu đổi / hủy vé đều gửi email cho khách (chưa cấu hình SMTP thì in ra terminal).
Trang quản trị (`checkin`, `tickets`, `orders`, `visitors`, `dashboard`) tự gọi các API này khi `USE_MOCK: false` và cán bộ đã đăng nhập.
Đổi / hủy tại quầy vẫn lưu một dòng `ticket_requests` (đã duyệt, `processed_by` = cán bộ) để tra soát và thống kê hoàn tiền.

Lỗi luôn trả về `{"message": "Câu thông báo tiếng Việt", "errors": {...}}` với mã 400 / 401 / 404.

## Quy định nghiệp vụ đã cài (trong `config/settings.py` → `MUSEUM`)

- Đặt vé: không chọn ngày quá khứ, tối đa 60 ngày tới, bảo tàng phải mở cửa ngày đó, khung giờ không bị khóa và còn đủ chỗ (sức chứa mặc định 60 khách / khung giờ), tối đa 20 vé / đơn. Vé chưa dùng mà qua ngày tham quan tự chuyển "Hết hạn".
- Đổi ngày / khung giờ: trước 08:00 ngày tham quan ít nhất 24 giờ. Hủy vé: trước 48 giờ hoàn 100%, 24–48 giờ hoàn 50%, dưới 24 giờ không hoàn (khớp trang `policies.html#refund`). Mỗi vé chỉ có 1 yêu cầu chờ xử lý.
- Sự kiện: chỉ nhận đăng ký khi "Sắp diễn ra", còn chỗ, mỗi email đăng ký 1 lần.
- Đoàn khách: 15–200 người, đăng ký trước ít nhất 2 ngày, trạng thái "Chờ duyệt".
- Khảo sát: điểm 1–5; nếu nhập mã vé thì vé phải đã vào cổng và mỗi vé khảo sát 1 lần.
- Mật khẩu khách băm PBKDF2; OTP 6 số hết hạn sau 10 phút, sai 5 lần phải gửi lại.

## Chưa làm (giai đoạn sau)

- **Phía quản lý**: quản lý sự kiện, thống kê (phần cán bộ cổng / quầy đã có ở `apps/staff`).
- Cổng thanh toán thật (VNPay / MoMo) thay cho `/tickets/<mã>/pay` giả lập.
