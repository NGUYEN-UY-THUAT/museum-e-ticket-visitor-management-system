from apps.core.testing import ApiTestCase


class MuseumApiTests(ApiTestCase):
    def test_list_filter_and_paginate(self):
        r = self.client.get("/api/museums", {"city": "hanoi", "pageSize": 2, "page": 1})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.data["items"]), 2)
        self.assertTrue(all(m["city_code"] == "hanoi" for m in r.data["items"]))
        self.assertGreaterEqual(r.data["totalPages"], 2)

    def test_keyword_without_accents(self):
        r = self.client.get("/api/museums", {"keyword": "dan toc hoc"})
        self.assertEqual([m["id"] for m in r.data["items"]], [3])

    def test_sort_by_distance(self):
        r = self.client.get("/api/museums", {"sort": "distance", "lat": 10.78, "lng": 106.70, "pageSize": 1})
        self.assertEqual(r.data["items"][0]["city_code"], "hcm")

    def test_detail_and_404(self):
        self.assertEqual(self.client.get("/api/museums/1").data["id"], 1)
        r = self.client.get("/api/museums/999")
        self.assertEqual(r.status_code, 404)
        self.assertIn("message", r.json())

    def test_stats(self):
        self.assertEqual(self.client.get("/api/museums/stats").data["partner_count"], 124)
