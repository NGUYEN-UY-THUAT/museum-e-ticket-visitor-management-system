from datetime import timedelta

from apps.core.store import Repository
from apps.core.testing import ApiTestCase
from apps.core.utils import today


class StaffApiTestCase(ApiTestCase):
    def login(self, username="staff", password="staff123"):
        r = self.post("/api/auth/login", {"username": username, "password": password})
        self.assertEqual(r.status_code, 200, r.data)
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + r.data["token"])
        return r.data


class StaffAuthTests(StaffApiTestCase):
    def test_login_and_me(self):
        data = self.login()
        self.assertEqual(data["user"]["role"], "staff")
        self.assertNotIn("password_hash", data["user"])
        self.assertTrue(data["user"]["last_login"])
        r = self.client.get("/api/auth/me")
        self.assertEqual(r.data["username"], "staff")

    def test_login_by_email_case_insensitive(self):
        self.assertEqual(self.login("HAI.TRAN@baotangdisan.vn")["user"]["username"], "staff")

    def test_wrong_password_and_locked(self):
        r = self.post("/api/auth/login", {"username": "staff", "password": "sai"})
        self.assertEqual(r.status_code, 400)
        self.assertIn("Sai tên đăng nhập", r.json()["message"])
        r = self.post("/api/auth/login", {"username": "linh.vu", "password": "staff123"})
        self.assertIn("bị khóa", r.json()["message"])

    def test_staff_api_needs_staff_token(self):
        self.assertEqual(self.client.get("/api/staff/groups").status_code, 401)
        # token khách không dùng được cho API cán bộ
        r = self.post("/api/customers/login", {"account": "an@gmail.com", "password": "123456"})
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + r.data["token"])
        self.assertEqual(self.client.get("/api/staff/groups").status_code, 401)

    def test_token_stops_working_when_locked(self):
        data = self.login()
        Repository("users").update(data["user"]["id"], {"status": "locked"})
        self.assertEqual(self.client.get("/api/auth/me").status_code, 401)

    def test_manager_token_claims(self):
        from rest_framework_simplejwt.tokens import AccessToken

        data = self.login("manager", "manager123")
        token = AccessToken(data["token"])
        self.assertEqual((token["role"], token["staff_id"]), ("manager", data["user"]["id"]))


class GateCheckinTests(StaffApiTestCase):
    def setUp(self):
        super().setUp()
        self.login()

    def scan(self, code, gate="Cổng chính"):
        return self.post("/api/staff/checkins", {"code": code, "gate": gate})

    def test_valid_ticket_then_reused(self):
        r = self.scan("tk7a1x9qz2")
        self.assertTrue(r.data["ok"], r.data)
        self.assertEqual(r.data["result"], "ok")
        self.assertEqual(r.data["ticket"]["status"], "used")
        self.assertIn("2 khách", r.data["message"])
        r = self.scan("TK7A1X9QZ2")
        self.assertEqual((r.data["ok"], r.data["result"]), (False, "used"))

    def test_qr_content_can_be_url(self):
        r = self.scan("http://localhost:8000/api/tickets/TK7A1X9QZ2/qr")
        self.assertEqual(r.data["result"], "ok")

    def test_invalid_results(self):
        self.assertEqual(self.scan("TKKHONGCO").data["result"], "not_found")
        self.assertEqual(self.scan("TK9C3Z1SV4").data["result"], "unpaid")
        self.assertEqual(self.scan("TK0D4A2TU5").data["result"], "wrong_date")   # hết hạn
        self.assertEqual(self.scan("TK5E6F7GH8").data["result"], "wrong_date")   # vé ngày khác
        Repository("tickets").update(1, {"status": "cancelled"})
        self.assertEqual(self.scan("TK7A1X9QZ2").data["result"], "cancelled")

    def test_history_and_summary(self):
        self.scan("TK7A1X9QZ2")
        self.scan("TKKHONGCO", gate="Cổng phụ")
        rows = [c for c in self.client.get("/api/staff/checkins").data if c["id"] != 1]  # bỏ lượt có sẵn trong dữ liệu mẫu
        self.assertEqual([c["result"] for c in rows], ["not_found", "ok"])
        self.assertEqual(rows[0]["staff_name"], "Trần Đức Hải")
        self.assertEqual(len(self.client.get("/api/staff/checkins", {"gate": "Cổng phụ"}).data), 1)
        s = self.client.get("/api/staff/checkins/summary").data
        # 1 lượt có sẵn trong dữ liệu mẫu (TK8B2Y0RW3, 1 khách) + 2 lượt vừa quét
        self.assertEqual((s["scans"], s["valid"], s["invalid"], s["visitors"]), (3, 2, 1, 3))

    def test_missing_code(self):
        self.assertEqual(self.post("/api/staff/checkins", {"gate": "Cổng chính"}).status_code, 400)


class GroupApprovalTests(StaffApiTestCase):
    def setUp(self):
        super().setUp()
        self.login()

    def test_list_pending_first(self):
        rows = self.client.get("/api/staff/groups").data
        self.assertEqual(rows[0]["status"], "pending")
        self.assertEqual(len(self.client.get("/api/staff/groups", {"status": "approved"}).data), 1)

    def test_approve(self):
        r = self.post("/api/staff/groups/2/approve", {"note": "Đã gọi xác nhận"})
        self.assertEqual(r.status_code, 200, r.data)
        self.assertEqual((r.data["status"], r.data["approved_by"], r.data["staff_note"]), ("approved", 2, "Đã gọi xác nhận"))
        self.assertIn("đang chờ", self.post("/api/staff/groups/2/approve").json()["message"])

    def test_approve_checks_capacity(self):
        g = Repository("visitor_groups").get(2)
        Repository("time_slots").create({"museum_id": 1, "date": g["visit_date"], "slot": g["time_slot"], "capacity": 20, "locked": 0})
        r = self.post("/api/staff/groups/2/approve")
        self.assertEqual(r.status_code, 400)
        self.assertIn("chỉ còn 20 chỗ", r.json()["message"])

    def test_reject_needs_reason(self):
        self.assertEqual(self.post("/api/staff/groups/2/reject").status_code, 400)
        r = self.post("/api/staff/groups/2/reject", {"reason": "Hết hướng dẫn viên tiếng Anh"})
        self.assertEqual((r.data["status"], r.data["staff_note"]), ("rejected", "Hết hướng dẫn viên tiếng Anh"))

    def test_group_checkin(self):
        self.assertIn("chưa được duyệt", self.post("/api/staff/groups/2/checkin").json()["message"])
        self.assertIn("ngày", self.post("/api/staff/groups/1/checkin").json()["message"])  # đoàn ngày khác
        Repository("visitor_groups").update(1, {"visit_date": today().isoformat()})
        r = self.post("/api/staff/groups/1/checkin", {"gate": "Cổng đoàn khách"})
        self.assertEqual(r.data["status"], "visited")
        self.assertTrue(r.data["visited_at"])

    def test_not_found(self):
        self.assertEqual(self.post("/api/staff/groups/999/approve").status_code, 404)


class CounterTests(StaffApiTestCase):
    def setUp(self):
        super().setUp()
        self.login()

    def test_counter_payment(self):
        r = self.post("/api/staff/tickets/TK9C3Z1SV4/pay")
        self.assertEqual((r.data["status"], r.data["payment_method"]), ("paid", "counter"))
        self.assertEqual(self.post("/api/staff/tickets/TK9C3Z1SV4/pay").status_code, 400)

    def test_counter_change(self):
        new_day = self.next_open_day(4)
        r = self.post("/api/staff/tickets/TK8R9S1TU2/change", {"new_visit_date": new_day.isoformat(), "new_time_slot": "13:30 - 15:30"})
        self.assertEqual(r.status_code, 200, r.data)
        self.assertEqual((r.data["ticket"]["visit_date"], r.data["ticket"]["time_slot"]), (new_day.isoformat(), "13:30 - 15:30"))
        self.assertEqual((r.data["request"]["type"], r.data["request"]["status"], r.data["request"]["processed_by"]),
                         ("change", "approved", 2))

    def test_counter_change_rules(self):
        # trùng ngày giờ cũ
        t = Repository("tickets").get(8)
        r = self.post("/api/staff/tickets/TK8R9S1TU2/change", {"new_visit_date": t["visit_date"], "new_time_slot": t["time_slot"]})
        self.assertIn("trùng", r.json()["message"])
        # khung giờ hết chỗ
        day = self.next_open_day(3)
        Repository("time_slots").create({"museum_id": 1, "date": day.isoformat(), "slot": "08:00 - 10:00", "capacity": 1, "locked": 0})
        r = self.post("/api/staff/tickets/TK8R9S1TU2/change", {"new_visit_date": day.isoformat(), "new_time_slot": "08:00 - 10:00"})
        self.assertIn("chỉ còn 1 chỗ", r.json()["message"])
        # vé hôm nay: quá hạn đổi (cần trước 24 giờ)
        r = self.post("/api/staff/tickets/TK7A1X9QZ2/change", {"new_visit_date": self.next_open_day(3).isoformat(),
                                                               "new_time_slot": "08:00 - 10:00"})
        self.assertIn("24 giờ", r.json()["message"])
        # vé đã dùng
        self.assertEqual(self.post("/api/staff/tickets/TK8B2Y0RW3/change", {"new_visit_date": day.isoformat(),
                                                                             "new_time_slot": "10:00 - 12:00"}).status_code, 400)

    def test_counter_cancel_refund_full(self):
        r = self.post("/api/staff/tickets/TK8R9S1TU2/cancel", {"reason": "Khách bận"})
        self.assertEqual(r.status_code, 200, r.data)
        self.assertEqual(r.data["ticket"]["status"], "cancelled")
        self.assertEqual((r.data["request"]["refund_rate"], r.data["request"]["refund_amount"], r.data["request"]["refund_method"]),
                         (1, 100000, "cash"))
        # vé đã hủy thì không quét vào cổng được
        self.assertEqual(self.post("/api/staff/checkins", {"code": "TK8R9S1TU2"}).data["result"], "cancelled")

    def test_counter_cancel_same_day_no_refund(self):
        r = self.post("/api/staff/tickets/TK7A1X9QZ2/cancel")
        self.assertEqual((r.data["request"]["refund_rate"], r.data["request"]["refund_amount"]), (0, 0))

    def test_counter_blocked_by_pending_request(self):
        r = self.post("/api/staff/tickets/TK6H7J8KL9/cancel")  # vé có yêu cầu hủy đang chờ (dữ liệu mẫu)
        self.assertIn("chờ xử lý", r.json()["message"])


class TicketRequestReviewTests(StaffApiTestCase):
    def setUp(self):
        super().setUp()
        self.login()

    def test_list(self):
        rows = self.client.get("/api/staff/ticket-requests", {"status": "pending"}).data
        self.assertEqual([r["id"] for r in rows], [1])

    def test_approve_cancel(self):
        r = self.post("/api/staff/ticket-requests/1/approve")
        self.assertEqual(r.status_code, 200, r.data)
        self.assertEqual((r.data["request"]["status"], r.data["request"]["processed_by"]), ("approved", 2))
        self.assertEqual(r.data["request"]["refund_amount"], 200000)
        self.assertEqual(r.data["ticket"]["status"], "cancelled")
        self.assertIn("đã được xử lý", self.post("/api/staff/ticket-requests/1/approve").json()["message"])

    def test_approve_change(self):
        new_day = self.next_open_day(4)
        r = self.post("/api/ticket-requests", {"ticket_code": "TK7M8N9PQ1", "type": "change",
                                                "new_visit_date": new_day.isoformat(), "new_time_slot": "13:30 - 15:30"})
        self.assertEqual(r.status_code, 201, r.data)
        r = self.post(f"/api/staff/ticket-requests/{r.data['id']}/approve")
        self.assertEqual(r.status_code, 200, r.data)
        t = Repository("tickets").get(7)
        self.assertEqual((t["visit_date"], t["time_slot"]), (new_day.isoformat(), "13:30 - 15:30"))

    def test_approve_change_rechecks_capacity(self):
        new_day = self.next_open_day(4)
        r = self.post("/api/ticket-requests", {"ticket_code": "TK7M8N9PQ1", "type": "change",
                                                "new_visit_date": new_day.isoformat(), "new_time_slot": "15:30 - 17:00"})
        # sau khi khách gửi yêu cầu, cán bộ giảm sức chứa khung giờ mới xuống 2 (vé cần 3 chỗ)
        Repository("time_slots").create({"museum_id": 1, "date": new_day.isoformat(), "slot": "15:30 - 17:00", "capacity": 2, "locked": 0})
        r = self.post(f"/api/staff/ticket-requests/{r.data['id']}/approve")
        self.assertIn("chỉ còn 2 chỗ", r.json()["message"])
        self.assertEqual(Repository("tickets").get(7)["visit_date"], (today() + timedelta(days=2)).isoformat())

    def test_reject(self):
        self.assertEqual(self.post("/api/staff/ticket-requests/1/reject").status_code, 400)
        r = self.post("/api/staff/ticket-requests/1/reject", {"reason": "Thông tin tài khoản không khớp"})
        self.assertEqual((r.data["status"], r.data["staff_note"]), ("rejected", "Thông tin tài khoản không khớp"))
        self.assertEqual(Repository("tickets").get(6)["status"], "paid")


class StaffListAndEditTests(StaffApiTestCase):
    def setUp(self):
        super().setUp()
        self.login()

    def test_list_tickets(self):
        rows = self.client.get("/api/staff/tickets").data
        self.assertEqual(len(rows), 9)
        self.assertEqual(rows[0]["id"], 9)
        self.assertIn("qr_url", rows[0])
        self.assertEqual(len(self.client.get("/api/staff/tickets", {"status": "pending"}).data), 2)
        self.assertEqual([t["code"] for t in self.client.get("/api/staff/tickets", {"keyword": "binh@"}).data], ["TK8B2Y0RW3"])
        self.assertEqual(len(self.client.get("/api/staff/tickets", {"date": today().isoformat()}).data), 2)

    def test_counter_sale_without_email(self):
        r = self.post("/api/staff/tickets", {"customer_name": "Khách lẻ", "phone": "0905 000 111", "ticket_type_id": 1,
                                             "quantity": 3, "visit_date": self.next_open_day().isoformat(), "time_slot": "10:00 - 12:00"})
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual((r.data["status"], r.data["payment_method"], r.data["total"], r.data["email"]), ("paid", "counter", 150000, ""))

    def test_counter_sale_checks_capacity(self):
        day = self.next_open_day(3)
        Repository("time_slots").create({"museum_id": 1, "date": day.isoformat(), "slot": "08:00 - 10:00", "capacity": 2, "locked": 0})
        r = self.post("/api/staff/tickets", {"customer_name": "Khách lẻ", "phone": "0905000111", "ticket_type_id": 1,
                                             "quantity": 3, "visit_date": day.isoformat(), "time_slot": "08:00 - 10:00"})
        self.assertIn("chỉ còn 2 chỗ", r.json()["message"])

    def test_edit_group(self):
        r = self.client.put("/api/staff/groups/2", {"size": 30, "note": "Thêm 5 khách", "guide_required": 0}, format="json")
        self.assertEqual(r.status_code, 200, r.data)
        self.assertEqual((r.data["size"], r.data["note"], r.data["guide_required"]), (30, "Thêm 5 khách", 0))
        r = self.client.put("/api/staff/groups/2", {"size": 5}, format="json")
        self.assertEqual(r.status_code, 400)
        r = self.client.put("/api/staff/groups/2", {"visit_date": (today() - timedelta(days=1)).isoformat()}, format="json")
        self.assertIn("quá khứ", r.json()["message"])


class StaffEmailTests(StaffApiTestCase):
    def test_group_and_request_emails(self):
        from django.core import mail

        self.login()
        self.post("/api/staff/groups/2/reject", {"reason": "Khung giờ đã kín"})
        self.post("/api/staff/ticket-requests/1/approve")
        self.assertEqual([m.to for m in mail.outbox], [["tuan@sgt.vn"], ["thuha.doan@gmail.com"]])
        self.assertIn("Khung giờ đã kín", mail.outbox[0].body)
        self.assertIn("200,000 đ", mail.outbox[1].body)
