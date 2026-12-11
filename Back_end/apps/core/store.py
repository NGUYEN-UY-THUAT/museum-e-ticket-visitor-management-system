"""Lớp lưu trữ dữ liệu (repository).

Hiện tại chưa có MySQL nên dữ liệu nằm trong RAM (MemoryStore) và được nạp dữ liệu mẫu
khi khởi động server; tắt server là dữ liệu mới bị mất.

Các service chỉ gọi Repository (all / filter / get / create / update / delete), không đụng
trực tiếp vào cách lưu. Khi làm MySQL, viết lớp OrmRepository dùng Django models có cùng các
hàm này và đổi DATA_BACKEND=mysql — service, serializer, view giữ nguyên.
"""
import copy
import threading

from django.conf import settings
from django.utils import timezone

from .seed.data import build_seed


class MemoryStore:
    """Các "bảng" là list các dict; khóa (lock) để an toàn khi nhiều request cùng lúc."""

    def __init__(self):
        self.lock = threading.RLock()
        self.reset()

    def reset(self):
        with self.lock:
            self.tables = build_seed()
            self.sequences = {
                name: max([row.get("id", 0) for row in rows] or [0])
                for name, rows in self.tables.items()
                if isinstance(rows, list)
            }

    def table(self, name):
        if name not in self.tables:
            self.tables[name] = []
            self.sequences[name] = 0
        return self.tables[name]

    def next_id(self, name):
        self.sequences[name] = self.sequences.get(name, 0) + 1
        return self.sequences[name]


_store = None


def get_store():
    global _store
    if _store is None:
        if settings.DATA_BACKEND != "memory":
            raise NotImplementedError(
                "DATA_BACKEND=%s chưa được hỗ trợ: phần MySQL (models + OrmRepository) chưa làm." % settings.DATA_BACKEND
            )
        _store = MemoryStore()
    return _store


def reset_store():
    """Nạp lại dữ liệu mẫu (dùng trong test)."""
    get_store().reset()


class Repository:
    """Truy cập một bảng. Tên bảng trùng tên bảng MySQL trong ERD (tickets, events, ...)."""

    def __init__(self, table):
        self.name = table

    @property
    def _store(self):
        return get_store()

    @staticmethod
    def _match(row, filters):
        for key, value in filters.items():
            if callable(value):
                if not value(row.get(key)):
                    return False
            elif row.get(key) != value:
                return False
        return True

    def all(self):
        with self._store.lock:
            return copy.deepcopy(self._store.table(self.name))

    def filter(self, **filters):
        """filter(status="paid") hoặc filter(visit_date=lambda d: d >= today)."""
        with self._store.lock:
            rows = [r for r in self._store.table(self.name) if self._match(r, filters)]
            return copy.deepcopy(rows)

    def first(self, **filters):
        rows = self.filter(**filters)
        return rows[0] if rows else None

    def exists(self, **filters):
        return self.first(**filters) is not None

    def get(self, pk):
        return self.first(id=int(pk))

    def create(self, data):
        with self._store.lock:
            row = dict(data)
            row["id"] = self._store.next_id(self.name)
            row.setdefault("created_at", timezone.now().isoformat(timespec="seconds"))
            self._store.table(self.name).append(row)
            return copy.deepcopy(row)

    def update(self, pk, data):
        with self._store.lock:
            for row in self._store.table(self.name):
                if row.get("id") == int(pk):
                    row.update(data)
                    return copy.deepcopy(row)
        return None

    def delete(self, pk):
        with self._store.lock:
            rows = self._store.table(self.name)
            for i, row in enumerate(rows):
                if row.get("id") == int(pk):
                    rows.pop(i)
                    return True
        return False

    def atomic(self):
        """Khối thao tác không bị chen ngang (kiểm tra chỗ trống rồi ghi). MySQL: transaction.atomic()."""
        return self._store.lock


class KeyValue:
    """Bảng cấu hình dạng 1 bản ghi (settings, survey_config)."""

    def __init__(self, name):
        self.name = name

    def get(self):
        store = get_store()
        with store.lock:
            return copy.deepcopy(store.tables.get(self.name) or {})

    def update(self, data):
        store = get_store()
        with store.lock:
            store.tables.setdefault(self.name, {}).update(data)
            return copy.deepcopy(store.tables[self.name])
