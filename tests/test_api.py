"""
Automated unit tests for REST API endpoints in api/app.py.
"""

import json
import sys
import threading
import time
import unittest
import urllib.request
from pathlib import Path

# Ensure project root is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from api.app import create_server


class TestAPIEndpoints(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Create un-proxied opener for localhost testing
        cls.opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        cls.server = create_server(host="127.0.0.1", port=0)
        cls.port = cls.server.server_port
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        time.sleep(0.05)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def _get(self, endpoint: str):
        url = f"http://127.0.0.1:{self.port}{endpoint}"
        req = urllib.request.Request(url)
        with self.opener.open(req) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))

    def _post(self, endpoint: str, payload: dict):
        url = f"http://127.0.0.1:{self.port}{endpoint}"
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
        with self.opener.open(req) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))

    def test_health_endpoint(self):
        status, data = self._get("/api/v1/health")
        self.assertEqual(status, 200)
        self.assertEqual(data.get("status"), "healthy")
        self.assertEqual(data.get("version"), "1.0.0")

    def test_stats_endpoint(self):
        status, data = self._get("/api/v1/stats")
        self.assertEqual(status, 200)
        self.assertIn("corpus_sentences", data)
        self.assertIn("supported_vowels", data)

    def test_corpus_endpoint(self):
        status, data = self._get("/api/v1/corpus")
        self.assertEqual(status, 200)
        self.assertGreater(data.get("total", 0), 0)
        self.assertIsInstance(data.get("corpus"), list)

    def test_tokenize_endpoint(self):
        status, data = self._post("/api/v1/tokenize", {"text": "Ɔkɔ sukuu wɔ Kumase."})
        self.assertEqual(status, 200)
        self.assertEqual(data.get("tokens"), ["Ɔkɔ", "sukuu", "wɔ", "Kumase", "."])
        self.assertEqual(data.get("num_tokens"), 5)
        self.assertIn("token_details", data)

    def test_batch_tokenize_endpoint(self):
        status, data = self._post("/api/v1/batch", {
            "texts": ["Me din de Ama.", "Ɛte sɛn?"]
        })
        self.assertEqual(status, 200)
        self.assertEqual(data.get("num_sentences"), 2)
        self.assertEqual(len(data.get("results")), 2)

    def test_evaluate_endpoint(self):
        status, data = self._post("/api/v1/evaluate", {})
        self.assertEqual(status, 200)
        self.assertGreater(data.get("accuracy_pct"), 85.0)
        self.assertGreater(data.get("f1_pct"), 90.0)

    def test_upload_train_endpoint(self):
        sample_dataset = "Me din de Kwame.\nƆkɔ sukuu wɔ Kumase.\nAdeɛ no yɛ 3.5 kilogram."
        status, data = self._post("/api/v1/upload-train", {
            "content": sample_dataset,
            "filename": "custom_test.txt",
            "vocab_size": 100,
        })
        self.assertEqual(status, 200)
        self.assertEqual(data.get("status"), "success")
        self.assertEqual(data.get("num_sentences"), 3)
        self.assertGreater(data.get("vocab_size", 0), 0)
        self.assertIn("sample_tokens", data)


if __name__ == "__main__":
    unittest.main()
