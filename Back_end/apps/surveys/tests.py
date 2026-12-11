from apps.core.testing import ApiTestCase


class SurveyApiTests(ApiTestCase):
    def test_config(self):
        self.assertEqual(len(self.client.get("/api/survey-config").data["questions"]), 5)

    def test_anonymous_survey(self):
        r = self.post("/api/surveys", {"overall": 5, "exhibits": 4, "staff": 5, "comment": "Tốt"})
        self.assertEqual(r.status_code, 201, r.data)
        self.assertEqual(r.data["full_name"], "Ẩn danh")

    def test_required_and_range(self):
        self.assertEqual(self.post("/api/surveys", {"overall": 6, "exhibits": 4, "staff": 5}).status_code, 400)
        self.assertIn("chấm điểm", self.post("/api/surveys", {"overall": 5}).json()["message"])

    def test_ticket_rules(self):
        base = {"overall": 5, "exhibits": 5, "staff": 5}
        self.assertIn("đã vào tham quan", self.post("/api/surveys", {**base, "ticket_code": "TK7A1X9QZ2"}).json()["message"])
        self.assertIn("đã được khảo sát", self.post("/api/surveys", {**base, "ticket_code": "TK8B2Y0RW3"}).json()["message"])
