import re

from django.core import mail

from apps.core.testing import ApiTestCase


class CustomerApiTests(ApiTestCase):
    def test_register_login_me(self):
        r = self.post("/api/customers/register", {"full_name": "Lê Thử", "email": "thu@test.vn", "phone": "0988777666", "password": "matkhau1"})
        self.assertEqual(r.status_code, 201, r.data)
        self.assertNotIn("password_hash", r.data["customer"])
        self.assertIn("đã được đăng ký", self.post("/api/customers/register", {"full_name": "X", "email": "thu@test.vn", "phone": "0988777000", "password": "matkhau1"}).json()["message"])

        token = self.post("/api/customers/login", {"account": "0988777666", "password": "matkhau1"}).data["token"]
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + token)
        self.assertEqual(self.client.get("/api/customers/me").data["email"], "thu@test.vn")

    def test_wrong_password_and_unauthenticated(self):
        self.assertEqual(self.post("/api/customers/login", {"account": "an@gmail.com", "password": "sai"}).status_code, 400)
        self.assertEqual(self.client.get("/api/customers/me").status_code, 401)
        # token rác không làm hỏng API công khai
        self.client.credentials(HTTP_AUTHORIZATION="Bearer rac")
        self.assertEqual(self.client.get("/api/events").status_code, 200)

    def test_my_tickets_and_booking_links_account(self):
        token = self.post("/api/customers/login", {"account": "an@gmail.com", "password": "123456"}).data["token"]
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + token)
        self.assertEqual(len(self.client.get("/api/customers/me/tickets").data), 2)

    def test_forgot_and_reset_password(self):
        r = self.post("/api/customers/forgot-password", {"email": "an@gmail.com"})
        self.assertEqual(len(mail.outbox), 1)
        otp = re.search(r"\d{6}", mail.outbox[0].body).group()
        self.assertEqual(self.post("/api/customers/reset-password", {"email": "an@gmail.com", "otp": "000000", "password": "moi123"}).status_code, 400)
        self.assertEqual(self.post("/api/customers/reset-password", {"email": "an@gmail.com", "otp": otp, "password": "moi123"}).status_code, 200)
        self.assertEqual(self.post("/api/customers/login", {"account": "an@gmail.com", "password": "moi123"}).status_code, 200)
