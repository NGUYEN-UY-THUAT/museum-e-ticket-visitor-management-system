from apps.core.testing import ApiTestCase


class ManagementApiTests(ApiTestCase):
    def login(self, username="admin", password="admin123"):
        r = self.post("/api/auth/login", {"username": username, "password": password})
        self.assertEqual(r.status_code, 200, r.data)
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + r.data["token"])

    def test_requires_manager_or_admin(self):
        self.assertEqual(self.client.get("/api/manager/statistics").status_code, 401)
        self.login("staff", "staff123")
        self.assertIn(self.client.get("/api/manager/statistics").status_code, (401, 403))
        self.login("manager", "manager123")
        self.assertEqual(self.client.get("/api/manager/statistics").status_code, 200)

    def test_statistics_shape(self):
        self.login()
        r = self.client.get("/api/manager/statistics")
        self.assertEqual(r.status_code, 200)
        for k in ("revenue", "tickets", "visitors", "checkedIn", "events", "eventRegistrations", "groups",
                  "groupVisitors", "survey", "byDay", "byType"):
            self.assertIn(k, r.data)
        self.assertGreater(r.data["tickets"], 0)
        self.assertEqual(r.data["visitors"], sum(x["visitors"] for x in r.data["byDay"]))
        self.assertEqual(self.client.get("/api/manager/statistics", {"from": "2030-01-02", "to": "2030-01-01"}).status_code, 400)
        empty = self.client.get("/api/manager/statistics", {"from": "2000-01-01", "to": "2000-01-02"}).data
        self.assertEqual(empty["tickets"], 0)

    def test_surveys_and_config(self):
        self.login("manager", "manager123")
        r = self.client.get("/api/manager/surveys")
        self.assertEqual(r.status_code, 200)
        self.assertGreaterEqual(len(r.data), 1)
        cfg = self.client.get("/api/manager/survey-config").data
        cfg["title"] = "Khảo sát mới"
        r = self.client.put("/api/manager/survey-config", cfg, format="json")
        self.assertEqual(r.status_code, 200, r.data)
        self.assertEqual(self.client.get("/api/survey-config").data["title"], "Khảo sát mới")
        cfg["questions"][0]["key"] = "hack"
        self.assertEqual(self.client.put("/api/manager/survey-config", cfg, format="json").status_code, 400)

    def test_settings(self):
        self.login()
        r = self.client.put("/api/manager/settings", {"hotline": "1900 1234", "open_time": "08:30"}, format="json")
        self.assertEqual(r.status_code, 200, r.data)
        self.assertEqual(self.client.get("/api/settings").data["hotline"], "1900 1234")
        r = self.client.put("/api/manager/settings", {"open_time": "18:00", "close_time": "08:00"}, format="json")
        self.assertEqual(r.status_code, 400)

    def test_users_admin_only(self):
        self.login("manager", "manager123")
        self.assertEqual(self.client.get("/api/manager/users").status_code, 403)
        self.login()
        users = self.client.get("/api/manager/users").data
        self.assertTrue(all("password_hash" not in u for u in users))

    def test_user_lifecycle(self):
        self.login()
        r = self.post("/api/manager/users", {"username": "new.staff", "password": "secret1", "full_name": "Nhân viên mới",
                                             "email": "new@baotang.vn", "role": "staff"})
        self.assertEqual(r.status_code, 201, r.data)
        uid = r.data["id"]
        self.assertEqual(self.post("/api/manager/users", {"username": "NEW.staff", "password": "secret1",
                                                          "full_name": "Trùng"}).status_code, 400)
        self.assertEqual(self.post("/api/auth/login", {"username": "new.staff", "password": "secret1"}).status_code, 200)
        self.assertEqual(self.client.put(f"/api/manager/users/{uid}", {"status": "locked"}, format="json").status_code, 200)
        self.assertEqual(self.post("/api/auth/login", {"username": "new.staff", "password": "secret1"}).status_code, 400)
        self.client.put(f"/api/manager/users/{uid}", {"status": "active"}, format="json")
        temp = self.post(f"/api/manager/users/{uid}/reset-password").data["temp_password"]
        self.assertEqual(self.post("/api/auth/login", {"username": "new.staff", "password": temp}).status_code, 200)

    def test_cannot_lock_self_or_last_admin(self):
        self.login()
        me = next(u for u in self.client.get("/api/manager/users").data if u["username"] == "admin")
        self.assertEqual(self.client.put(f"/api/manager/users/{me['id']}", {"status": "locked"}, format="json").status_code, 400)
        self.assertEqual(self.client.put(f"/api/manager/users/{me['id']}", {"role": "staff"}, format="json").status_code, 400)


class EventCheckinTests(ApiTestCase):
    def setUp(self):
        super().setUp()
        r = self.post("/api/auth/login", {"username": "staff", "password": "staff123"})
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + r.data["token"])

    def test_checkin_flow(self):
        regs = self.client.get("/api/staff/event-registrations", {"event_id": 1}).data
        self.assertGreater(len(regs), 0)
        reg = regs[0]
        r = self.post("/api/staff/event-checkins", {"code": reg["code"].lower(), "event_id": 1})
        self.assertTrue(r.data["ok"], r.data)
        self.assertTrue(r.data["registration"]["checked_in"])
        self.assertEqual(self.post("/api/staff/event-checkins", {"code": reg["code"], "event_id": 1}).data["result"], "already")
        self.assertEqual(self.post("/api/staff/event-checkins", {"code": reg["code"], "event_id": 2}).data["result"], "other_event")
        self.assertEqual(self.post("/api/staff/event-checkins", {"code": "EVXXXXXX", "event_id": 1}).data["result"], "not_found")
        r = self.post(f"/api/staff/event-registrations/{reg['id']}/undo-checkin")
        self.assertEqual(r.status_code, 200)
        self.assertFalse(r.data["checked_in"])

    def test_requires_event(self):
        self.assertEqual(self.client.get("/api/staff/event-registrations").status_code, 400)
        self.client.credentials()
        self.assertEqual(self.client.get("/api/staff/event-registrations", {"event_id": 1}).status_code, 401)
