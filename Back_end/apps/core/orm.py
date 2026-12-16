"""Lưu trữ bằng MySQL / MariaDB qua Django ORM (DATA_BACKEND=mysql).

OrmRepository có cùng các hàm với bản lưu trong RAM (all / filter / first / exists / get / create /
update / delete / atomic) và trả về dict có cùng dạng (ngày "YYYY-MM-DD", giờ "HH:MM", ngày giờ
"YYYY-MM-DDTHH:MM:SS" theo giờ Việt Nam, tiền là số nguyên) nên service, serializer, view giữ nguyên.
"""
import threading
from datetime import date, datetime, time
from decimal import Decimal

from django.apps import apps
from django.db import connection, models, transaction
from django.utils import timezone

_lock = threading.RLock()
_models = None


def model_for(table):
    """Tìm model theo tên bảng (db_table), ví dụ "tickets" -> apps.tickets.models.Ticket."""
    global _models
    if _models is None:
        _models = {m._meta.db_table: m for m in apps.get_models() if m.__module__.startswith("apps.")}
    if table not in _models:
        raise LookupError(f"Chưa có model cho bảng '{table}' (thêm model + migration trong apps/<app>/models.py)")
    return _models[table]


def _columns(model):
    """{tên khóa trong dict = tên cột trong MySQL: field}, ví dụ museum_id, approved_by."""
    return {f.column: f for f in model._meta.concrete_fields}


# ------------------------------------------------------------------ chuyển đổi giá trị
def to_db(field, value):
    """Giá trị từ service (chuỗi ngày, 0/1...) -> giá trị cho cột."""
    if value is None:
        return None
    if isinstance(field, models.DateTimeField):
        if isinstance(value, str):
            value = datetime.fromisoformat(value)
        elif isinstance(value, date) and not isinstance(value, datetime):
            value = datetime.combine(value, time.min)
        if timezone.is_naive(value):
            value = timezone.make_aware(value)  # chuỗi không có múi giờ = giờ Việt Nam
        return value
    if isinstance(field, models.ForeignKey):
        return int(value)
    if isinstance(field, models.JSONField):
        return value
    return field.to_python(value)


def from_db(field, value):
    """Giá trị trong cột -> giá trị giống bản lưu trong RAM."""
    if value is None:
        return None
    if isinstance(field, models.DateTimeField):
        return timezone.localtime(value).replace(tzinfo=None).isoformat(timespec="seconds")
    if isinstance(field, models.DateField):
        return value.isoformat()
    if isinstance(field, models.TimeField):
        return value.strftime("%H:%M")
    if isinstance(value, bool):
        return int(value)  # TINYINT 0/1 giống dữ liệu mẫu
    if isinstance(value, Decimal):
        return int(value) if value == value.to_integral_value() else float(value)
    return value


def to_dict(obj):
    return {col: from_db(f, getattr(obj, f.attname)) for col, f in _columns(type(obj)).items()}


def _values(model, data):
    """dict theo tên cột -> tham số cho ORM (theo attname của field)."""
    cols = _columns(model)
    unknown = sorted(set(data) - set(cols))
    if unknown:
        raise ValueError(f"Bảng {model._meta.db_table} không có cột: {', '.join(unknown)} (thêm vào model + makemigrations)")
    return {cols[k].attname: to_db(cols[k], v) for k, v in data.items()}


class OrmRepository:
    def __init__(self, table):
        self.name = table

    @property
    def model(self):
        return model_for(self.name)

    def _query(self, filters):
        """Lọc bằng SQL; điều kiện dạng hàm (lambda) thì lọc tiếp trong Python."""
        cols = _columns(self.model)
        sql, py = {}, {}
        for key, value in filters.items():
            if callable(value):
                py[key] = value
            elif key in cols:
                sql[cols[key].attname] = to_db(cols[key], value) if value is not None else None
            else:  # cột không tồn tại: giống bản RAM (row.get(key) == value)
                if value is not None:
                    return []
        rows = [to_dict(o) for o in self.model.objects.filter(**{(k + "__isnull" if v is None else k): (True if v is None else v)
                                                                    for k, v in sql.items()}).order_by("id")]
        return [r for r in rows if all(fn(r.get(k)) for k, fn in py.items())]

    def all(self):
        return [to_dict(o) for o in self.model.objects.order_by("id")]

    def filter(self, **filters):
        return self._query(filters)

    def first(self, **filters):
        rows = self.filter(**filters)
        return rows[0] if rows else None

    def exists(self, **filters):
        return self.first(**filters) is not None

    def get(self, pk):
        obj = self.model.objects.filter(pk=int(pk)).first()
        return to_dict(obj) if obj else None

    def create(self, data):
        data = {k: v for k, v in data.items() if k != "id"}  # id do CSDL cấp (AUTO_INCREMENT)
        obj = self.model.objects.create(**_values(self.model, data))
        obj.refresh_from_db()
        return to_dict(obj)

    def update(self, pk, data):
        data = {k: v for k, v in data.items() if k != "id"}
        values = _values(self.model, data)
        with transaction.atomic():
            if not self.model.objects.filter(pk=int(pk)).exists():
                return None
            if values:
                self.model.objects.filter(pk=int(pk)).update(**values)
        return self.get(pk)

    def delete(self, pk):
        deleted, _ = self.model.objects.filter(pk=int(pk)).delete()
        return deleted > 0

    def atomic(self):
        """Kiểm tra chỗ trống rồi ghi liền một mạch: khóa trong tiến trình + transaction của CSDL."""
        return _Atomic()


class _Atomic:
    def __enter__(self):
        _lock.acquire()
        self._tx = transaction.atomic()
        self._tx.__enter__()
        return self

    def __exit__(self, *exc):
        try:
            return self._tx.__exit__(*exc)
        finally:
            _lock.release()


class OrmKeyValue:
    """Cấu hình 1 bản ghi (settings, survey_config) lưu trong bảng app_config."""

    def __init__(self, name):
        self.name = name

    def _model(self):
        return model_for("app_config")

    def get(self):
        row = self._model().objects.filter(name=self.name).first()
        return dict(row.data) if row else {}

    def update(self, data):
        with transaction.atomic():
            row, _ = self._model().objects.select_for_update().get_or_create(name=self.name, defaults={"data": {}})
            row.data = {**row.data, **data}
            row.save()
        return dict(row.data)


# ------------------------------------------------------------------ dữ liệu mẫu
# Thứ tự nạp: bảng cha trước bảng con (khóa ngoại)
SEED_ORDER = ["museums", "customers", "users", "ticket_types", "tickets", "time_slots", "ticket_requests",
              "events", "event_registrations", "visitor_groups", "surveys", "contact_messages"]
KEY_VALUE_TABLES = ["settings", "survey_config"]


def all_tables():
    model_for("museums")
    return list(_models)


def clear_all():
    """Xóa sạch dữ liệu mọi bảng của dự án và đặt lại AUTO_INCREMENT."""
    tables = all_tables()
    with connection.cursor() as cursor:
        if connection.vendor == "mysql":
            cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
            for t in tables:
                cursor.execute(f"TRUNCATE TABLE `{t}`")
            cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        else:
            for t in reversed(SEED_ORDER + ["app_config", "checkins"]):
                if t in tables:
                    model_for(t).objects.all().delete()


def load_seed(data=None):
    """Ghi dữ liệu mẫu (apps.core.seed) vào CSDL, giữ nguyên id."""
    from .seed.data import build_seed

    data = data or build_seed()
    with transaction.atomic():
        for table in SEED_ORDER:
            rows = data.get(table) or []
            if rows:
                model = model_for(table)
                model.objects.bulk_create([model(**_values(model, row)) for row in rows])
        for name in KEY_VALUE_TABLES:
            if data.get(name):
                OrmKeyValue(name).update(data[name])


def reset():
    clear_all()
    load_seed()
