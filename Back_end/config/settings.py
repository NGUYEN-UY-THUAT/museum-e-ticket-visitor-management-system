"""Cấu hình Django cho backend Bảo tàng Di sản.

Nơi lưu dữ liệu chọn bằng DATA_BACKEND trong file .env:
- memory (mặc định): dữ liệu mẫu trong RAM, không cần cài CSDL (apps.core.store).
- mysql: MySQL 8 / MariaDB (kể cả MariaDB 10.4 của XAMPP). Cài requirements-mysql.txt,
  chạy `python manage.py migrate` rồi `python manage.py seed_data` (xem README.md).
"""
from datetime import timedelta
from pathlib import Path
import os

try:
    from dotenv import load_dotenv
except ImportError:  # python-dotenv chưa cài thì bỏ qua, vẫn đọc biến môi trường
    load_dotenv = None

BASE_DIR = Path(__file__).resolve().parent.parent
if load_dotenv:
    load_dotenv(BASE_DIR / ".env")


def env(name, default=""):
    return os.environ.get(name, default)


def env_bool(name, default=False):
    return env(name, "1" if default else "0").strip().lower() in ("1", "true", "yes", "on")


def env_list(name, default=""):
    return [x.strip() for x in env(name, default).split(",") if x.strip()]


DEBUG = env_bool("DJANGO_DEBUG", True)
# Khóa bí mật lấy từ biến môi trường / file .env (không ghi vào mã nguồn).
# Lúc phát triển mà chưa đặt thì sinh khóa tạm mỗi lần chạy (token đăng nhập cũ sẽ hết hiệu lực khi khởi động lại).
SECRET_KEY = env("DJANGO_SECRET_KEY")
if not SECRET_KEY:
    if not DEBUG:
        from django.core.exceptions import ImproperlyConfigured

        raise ImproperlyConfigured("Chưa đặt DJANGO_SECRET_KEY trong file .env")
    from django.core.management.utils import get_random_secret_key

    SECRET_KEY = get_random_secret_key()
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,testserver")
# Render tự đặt biến RENDER_EXTERNAL_HOSTNAME (vd. museum-api.onrender.com): cho phép luôn tên miền này
if env("RENDER_EXTERNAL_HOSTNAME"):
    ALLOWED_HOSTS.append(env("RENDER_EXTERNAL_HOSTNAME"))
# Chạy sau proxy HTTPS của Render: tin header X-Forwarded-Proto để Django biết request là https
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

INSTALLED_APPS = [
    # contenttypes + auth: cần cho simplejwt (bảng tài khoản của dự án là customers và users, không dùng auth_user)
    "django.contrib.contenttypes",
    "django.contrib.auth",
    "django.contrib.staticfiles",
    "corsheaders",
    "rest_framework",
    # Ứng dụng của dự án
    "apps.core",
    "apps.museums",
    "apps.tickets",
    "apps.events",
    "apps.groups",
    "apps.surveys",
    "apps.customers",
    "apps.support",
    "apps.staff",  # cán bộ tại cổng và quầy: đăng nhập, soát vé, duyệt đoàn, đổi / hủy / hoàn vé
]

MIDDLEWARE = [
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
APPEND_SLASH = False  # frontend gọi /api/tickets (không có dấu / ở cuối)

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {"context_processors": ["django.template.context_processors.request"]},
    }
]

# ---------------------------------------------------------------------------
# Cơ sở dữ liệu
# ---------------------------------------------------------------------------
DATA_BACKEND = env("DATA_BACKEND", "memory")  # memory | mysql

if DATA_BACKEND == "mysql":
    DATABASES = {
        "default": {
            # = django.db.backends.mysql, thêm hỗ trợ MariaDB 10.4 của XAMPP (config/db_mysql/base.py)
            "ENGINE": "config.db_mysql",
            "NAME": env("DB_NAME", "museum_db"),
            "USER": env("DB_USER", "root"),
            "PASSWORD": env("DB_PASSWORD"),
            "HOST": env("DB_HOST", "127.0.0.1"),
            "PORT": env("DB_PORT", "3306"),
            "OPTIONS": {"charset": "utf8mb4", "init_command": "SET sql_mode='STRICT_TRANS_TABLES'"},
            # Giữ kết nối 60 giây và kiểm tra trước khi dùng lại (CSDL trên cloud hay tự cắt kết nối rảnh)
            "CONN_MAX_AGE": int(env("DB_CONN_MAX_AGE", "0")),
            "CONN_HEALTH_CHECKS": True,
            "TEST": {"NAME": env("DB_TEST_NAME", "test_" + env("DB_NAME", "museum_db")),
                     "CHARSET": "utf8mb4", "COLLATION": "utf8mb4_unicode_ci"},
        }
    }
    # Kết nối mã hóa TLS, bắt buộc với CSDL trên cloud (TiDB Cloud, Aiven...). DB_SSL=1 để bật.
    # DB_SSL_CA: đường dẫn file chứng chỉ CA; để trống thì dùng bộ CA công cộng của certifi (đủ cho TiDB Cloud).
    if env_bool("DB_SSL"):
        _ca = env("DB_SSL_CA")
        if not _ca:
            try:
                import certifi

                _ca = certifi.where()
            except ImportError:
                _ca = "/etc/ssl/certs/ca-certificates.crt"  # bộ CA của Ubuntu / Debian
        DATABASES["default"]["OPTIONS"]["ssl"] = {"ca": _ca}
elif DATA_BACKEND == "memory":
    DATABASES = {}  # dữ liệu trong RAM, không dùng cơ sở dữ liệu
else:
    from django.core.exceptions import ImproperlyConfigured

    raise ImproperlyConfigured("DATA_BACKEND chỉ nhận memory hoặc mysql")

# Bộ nhớ đệm trong RAM: dùng lưu mã OTP quên mật khẩu (không cần CSDL)
CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}

# Mật khẩu khách được băm PBKDF2 (chuẩn của Django) trước khi lưu
PASSWORD_HASHERS = ["django.contrib.auth.hashers.PBKDF2PasswordHasher"]

LANGUAGE_CODE = "vi"
TIME_ZONE = "Asia/Ho_Chi_Minh"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# ---------------------------------------------------------------------------
# Django REST Framework
# ---------------------------------------------------------------------------
REST_FRAMEWORK = {
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PARSER_CLASSES": ["rest_framework.parsers.JSONParser"],
    "DEFAULT_AUTHENTICATION_CLASSES": ["apps.customers.authentication.CustomerJWTAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.AllowAny"],
    "UNAUTHENTICATED_USER": None,  # chưa bật django.contrib.auth
    "EXCEPTION_HANDLER": "apps.core.exceptions.api_exception_handler",
    "DATE_FORMAT": "%Y-%m-%d",
}

SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(days=7),
    "SIGNING_KEY": SECRET_KEY,
    "AUTH_HEADER_TYPES": ("Bearer",),
}

# ---------------------------------------------------------------------------
# CORS: cho frontend HTML/CSS/JS gọi API
# ---------------------------------------------------------------------------
CORS_ALLOWED_ORIGINS = env_list("CORS_ALLOWED_ORIGINS", "http://127.0.0.1:5500,http://localhost:5500")
CORS_ALLOW_ALL_ORIGINS = DEBUG  # lúc phát triển cho phép mọi nguồn (kể cả mở file HTML trực tiếp)

# ---------------------------------------------------------------------------
# Email (OTP quên mật khẩu, gửi vé). Không cấu hình SMTP thì in ra terminal.
# ---------------------------------------------------------------------------
EMAIL_HOST = env("EMAIL_HOST")
if EMAIL_HOST:
    EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    EMAIL_PORT = int(env("EMAIL_PORT", "587"))
    EMAIL_HOST_USER = env("EMAIL_HOST_USER")
    EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD")
    EMAIL_USE_TLS = True
else:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", "Bảo tàng Di sản <no-reply@baotangdisan.vn>")

# ---------------------------------------------------------------------------
# Quy định nghiệp vụ (khớp frontend: APP_CONFIG và trang policies.html)
# ---------------------------------------------------------------------------
MUSEUM = {
    "TIME_SLOTS": ["08:00 - 10:00", "10:00 - 12:00", "13:30 - 15:30", "15:30 - 17:00"],
    "DEFAULT_SLOT_CAPACITY": 60,
    "MAX_TICKETS_PER_ORDER": 20,
    "BOOKING_DAYS_AHEAD": 60,       # chỉ đặt vé trong 60 ngày tới
    "OPEN_HOUR": 8,                 # mốc tính thời hạn đổi / hủy vé (08:00 ngày tham quan)
    "CHANGE_MIN_HOURS": 24,         # đổi ngày/khung giờ: trước ít nhất 24 giờ
    "REFUND_RULES": [(48, 1.0), (24, 0.5)],  # >=48h hoàn 100%, 24-48h hoàn 50%, <24h không hoàn
    "GROUP_MIN_SIZE": 15,
    "GROUP_MAX_SIZE": 200,
    "GROUP_MIN_DAYS_AHEAD": 2,      # đoàn khách đăng ký trước ít nhất 2 ngày
    "OTP_TTL_SECONDS": 600,
    "MOCK_PAYMENT": env_bool("MOCK_PAYMENT", True),
    "GOOGLE_CLIENT_ID": env("GOOGLE_CLIENT_ID"),
    "PARTNER_COUNT": 124,
}
