#!/usr/bin/env python3
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from classifier import classify_document

METRICS = {
    "requests_total": 0,
    "human_review_total": 0,
    "pii_redacted_total": 0,
}

class AgentHandler(BaseHTTPRequestHandler):
    def _send(self, code: int, content_type: str, payload: str):
        raw = payload.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path == "/healthz":
            self._send(200, "application/json", json.dumps({"status": "ok"}))
        elif self.path == "/readyz":
            self._send(200, "application/json", json.dumps({"ready": True}))
        elif self.path == "/metrics":
            lines = [
                "# TYPE doc_agent_requests_total counter",
                f"doc_agent_requests_total {METRICS['requests_total']}",
                "# TYPE doc_agent_human_review_total counter",
                f"doc_agent_human_review_total {METRICS['human_review_total']}",
                "# TYPE doc_agent_pii_redacted_total counter",
                f"doc_agent_pii_redacted_total {METRICS['pii_redacted_total']}",
            ]
            self._send(200, "text/plain; version=0.0.4", "\n".join(lines) + "\n")
        else:
            self._send(404, "application/json", json.dumps({"error": "not_found"}))

    def do_POST(self):
        if self.path != "/classify":
            self._send(404, "application/json", json.dumps({"error": "not_found"}))
            return
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8")
        data = json.loads(body or "{}")
        result = classify_document(data.get("text", ""))
        METRICS["requests_total"] += 1
        if result["needs_human_review"]:
            METRICS["human_review_total"] += 1
        if result["pii_redacted"]:
            METRICS["pii_redacted_total"] += 1
        self._send(200, "application/json", json.dumps(result))

    def log_message(self, fmt, *args):
        return

if __name__ == "__main__":
    port = int(os.getenv("PORT", "8090"))
    ThreadingHTTPServer(("0.0.0.0", port), AgentHandler).serve_forever()
