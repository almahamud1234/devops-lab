# 14-doc-triage-platform

Multi-tenant document and incident triage platform engineered with configuration-driven PII redaction, confidence- and margin-based classification and routing, fail-closed input validation, restart-safe idempotency, thread-safe state management, hardened container/Kubernetes manifests, and automated GitHub Actions CI.

## Core Capabilities

* **Config-Driven PII Redaction:** Redacts sensitive entities (such as email addresses) according to external policy configuration before downstream processing and reports redaction metrics.
* **Classification & Routing with Ambiguity Guardrails:** Evaluates category profiles, confidence thresholds, and ambiguity margins so uncertain or conflicting documents can be safely routed to human review rather than misrouted.
* **Fail-Closed Validation & Thread Safety:** Rejects malformed or invalid inputs cleanly (returning HTTP `400` on invalid API payloads) and uses `threading.Lock` to protect shared state and idempotency checks under concurrent requests.
* **Restart-Safe Idempotency:** Tracks processed documents and idempotency keys across runs using a persistent JSON state file (`--state-file`) so retries or restarts do not double-count work.
* **Observability & Health Endpoints:** Exposes `/healthz` for health checks and `/metrics` for live counters (`processed_total`, `human_review_total`, `pii_redacted_total`, and `queue_counts`).

## Project Structure

* `config/` — PII redaction and routing policy configuration files.
* `src/classifier.py` — Document classification and queue routing logic.
* `src/triage_service.py` — Core triage orchestration, PII redaction, idempotency, metrics, and thread safety.
* `src/cli.py` — Command-line interface supporting single inputs, JSONL batch inputs, and persistent state files.
* `src/server.py` — HTTP server exposing `/healthz`, `/triage`, and `/metrics`.
* `tests/` — Unit and HTTP integration test suite (`unittest`).
* `Dockerfile` & `.dockerignore` — Non-root container build (`appuser`) with clean build context filtering.
* `k8s/deployment.yaml` & `k8s/service.yaml` — Hardened Kubernetes deployment (`runAsNonRoot`, `readOnlyRootFilesystem`, dropped capabilities, `ConfigMap` volume, liveness/readiness probes on `/healthz`) and ClusterIP service.
* `docs/` — Project documentation artifacts (including PDF documentation).
* `.github/workflows/doc-triage-ci.yml` — Automated GitHub Actions workflow running tests on pushes and pull requests to `main`.

## Running Locally (macOS / Python)

Run the full test suite:

~~~bash
cd ~/Desktop/devops-lab/projects/14-doc-triage-platform
PYTHONPATH=src python3 -m unittest discover -s tests -v
~~~

Run via CLI with persistent state:

~~~bash
cd ~/Desktop/devops-lab/projects/14-doc-triage-platform
PYTHONPATH=src python3 src/cli.py \
  --text "Invoice total due 500 EUR, email ap@example.de" \
  --doc-id "demo-1" \
  --state-file /tmp/triage_state.json
~~~

Run HTTP server and test endpoints:

~~~bash
# Terminal 1: Start server
cd ~/Desktop/devops-lab/projects/14-doc-triage-platform
PYTHONPATH=src python3 src/server.py

# Terminal 2: Verify endpoints
curl -s http://127.0.0.1:8080/healthz
curl -s -X POST http://127.0.0.1:8080/triage \
  -H "Content-Type: application/json" \
  -d '{"doc_id": "live-1", "text": "Invoice total due 500 EUR, email ap@example.de"}'
curl -s http://127.0.0.1:8080/metrics
~~~

## Container, Kubernetes & CI/CD Notes

* **Container & Kubernetes Hardening:** Built as a non-root user (`appuser`) and configured in Kubernetes with `runAsNonRoot: true`, `runAsUser: 65532`, `readOnlyRootFilesystem: true`, `allowPrivilegeEscalation: false`, `capabilities.drop: ["ALL"]`, external config mounting, and `/healthz` liveness/readiness probes.
* **CI Pipeline:** `.github/workflows/doc-triage-ci.yml` runs `PYTHONPATH=src python3 -m unittest discover -s tests -v` on Ubuntu using Python 3.12 whenever relevant files change on `main`.
