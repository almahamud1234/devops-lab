# 14-doc-triage-platform

Multi-tenant document and incident triage platform with config-driven PII redaction, rule-based routing, restart-safe idempotency, thread-safe HTTP API, hardened Kubernetes manifests, and GitHub Actions CI.

## Quick Start (Local)

~~~bash
# Run all 10 unit and HTTP integration tests
PYTHONPATH=src python3 -m unittest discover -s tests -v

# Run CLI with persistent state
PYTHONPATH=src python3 src/cli.py \
  --text "Invoice total due 500 EUR, email ap@example.de" \
  --doc-id "demo-1" \
  --state-file state.json

# Start HTTP server
PYTHONPATH=src python3 src/server.py
~~~

## Endpoints

- `GET /healthz` — Liveness/readiness check (`{"status": "ok"}`)
- `POST /triage` — Redact PII, classify, and route JSON payload (`{"text": "...", "doc_id": "..."}`)
- `GET /metrics` — Live counts for processed documents, human reviews, PII redactions, and queues
