import importlib.util
import unittest

from arab_eval_guard import evaluate


@unittest.skipUnless(importlib.util.find_spec("fastapi") and importlib.util.find_spec("httpx"),
                     "install the web and test-web extras")
class Web(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from fastapi.testclient import TestClient
        from arab_eval_guard.web import app
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)

    def test_api_equals_sdk(self):
        response = self.client.post("/v1/evaluate", json={"response":"مرحبا", "dialect":"arz"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), evaluate("مرحبا", "arz"))

    def test_invalid(self):
        for sample in [{}, {"response":None}, {"response":"x"*50001}, {"response":"", "other":True},
                       {"response":"", "dialect":"unknown"}]:
            self.assertEqual(self.client.post("/v1/evaluate", json=sample).status_code, 422)

    def test_dashboard(self):
        page = self.client.get("/")
        self.assertEqual(page.status_code, 200)
        self.assertIn('id="audit"', page.text)
        self.assertIn("/v1/evaluate", self.client.get("/openapi.json").json()["paths"])
