from apps.core.testing import ApiTestCase


class CoreApiTests(ApiTestCase):
    def test_health_settings_options(self):
        self.assertEqual(self.client.get("/api/health").json()["status"], "ok")
        self.assertEqual(self.client.get("/api/settings").data["hotline"], "1900 8899")
        self.assertEqual(len(self.client.get("/api/options").data["time_slots"]), 4)

    def test_cors_header(self):
        r = self.client.get("/api/events", HTTP_ORIGIN="http://127.0.0.1:5500")
        self.assertIn("access-control-allow-origin", {k.lower() for k in r.headers})


class RepositoryTests(ApiTestCase):
    """Chạy ở cả hai chế độ: Repository trả về dict cùng dạng dù lưu trong RAM hay MySQL."""

    def test_row_shape(self):
        from apps.core.store import Repository

        t = Repository("tickets").first(code="TK7A1X9QZ2")
        self.assertEqual(t["museum_id"], 1)
        self.assertRegex(t["visit_date"], r"^\d{4}-\d{2}-\d{2}$")
        self.assertIsInstance(t["total"], int)
        self.assertEqual(Repository("museums").get(1)["open_time"], "08:00")
        self.assertEqual(Repository("museums").get(1)["open_days"], [2, 3, 4, 5, 6, 0])
        self.assertIsNone(Repository("tickets").first(code="tk7a1x9qz2"))  # mã vé phân biệt hoa thường
        self.assertEqual(len(Repository("tickets").filter(customer_id=None)), 7)

    def test_create_update_delete(self):
        from apps.core.store import KeyValue, Repository

        repo = Repository("contact_messages")
        m = repo.create({"full_name": "Thử", "email": "a@b.vn", "message": "Xin chào", "status": "new"})
        self.assertEqual(m["id"], 1)
        self.assertRegex(m["created_at"], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}")
        self.assertEqual(repo.update(m["id"], {"status": "done"})["status"], "done")
        self.assertIsNone(repo.update(999, {"status": "done"}))
        self.assertTrue(repo.delete(m["id"]))
        self.assertFalse(repo.delete(m["id"]))
        self.assertEqual(len(repo.filter(status=lambda s: s in ("new", "done"))), 0)
        KeyValue("survey_config").update({"title": "Mới"})
        self.assertEqual(KeyValue("survey_config").get()["title"], "Mới")


class MysqlOnlyTests(ApiTestCase):
    def setUp(self):
        from apps.core.store import use_database

        if not use_database():
            self.skipTest("Chỉ chạy khi DATA_BACKEND=mysql")
        super().setUp()

    def test_unknown_column_is_reported(self):
        from apps.core.store import Repository

        with self.assertRaisesMessage(ValueError, "không có cột: abc"):
            Repository("tickets").update(1, {"abc": 1})

    def test_seed_command(self):
        from io import StringIO

        from django.core.management import CommandError, call_command

        with self.assertRaises(CommandError):
            call_command("seed_data", stdout=StringIO())
        out = StringIO()
        call_command("seed_data", "--reset", stdout=out)
        self.assertIn("tickets: 9", out.getvalue())
