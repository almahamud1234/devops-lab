import os
import time
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

START_TIME = time.time()
REQUEST_COUNT = 0
APP_ENV = os.getenv("APP_ENV", "production")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")


class AppHandler(BaseHTTPRequestHandler):
    def _send_json(self, status_code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        global REQUEST_COUNT
        REQUEST_COUNT += 1

        if self.path == "/health":
            self._send_json(200, {"status": "healthy", "uptime_seconds": round(time.time() - START_TIME, 2)})
        elif self.path == "/metrics":
            metrics_text = (
                "# HELP app_http_requests_total Total HTTP requests handled\n"
                "# TYPE app_http_requests_total counter\n"
                f'app_http_requests_total{{env="{APP_ENV}"}} {REQUEST_COUNT}\n'
            ).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; version=0.0.4")
            self.send_header("Content-Length", str(len(metrics_text)))
            self.end_headers()
            self.wfile.write(metrics_text)
        else:
            self._send_json(
                200,
                {
                    "service": "devops-capstone-api",
                    "version": APP_VERSION,
                    "environment": APP_ENV,
                    "path": self.path,
                },
            )

    def log_message(self, format, *args):
        log_entry = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "client": self.client_address[0],
            "request": format % args,
            "env": APP_ENV,
        }
        print(json.dumps(log_entry), flush=True)


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    server = HTTPServer(("0.0.0.0", port), AppHandler)
    print(json.dumps({"event": "server_started", "port": port, "env": APP_ENV}), flush=True)
    server.serve_forever()
