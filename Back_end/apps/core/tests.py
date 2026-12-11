from apps.core.testing import ApiTestCase


class CoreApiTests(ApiTestCase):
    def test_health_settings_options(self):
        self.assertEqual(self.client.get("/api/health").json()["status"], "ok")
        self.assertEqual(self.client.get("/api/settings").data["hotline"], "1900 8899")
        self.assertEqual(len(self.client.get("/api/options").data["time_slots"]), 4)

    def test_cors_header(self):
        r = self.client.get("/api/events", HTTP_ORIGIN="http://127.0.0.1:5500")
        self.assertIn("access-control-allow-origin", {k.lower() for k in r.headers})
