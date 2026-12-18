import json
import sys
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
CONFIG_DIR = PROJECT_ROOT / "config"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from server import create_server
from triage_service import DocTriageService


class TestTriageHttpServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        service = DocTriageService.from_config_dir(CONFIG_DIR)
        cls.server = create_server(service, host="127.0.0.1", port=0)
        cls.port = cls.server.server_address[1]
        cls.base_url = f"http://127.0.0.1:{cls.port}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def test_healthz_endpoint(self) -> None:
        with urlopen(f"{self.base_url}/healthz", timeout=2) as resp:
            self.assertEqual(resp.status, 200)
            payload = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(payload, {"status": "ok"})

    def test_post_triage_and_metrics(self) -> None:
        req_body = json.dumps(
            {
                "doc_id": "http-1",
                "text": "Invoice total due 310 EUR with vat, contact ap@example.de",
            }
        ).encode("utf-8")
        req = Request(
            f"{self.base_url}/triage",
            data=req_body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(req, timeout=2) as resp:
            self.assertEqual(resp.status, 200)
            result = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(result["category"], "invoice")
            self.assertEqual(result["target_queue"], "finance-ap")
            self.assertTrue(result["pii_redacted"])

        with urlopen(f"{self.base_url}/metrics", timeout=2) as resp:
            self.assertEqual(resp.status, 200)
            metrics = json.loads(resp.read().decode("utf-8"))
            self.assertGreaterEqual(metrics["processed_total"], 1)
            self.assertGreaterEqual(metrics["queue_counts"].get("finance-ap", 0), 1)

    def test_post_triage_bad_payload_returns_400(self) -> None:
        req = Request(
            f"{self.base_url}/triage",
            data=b"{not-valid-json",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.assertRaises(HTTPError) as ctx:
            urlopen(req, timeout=2)
        self.assertEqual(ctx.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
