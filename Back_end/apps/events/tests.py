from apps.core.testing import ApiTestCase


class EventApiTests(ApiTestCase):
    def reg(self, **kw):
        data = {"event_id": 2, "full_name": "Khách Test", "email": "khach@test.vn", "phone": "0912000111", "attendees": 2}
        data.update(kw)
        return self.post("/api/event-registrations", data)

    def test_list_upcoming(self):
        r = self.client.get("/api/events", {"status": "upcoming"})
        self.assertEqual([e["id"] for e in r.data], [1, 2])

    def test_register_and_capacity_counter(self):
        r = self.reg()
        self.assertEqual(r.status_code, 201, r.data)
        self.assertRegex(r.data["code"], r"^EV[A-Z0-9]{6}$")
        self.assertEqual(self.client.get("/api/events/2").data["registered"], 3)
        self.assertIn("đã đăng ký", self.reg().json()["message"])

    def test_full_and_finished(self):
        from apps.core.store import Repository
        Repository("events").update(2, {"capacity": 2})
        self.assertIn("Chỉ còn 1 chỗ", self.reg().json()["message"])
        self.assertIn("không còn nhận", self.reg(event_id=3).json()["message"])

    def test_cancel_registration(self):
        code = self.reg().data["code"]
        self.assertEqual(self.post(f"/api/event-registrations/{code}/cancel", {"email": "sai@test.vn"}).status_code, 400)
        self.assertEqual(self.post(f"/api/event-registrations/{code}/cancel", {"email": "khach@test.vn"}).status_code, 200)
        self.assertEqual(self.client.get("/api/events/2").data["registered"], 1)
