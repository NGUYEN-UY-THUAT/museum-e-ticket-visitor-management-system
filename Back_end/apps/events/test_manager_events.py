from datetime import timedelta
from django.utils import timezone
from rest_framework_simplejwt.tokens import AccessToken
from apps.core.testing import ApiTestCase
from apps.core.store import Repository


class ManagerEventTests(ApiTestCase):
    url = "/api/manager/events"

    def login(self):
        user = Repository("users").create({"role": "manager", "is_active": True})
        token = AccessToken()
        token["role"] = "manager"
        token["staff_id"] = user["id"]
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + str(token))

    def payload(self):
        start = timezone.localtime() + timedelta(days=10)
        return {"museum_id": 1, "title": "Workshop test", "location": "Phòng A",
                "start_time": start.isoformat(), "end_time": (start + timedelta(hours=2)).isoformat(),
                "capacity": 20}

    def test_requires_manager(self):
        self.assertEqual(self.client.get(self.url).status_code, 401)
        self.assertEqual(self.client.get("/api/manager/event-registrations", {"event_id": 1}).status_code, 401)
        self.assertEqual(self.post(self.url, self.payload()).status_code, 401)

    def test_create_update_delete(self):
        self.login()
        r = self.post(self.url, self.payload())
        self.assertEqual(r.status_code, 201, r.data)
        pk = r.data["id"]
        self.assertEqual(r.data["registered"], 0)
        self.assertEqual(r.data["status"], "upcoming")
        self.assertEqual(self.client.get(f"/api/events/{pk}").status_code, 200)
        self.assertEqual(self.client.patch(f"{self.url}/{pk}", {"capacity": 30}, format="json").data["capacity"], 30)
        self.assertEqual(self.client.delete(f"{self.url}/{pk}").status_code, 204)
        self.assertEqual(self.client.get(f"{self.url}/{pk}").status_code, 404)

    def test_invalid_time_and_museum(self):
        self.login()
        data = self.payload()
        data["end_time"] = data["start_time"]
        self.assertEqual(self.post(self.url, data).status_code, 400)
        data = self.payload()
        data["museum_id"] = 99999
        self.assertEqual(self.post(self.url, data).status_code, 404)

    def test_capacity_and_history(self):
        self.login()
        self.assertEqual(self.client.patch(f"{self.url}/1", {"capacity": 1}, format="json").status_code, 400)
        self.assertEqual(self.client.delete(f"{self.url}/1").status_code, 400)
        self.assertEqual(self.client.patch(f"{self.url}/1", {"registered": 0}, format="json").data["registered"], 11)
        r = self.client.patch(f"{self.url}/1", {"status": "cancelled"}, format="json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.data["status"], "cancelled")
        self.assertEqual(self.client.get("/api/events/1").data["status"], "cancelled")
        self.assertEqual(len(self.client.get("/api/manager/event-registrations", {"event_id": 1}).data), 6)
        self.assertEqual(self.post("/api/event-registrations", {
            "event_id": 1, "full_name": "Test", "email": "test@example.com",
            "phone": "0912000111", "attendees": 1}).status_code, 400)

    def test_registration_filter(self):
        self.login()
        r = self.client.get("/api/manager/event-registrations", {"event_id": 1, "keyword": "an@gmail.com"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.data), 1)
        self.assertEqual(r.data[0]["email"], "an@gmail.com")
        self.assertEqual(self.client.get("/api/manager/event-registrations").status_code, 400)
        r = self.client.get("/api/manager/event-registrations", {"event_id": 1, "keyword": "@gmail"})
        self.assertTrue(len(r.data) >= 1)
        self.assertTrue(all("@gmail" in x["email"] for x in r.data))


    def test_optional_checkin_filter(self):
        self.login()
        Repository("event_registrations").update(1, {"checked_in": 1})

        url = "/api/manager/event-registrations"

        r = self.client.get(url, {"event_id": 1})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.data), 6)

        r = self.client.get(url, {
            "event_id": 1, "checked_in": "true"
        })
        self.assertEqual(len(r.data), 1)

        r = self.client.get(url, {
            "event_id": 1, "checked_in": "false"
        })
        self.assertEqual(len(r.data), 5)
