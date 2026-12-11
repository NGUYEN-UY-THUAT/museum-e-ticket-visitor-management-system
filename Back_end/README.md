# Backend – Hệ thống vé điện tử & quản lý khách tham quan bảo tàng

Django 5.2 + Django REST Framework. **Giai đoạn 1: phía khách tham quan, chưa cần cơ sở dữ liệu.**
Dữ liệu đang nằm trong RAM và được nạp sẵn dữ liệu mẫu (giống dữ liệu giả của frontend), tắt server là dữ liệu mới mất.
Khi làm MySQL chỉ thay lớp lưu trữ (`apps/core/store.py`), còn service / serializer / view giữ nguyên.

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
Chạy kiểm thử tự động: `python manage.py test` (33 test, không cần CSDL).

**Nối với frontend:** trong `Front_end/js/config/api.config.js` đổi `USE_MOCK: true` thành `USE_MOCK: false`
(`BASE_URL` đã là `http://localhost:8000/api`). Mở frontend bằng Live Server (cổng 5500).

Dữ liệu mẫu (kể cả tài khoản khách để thử) nằm trong `apps/core/seed/data.py`. Email (OTP, vé) chưa cấu hình SMTP thì in ra cửa sổ terminal đang chạy server.

## Hướng dẫn cho nhóm

- **Làm MySQL:** viết `models.py` cho từng app theo ERD, rồi viết lớp Repository dùng ORM cùng tên hàm với `apps/core/store.py` (`all / filter / first / get / create / update / delete / atomic`). Đặt `DATA_BACKEND=mysql`, `pip install -r requirements-mysql.txt`, `python manage.py makemigrations && python manage.py migrate`. Service và view không cần sửa.
- **Làm phía cán bộ:** tạo app mới (ví dụ `apps/staff`, `apps/checkins`), thêm vào `INSTALLED_APPS` và `config/urls.py`. Dùng lại `services` sẵn có (ví dụ `apps.tickets.services.get_by_code` để soát vé). Endpoint frontend quản trị đang gọi nằm trong `Front_end/js/config/api.config.js`.
- Mỗi thay đổi thêm test vào `tests.py` của app và chạy `python manage.py test` trước khi mở PR.
- Không commit file `.env` (đã có trong `.gitignore`); thêm biến mới thì ghi vào `.env.example`.

## Cấu trúc thư mục

```
Back_end/
├── manage.py
├── requirements.txt          # thư viện giai đoạn này
├── requirements-mysql.txt    # cài thêm mysqlclient khi làm CSDL
├── .env.example              # mẫu cấu hình (chép thành .env)
├── config/
│   ├── settings.py           # cấu hình: CORS, JWT, email, DATA_BACKEND (memory | mysql), quy định nghiệp vụ
│   ├── urls.py               # gom URL các app dưới /api/
│   └── wsgi.py, asgi.py
└── apps/
    ├── core/                 # dùng chung
    │   ├── store.py          # lớp lưu trữ (Repository) – hiện là RAM, sau này đổi sang MySQL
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
    └── support/              # tin nhắn trang Liên hệ
```

Mỗi app chia theo lớp: `urls.py` (đường dẫn) → `views.py` (nhận request, trả JSON) →
`serializers.py` (kiểm tra dữ liệu) → `services.py` (quy tắc nghiệp vụ) → `Repository` (lưu trữ). `tests.py` là kiểm thử.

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

Lỗi luôn trả về `{"message": "Câu thông báo tiếng Việt", "errors": {...}}` với mã 400 / 401 / 404.

## Quy định nghiệp vụ đã cài (trong `config/settings.py` → `MUSEUM`)

- Đặt vé: không chọn ngày quá khứ, tối đa 60 ngày tới, bảo tàng phải mở cửa ngày đó, khung giờ không bị khóa và còn đủ chỗ (sức chứa mặc định 60 khách / khung giờ), tối đa 20 vé / đơn. Vé chưa dùng mà qua ngày tham quan tự chuyển "Hết hạn".
- Đổi ngày / khung giờ: trước 08:00 ngày tham quan ít nhất 24 giờ. Hủy vé: trước 48 giờ hoàn 100%, 24–48 giờ hoàn 50%, dưới 24 giờ không hoàn (khớp trang `policies.html#refund`). Mỗi vé chỉ có 1 yêu cầu chờ xử lý.
- Sự kiện: chỉ nhận đăng ký khi "Sắp diễn ra", còn chỗ, mỗi email đăng ký 1 lần.
- Đoàn khách: 15–200 người, đăng ký trước ít nhất 2 ngày, trạng thái "Chờ duyệt".
- Khảo sát: điểm 1–5; nếu nhập mã vé thì vé phải đã vào cổng và mỗi vé khảo sát 1 lần.
- Mật khẩu khách băm PBKDF2; OTP 6 số hết hạn sau 10 phút, sai 5 lần phải gửi lại.

## Chưa làm (giai đoạn sau)

- **MySQL**: viết `models.py` theo ERD (`uml/src/12_erd.puml`), `makemigrations`, lớp Repository dùng ORM, đặt `DATA_BACKEND=mysql` và cài `requirements-mysql.txt`.
- **Phía cán bộ**: đăng nhập cán bộ, soát vé QR tại cổng, duyệt đoàn / yêu cầu đổi vé, quản lý sự kiện, thống kê.
- Cổng thanh toán thật (VNPay / MoMo) thay cho `/tickets/<mã>/pay` giả lập.
