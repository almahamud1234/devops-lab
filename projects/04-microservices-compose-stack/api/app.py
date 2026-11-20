import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

PORT = int(os.getenv("API_PORT", "8000"))
STORE = {"welcome": {"value": "hello-microservices", "source": "db"}}


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/health":
            self._send_json(200, {"status": "ok", "service": "microservices-api"})
            return
        if path.startswith("/items/"):
            key = path.split("/items/", 1)[1]
            if key in STORE:
                self._send_json(200, {"key": key, **STORE[key]})
            else:
                self._send_json(404, {"error": "key_not_found", "key": key})
            return
        self._send_json(200, {"service": "microservices-api", "endpoints": ["/health", "/items/<key>"]})

    def do_POST(self):
        path = urlparse(self.path).path
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8") if length else "{}"
        if path.startswith("/items/"):
            key = path.split("/items/", 1)[1]
            data = json.loads(raw or "{}")
            STORE[key] = {"value": data.get("value", ""), "source": "write-through"}
            self._send_json(201, {"key": key, **STORE[key]})
            return
        self._send_json(404, {"error": "not_found"})

    def log_message(self, fmt, *args):
        print(json.dumps({"level": "INFO", "msg": fmt % args}), flush=True)


if __name__ == "__main__":
    print(json.dumps({"level": "INFO", "event": "api_start", "port": PORT}), flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
