from rest_framework_simplejwt.tokens import AccessToken
from apps.core.testing import ApiTestCase
from apps.core.store import Repository


class ManagerCatalogTests(ApiTestCase):
    def login_manager(self, role="manager", active=True):
        user = Repository("users").create({"role": role, "is_active": active})
        token = AccessToken()
        token["role"] = role
        token["staff_id"] = user["id"]
        self.client.credentials(HTTP_AUTHORIZATION="Bearer " + str(token))

    def test_anonymous_denied(self):
        self.assertEqual(self.client.get("/api/manager/museums").status_code, 401)

    def test_staff_and_inactive_denied(self):
        for role, active in (("staff", True), ("manager", False)):
            self.login_manager(role, active)
            self.assertEqual(self.client.get("/api/manager/museums").status_code, 401)

    def test_admin_can_list(self):
        self.login_manager("admin")
        self.assertEqual(self.client.get("/api/manager/museums").status_code, 200)

    def test_manager_can_list(self):
        self.login_manager()
        self.assertEqual(self.client.get("/api/manager/museums").status_code, 200)

    def test_museum_time_validation(self):
        self.login_manager()
        r = self.client.patch("/api/manager/museums/1", {"open_time": "23:00"}, format="json")
        self.assertEqual(r.status_code, 400)

    def test_ticket_type_validation_and_deactivation(self):
        self.login_manager()
        url = "/api/manager/ticket-types"
        self.assertEqual(self.post(url, {"name": "Test", "price": -1}).status_code, 400)
        response = self.post(url, {"name": "Test", "price": 10000})
        self.assertEqual(response.status_code, 201)
        pk = response.data["id"]
        self.assertEqual(self.client.delete(f"{url}/{pk}").data["active"], 0)
        self.assertNotIn(pk, [t["id"] for t in self.client.get("/api/ticket-types").data])

    def test_slot_duplicate_and_reset(self):
        self.login_manager()
        url = "/api/manager/time-slots"
        data = {"museum_id": 1, "date": self.next_open_day().isoformat(),
                "slot": "08:00 - 10:00", "capacity": 100, "locked": False}
        r = self.post(url, data)
        self.assertEqual(r.status_code, 201)
        self.assertEqual(self.post(url, data).status_code, 400)
        self.assertEqual(self.client.delete(f"{url}/{r.data['id']}").status_code, 204)
