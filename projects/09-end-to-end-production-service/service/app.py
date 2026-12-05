#!/usr/bin/env python3
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SERVICE_NAME = os.getenv("SERVICE_NAME", "orders-platform")
SERVICE_ENV = os.getenv("SERVICE_ENV", "prod")
SERVICE_VERSION = os.getenv("SERVICE_VERSION", "1.0.0")
FAIL_READY = os.getenv("FAIL_READY", "false").lower() == "true"

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        status_code = 200
        if self.path == "/healthz":
            body = json.dumps({"status": "ok", "service": SERVICE_NAME, "version": SERVICE_VERSION})
        elif self.path == "/readyz":
            ready = not FAIL_READY
            status_code = 200 if ready else 503
            body = json.dumps({"ready": ready, "env": SERVICE_ENV, "version": SERVICE_VERSION})
        else:
            body = json.dumps({"service": SERVICE_NAME, "env": SERVICE_ENV, "version": SERVICE_VERSION})
        data = body.encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):
        return

if __name__ == "__main__":
    port = int(os.getenv("PORT", "8080"))
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
