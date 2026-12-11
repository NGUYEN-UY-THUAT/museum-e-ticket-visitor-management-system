from apps.core.testing import ApiTestCase


class GroupApiTests(ApiTestCase):
    def data(self, **kw):
        d = {"group_name": "Lớp 12A1", "leader_name": "Cô Lan", "phone": "0909000111", "email": "lan@school.vn",
             "size": 30, "visit_date": self.next_open_day(3).isoformat(), "guide_required": 1}
        d.update(kw)
        return d

    def test_create_pending(self):
        r = self.post("/api/groups", self.data())
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(r.data["status"], "pending")
        self.assertEqual(len(self.client.get("/api/groups", {"phone": "0909000111"}).data), 1)

    def test_rules(self):
        self.assertIn("tối thiểu", self.post("/api/groups", self.data(size=5)).json()["message"])
        self.assertIn("trước ít nhất", self.post("/api/groups", self.data(visit_date=self.next_open_day(0).isoformat())).json()["message"])
