import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from triage_service import DocTriageService


def build_metrics_snapshot(service: DocTriageService) -> dict:
    with service._lock:
        total_processed = len(service.store.audit_log)
        queue_counts = {q: len(items) for q, items in service.store.queues.items()}
        human_review_count = sum(
            1 for entry in service.store.audit_log if entry.get("needs_human_review") is True
        )
        pii_redacted_count = sum(
            1 for entry in service.store.audit_log if entry.get("pii_redacted") is True
        )

    return {
        "processed_total": total_processed,
        "human_review_total": human_review_count,
        "pii_redacted_total": pii_redacted_count,
        "queue_counts": queue_counts,
    }


def make_handler(service: DocTriageService):
    class TriageHandler(BaseHTTPRequestHandler):
        def _send_json(self, status_code: int, payload: dict) -> None:
            body = json.dumps(payload, indent=2).encode("utf-8")
            self.send_response(status_code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            path = urlparse(self.path).path
            if path == "/healthz":
                self._send_json(200, {"status": "ok"})
                return
            if path == "/metrics":
                self._send_json(200, build_metrics_snapshot(service))
                return
            self._send_json(404, {"error": "not_found"})

        def do_POST(self) -> None:
            path = urlparse(self.path).path
            if path != "/triage":
                self._send_json(404, {"error": "not_found"})
                return

            try:
                content_length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                self._send_json(400, {"error": "invalid_content_length"})
                return

            if content_length <= 0:
                self._send_json(400, {"error": "empty_request_body"})
                return

            raw_body = self.rfile.read(content_length)
            try:
                data = json.loads(raw_body.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                self._send_json(400, {"error": "invalid_json"})
                return

            if not isinstance(data, dict) or not isinstance(data.get("text"), str):
                self._send_json(400, {"error": "missing_or_invalid_text_field"})
                return

            try:
                result = service.submit_document(
                    raw_text=data["text"],
                    doc_id=data.get("doc_id"),
                    idempotency_key=data.get("idempotency_key"),
                )
                self._send_json(200, result)
            except ValueError as exc:
                self._send_json(400, {"error": str(exc)})

        def log_message(self, format: str, *args) -> None:
            return

    return TriageHandler


def create_server(service: DocTriageService, host: str = "127.0.0.1", port: int = 8080) -> ThreadingHTTPServer:
    server = ThreadingHTTPServer((host, port), make_handler(service))
    server.daemon_threads = True
    return server


def run_server(config_dir: Path, host: str = "127.0.0.1", port: int = 8080) -> None:
    service = DocTriageService.from_config_dir(config_dir)
    server = create_server(service, host=host, port=port)
    print(f"Doc Triage server listening on http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
    finally:
        server.server_close()


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parents[1]
    run_server(project_root / "config")
