from __future__ import annotations

import json
import threading
import unittest
import urllib.error
import urllib.request

from app.main import create_server


class OrderServiceIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = create_server(host="127.0.0.1", port=0)
        cls.port = cls.server.server_address[1]
        cls.base_url = f"http://127.0.0.1:{cls.port}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()

    def test_health_and_readiness_endpoints(self) -> None:
        with urllib.request.urlopen(f"{self.base_url}/healthz") as resp:
            self.assertEqual(resp.status, 200)
            self.assertEqual(json.loads(resp.read().decode())["status"], "alive")

        with urllib.request.urlopen(f"{self.base_url}/readyz") as resp:
            self.assertEqual(resp.status, 200)
            self.assertEqual(json.loads(resp.read().decode())["status"], "ready")

    def test_order_creation_validation_and_prometheus_metrics(self) -> None:
        req = urllib.request.Request(
            f"{self.base_url}/orders",
            data=json.dumps({"item": "k3s-cluster-node", "quantity": 2}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            self.assertEqual(resp.status, 201)
            body = json.loads(resp.read().decode())
            self.assertEqual(body["status"], "accepted")
            self.assertEqual(body["quantity"], 2)

        bad_req = urllib.request.Request(
            f"{self.base_url}/orders",
            data=json.dumps({"item": "", "quantity": -1}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(bad_req)
        self.assertEqual(ctx.exception.code, 422)

        with urllib.request.urlopen(f"{self.base_url}/metrics") as m_resp:
            metrics_text = m_resp.read().decode("utf-8")
            self.assertIn("order_service_orders_total", metrics_text)
            self.assertIn("http_requests_total", metrics_text)


if __name__ == "__main__":
    unittest.main()
