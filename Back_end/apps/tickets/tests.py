from datetime import timedelta

from django.test import override_settings

from apps.core.store import Repository
from apps.core.testing import ApiTestCase
from apps.core.utils import today


class TicketApiTests(ApiTestCase):
    def booking(self, **kw):
        data = {"museum_id": 1, "customer_name": "Trần  Văn   Test", "email": "Test@Mail.com", "phone": "0901 111 222",
                "ticket_type_id": 1, "quantity": 2, "visit_date": self.next_open_day().isoformat(),
                "time_slot": "10:00 - 12:00", "status": "paid", "total": 1}
        data.update(kw)
        return self.post("/api/tickets", data)

    def test_types(self):
        r = self.client.get("/api/ticket-types")
        self.assertEqual([t["id"] for t in r.data], [1, 2, 3, 4])

    def test_book_ticket_server_computes_total_and_code(self):
        r = self.booking()
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(r.data["total"], 100000)  # không tin total=1 từ frontend
        self.assertRegex(r.data["code"], r"^TK[A-Z0-9]{8}$")
        self.assertEqual(r.data["status"], "paid")
        self.assertEqual(r.data["customer_name"], "Trần Văn Test")
        self.assertEqual(r.data["email"], "test@mail.com")
        self.assertEqual(r.data["phone"], "0901111222")
        self.assertTrue(r.data["qr_url"].endswith(f"/api/tickets/{r.data['code']}/qr"))

    def test_qr_png(self):
        r = self.client.get("/api/tickets/TK7A1X9QZ2/qr")
        self.assertEqual(r["Content-Type"], "image/png")
        self.assertTrue(r.content.startswith(b"\x89PNG"))
        self.assertEqual(self.client.get("/api/tickets/TKNOPE/qr").status_code, 404)

    def test_validation_messages(self):
        r = self.booking(email="sai-email", quantity=0)
        self.assertEqual(r.status_code, 400)
        self.assertIn("message", r.json())
        self.assertIn("email", r.data["errors"])

    def test_past_date_and_closed_day_rejected(self):
        r = self.booking(visit_date=(today() - timedelta(days=1)).isoformat())
        self.assertIn("quá khứ", r.json()["message"])
        monday = today() + timedelta(days=(7 - today().weekday()) % 7 or 7)
        r = self.booking(visit_date=monday.isoformat())
        self.assertIn("không mở cửa", r.json()["message"])

    def test_slot_capacity(self):
        day = self.next_open_day(3)
        Repository("time_slots").create({"museum_id": 1, "date": day.isoformat(), "slot": "08:00 - 10:00", "capacity": 4, "locked": 0})
        self.assertEqual(self.booking(visit_date=day.isoformat(), time_slot="08:00 - 10:00", quantity=3).status_code, 201)
        r = self.booking(visit_date=day.isoformat(), time_slot="08:00 - 10:00", quantity=2)
        self.assertIn("chỉ còn 1 chỗ", r.json()["message"])
        cells = self.client.get("/api/time-slots", {"museum_id": 1, "date": day.isoformat()}).data
        cell = next(c for c in cells if c["slot"] == "08:00 - 10:00")
        self.assertEqual((cell["capacity"], cell["booked"], cell["remaining"], cell["level"]), (4, 3, 1, "busy"))

    @override_settings(MUSEUM={**__import__("django.conf").conf.settings.MUSEUM, "MOCK_PAYMENT": True})
    def test_pending_then_pay(self):
        r = self.booking(status="", payment_method="online")
        self.assertEqual(r.data["status"], "pending")
        r = self.post(f"/api/tickets/{r.data['code']}/pay")
        self.assertEqual(r.data["status"], "paid")

    def test_lookup(self):
        # chỉ biết email / SĐT thì không xem được vé (mã vé, QR)
        self.assertEqual(self.client.get("/api/tickets", {"email": "an@gmail.com"}).status_code, 400)
        self.assertEqual(self.client.get("/api/tickets", {"phone": "0901 234 567"}).status_code, 400)
        self.assertEqual(self.client.get("/api/tickets").status_code, 400)
        self.assertEqual(self.client.get("/api/tickets/1").status_code, 404)
        code = self.client.get("/api/tickets/code/TK7A1X9QZ2").data["code"]
        self.assertEqual(len(self.client.get("/api/tickets", {"code": code}).data), 1)

    @override_settings(DEBUG=True)
    def test_lookup_with_otp(self):
        r = self.post("/api/tickets/lookup/otp", {"contact": "0901 234 567"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["sent_to"], ["an***@gmail.com"])
        self.assertEqual(self.post("/api/tickets/lookup", {"contact": "0901234567", "otp": "000000"}).status_code, 400)
        r = self.post("/api/tickets/lookup", {"contact": "0901234567", "otp": r.data["demo_otp"]})
        self.assertEqual(r.status_code, 200, r.data)
        self.assertEqual(len(r.data), 2)
        # OTP chỉ dùng 1 lần
        self.assertEqual(self.post("/api/tickets/lookup", {"contact": "0901234567", "otp": "123456"}).status_code, 400)

    @override_settings(DEBUG=True)
    def test_lookup_otp_does_not_reveal_unknown_contact(self):
        r = self.post("/api/tickets/lookup/otp", {"contact": "khongco@example.com"})
        self.assertEqual(r.status_code, 200)
        self.assertNotIn("demo_otp", r.data)
        self.assertNotIn("sent_to", r.data)

    @override_settings(DEBUG=True)
    def test_lookup_otp_attempt_limit(self):
        otp = self.post("/api/tickets/lookup/otp", {"contact": "an@gmail.com"}).data["demo_otp"]
        for _ in range(5):
            self.post("/api/tickets/lookup", {"contact": "an@gmail.com", "otp": "000000"})
        self.assertEqual(self.post("/api/tickets/lookup", {"contact": "an@gmail.com", "otp": otp}).status_code, 400)

    def test_cancel_request_refund_rate(self):
        # vé TK8R9S1TU2: tham quan sau 6 ngày -> hoàn 100%
        r = self.post("/api/ticket-requests", {"ticket_code": "TK8R9S1TU2", "type": "cancel", "reason": "Bận"})
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual((r.data["refund_rate"], r.data["refund_amount"]), (1, 100000))
        r = self.post("/api/ticket-requests", {"ticket_code": "TK8R9S1TU2", "type": "cancel"})
        self.assertIn("chờ xử lý", r.json()["message"])

    def test_change_request_rules(self):
        # vé đã dùng không đổi được
        r = self.post("/api/ticket-requests", {"ticket_code": "TK8B2Y0RW3", "type": "change",
                                                "new_visit_date": self.next_open_day(3).isoformat(), "new_time_slot": "08:00 - 10:00"})
        self.assertEqual(r.status_code, 400)
        r = self.post("/api/ticket-requests", {"ticket_code": "TK7M8N9PQ1", "type": "change",
                                                "new_visit_date": self.next_open_day(4).isoformat(), "new_time_slot": "13:30 - 15:30"})
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(len(self.client.get("/api/ticket-requests", {"ticket_code": "TK7M8N9PQ1"}).data), 1)

    def test_bank_refund_needs_account(self):
        r = self.post("/api/ticket-requests", {"ticket_code": "TK8R9S1TU2", "type": "cancel", "refund_method": "bank"})
        self.assertEqual(r.status_code, 400)
