from apps.core.testing import ApiTestCase


class SupportApiTests(ApiTestCase):
    def test_send_message(self):
        r = self.post("/api/contact-messages", {"full_name": "A", "email": "a@b.vn", "message": "Cho hỏi giờ mở cửa ngày lễ?", "ticket_code": "tk1"})
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual((r.data["status"], r.data["ticket_code"]), ("new", "TK1"))
        self.assertEqual(self.post("/api/contact-messages", {"full_name": "A", "email": "a@b.vn", "message": "ngắn"}).status_code, 400)
