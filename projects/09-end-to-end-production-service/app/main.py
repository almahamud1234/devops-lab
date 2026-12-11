from __future__ import annotations

import json
import os
import signal
import sys
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

START_TIME = time.monotonic()
IS_READY = True
METRICS_LOCK = threading.Lock()
REQUEST_COUNT: dict[tuple[str, str, int], int] = {}
ORDERS_CREATED = 0


def log_json(level: str, event: str, **fields: object) -> None:
    record = {
        "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "level": level,
        "service": "order-service",
        "event": event,
        **fields,
    }
    print(json.dumps(record), flush=True)


def record_metric(method: str, path: str, status: int) -> None:
    with METRICS_LOCK:
        key = (method, path, status)
        REQUEST_COUNT[key] = REQUEST_COUNT.get(key, 0) + 1


def render_prometheus_metrics() -> str:
    uptime = round(time.monotonic() - START_TIME, 3)
    lines = [
        "# HELP order_service_uptime_seconds Service uptime in seconds",
        "# TYPE order_service_uptime_seconds gauge",
        f"order_service_uptime_seconds {uptime}",
        "# HELP order_service_orders_total Total validated orders processed",
        "# TYPE order_service_orders_total counter",
        f"order_service_orders_total {ORDERS_CREATED}",
        "# HELP http_requests_total Total HTTP requests by method, path, and status",
        "# TYPE http_requests_total counter",
    ]
    with METRICS_LOCK:
        for (method, path, status), count in sorted(REQUEST_COUNT.items()):
            lines.append(
                f"http_requests_total{{method=\"{method}\",path=\"{path}\",status=\"{status}\"}} {count}"
            )
    return "\n".join(lines) + "\n"


class OrderRequestHandler(BaseHTTPRequestHandler):
    server_version = "order-service/1.0"

    def log_message(self, format: str, *args: object) -> None:
        # Suppress default plain-text stderr logs in favor of structured JSON logs
        return

    def _send_json(self, status: int, payload: dict[str, object]) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        record_metric(self.command, self.path, status)

    def do_GET(self) -> None:
        if self.path == "/healthz":
            self._send_json(200, {"status": "alive"})
            return
        if self.path == "/readyz":
            if IS_READY:
                self._send_json(200, {"status": "ready"})
            else:
                self._send_json(503, {"status": "draining"})
            return
        if self.path == "/metrics":
            record_metric("GET", "/metrics", 200)
            payload = render_prometheus_metrics().encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; version=0.0.4; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return
        self._send_json(404, {"error": "not_found"})

    def do_POST(self) -> None:
        global ORDERS_CREATED
        if self.path != "/orders":
            self._send_json(404, {"error": "not_found"})
            return
        content_len = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(content_len) if content_len > 0 else b"{}"
        try:
            data = json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError:
            self._send_json(400, {"error": "invalid_json"})
            return

        item = data.get("item")
        qty = data.get("quantity", 1)
        if not isinstance(item, str) or not item.strip() or not isinstance(qty, int) or qty <= 0:
            self._send_json(422, {"error": "invalid_order_payload"})
            return

        with METRICS_LOCK:
            ORDERS_CREATED += 1
        order_id = str(uuid.uuid4())
        log_json("INFO", "order_created", order_id=order_id, item=item.strip(), quantity=qty)
        self._send_json(201, {"order_id": order_id, "item": item.strip(), "quantity": qty, "status": "accepted"})


def create_server(host: str = "0.0.0.0", port: int = 8000) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), OrderRequestHandler)


def main() -> None:
    global IS_READY
    port = int(os.getenv("PORT", "8000"))
    server = create_server(port=port)

    def handle_sigterm(signum: int, _frame: object) -> None:
        global IS_READY
        IS_READY = False
        log_json("WARN", "sigterm_received_draining", signal=signum)
        threading.Thread(target=server.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, handle_sigterm)
    signal.signal(signal.SIGINT, handle_sigterm)
    log_json("INFO", "server_started", port=port)
    server.serve_forever()


if __name__ == "__main__":
    main()
