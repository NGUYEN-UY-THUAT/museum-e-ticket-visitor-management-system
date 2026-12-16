"""Backend MySQL của Django, nới yêu cầu phiên bản để chạy được MariaDB 10.4 (đi kèm XAMPP 8.x).

Django 5.2 đòi MariaDB >= 10.5 hoặc MySQL >= 8.0.11. XAMPP đang đóng gói MariaDB 10.4, nên lớp này
hạ mức tối thiểu xuống 10.4 và tắt câu lệnh INSERT ... RETURNING (MariaDB 10.5 mới có).
Với MySQL 8 hoặc MariaDB >= 10.5 thì chạy y như backend gốc django.db.backends.mysql.
"""
try:
    import MySQLdb  # noqa: F401  (mysqlclient - khuyên dùng)
except ImportError:  # chưa cài được mysqlclient thì dùng PyMySQL (pip install pymysql)
    try:
        import pymysql

        pymysql.install_as_MySQLdb()
    except ImportError:
        pass

from django.db.backends.mysql import base, features  # noqa: E402


class DatabaseFeatures(features.DatabaseFeatures):
    @property
    def minimum_database_version(self):
        if self.connection.mysql_is_mariadb:
            return (10, 4)
        return (8, 0, 11)

    @property
    def can_return_columns_from_insert(self):
        return self.connection.mysql_is_mariadb and self.connection.mysql_version >= (10, 5)

    @property
    def can_return_rows_from_bulk_insert(self):
        return self.can_return_columns_from_insert


class DatabaseWrapper(base.DatabaseWrapper):
    features_class = DatabaseFeatures
