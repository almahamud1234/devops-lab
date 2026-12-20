# 14-doc-triage-platform

Multi-tenant document and incident triage platform featuring config-driven PII redaction, confidence- and ambiguity-margin-based classification, fail-closed input validation, restart-safe idempotency, thread-safe state management, hardened Kubernetes manifests, and automated GitHub Actions CI.

## System Architecture

```mermaid
flowchart LR
    subgraph Clients["Clients / Producers"]
        HTTP["HTTP Client (POST /triage)"]
        CLI["CLI / JSONL Batch (src/cli.py)"]
    end

    subgraph Runtime["Triage Platform Runtime (Port 8080)"]
        Server["HTTP Server (src/server.py)\nGET /healthz | POST /triage | GET /metrics"]
        Service["Triage Service (src/triage_service.py)\nLocking + Validation + Idempotency"]
        Redactor["PII Redactor\n(config/pii_policy.json)"]
        Classifier["Classifier & Router (src/classifier.py)\n(config/routing_policy.json)"]
        State[("Persistent State\nJSON State File")]
    end

    subgraph Queues["Routing Outcomes"]
        SRE["sre-oncall"]
        FIN["finance-ap"]
        REV["human-review\n(Low Confidence / Ambiguous)"]
    end

    HTTP --> Server --> Service
    CLI --> Service
    Service --> Redactor --> Classifier
    Service <--> State
    Classifier --> SRE
    Classifier --> FIN
    Classifier --> REV
```

## Request Lifecycle & Safety Flow

```mermaid
sequenceDiagram
    participant C as Client
    participant API as HTTP Server (/triage)
    participant SVC as TriageService (threading.Lock)
    participant RED as PII Redactor
    participant CLS as Classifier
    participant ST as State Store

    C->>API: POST /triage {doc_id, text}
    API->>API: Validate JSON payload (fail-closed -> HTTP 400)
    API->>SVC: triage(doc_id, text)
    activate SVC
    SVC->>ST: Check idempotency key
    alt Duplicate request
        ST-->>SVC: Return cached result (no double-counting)
    else New request
        SVC->>RED: Redact sensitive fields (e.g., emails)
        RED-->>SVC: Sanitized text + pii_redacted flag
        SVC->>CLS: Score categories & check ambiguity margin
        CLS-->>SVC: category + target_queue (or human-review)
        SVC->>ST: Persist updated state & increment metrics
    end
    deactivate SVC
    SVC-->>API: Triage decision JSON
    API-->>C: 200 OK
```

## Engineering Design & Guardrails

* **Fail-Closed Validation:** Malformed JSON or invalid payloads are rejected immediately with HTTP `400` before reaching the core triage logic.
* **PII Redaction Before Classification:** Sensitive data (e.g., email addresses) is masked using policy rules prior to routing, logging, or preview generation.
* **Ambiguity Margin & Human-in-the-Loop:** Instead of blindly trusting the top score, the classifier enforces confidence thresholds and ambiguity margins; uncertain inputs route safely to human review.
* **Restart-Safe Idempotency:** Each processed document produces an idempotency key persisted in `--state-file`, preventing double-counting across retries and process restarts.
* **Thread Safety:** Shared state mutations and metric updates are guarded with `threading.Lock` so concurrent HTTP requests remain consistent.
* **Zero-Trust Container & Kubernetes Hardening:** Runs as non-root (`appuser` / UID `65532`), with `readOnlyRootFilesystem: true`, `allowPrivilegeEscalation: false`, `capabilities.drop: ["ALL"]`, `ConfigMap`-mounted policies, and `/healthz` liveness/readiness probes.

## Deployment Topology (Kubernetes)

```mermaid
flowchart TB
    SVC["ClusterIP Service (Port 80 -> 8080)"] --> POD["Deployment Pod: doc-triage-platform\nUID 65532 | Read-Only RootFS | Drop ALL"]
    CM["ConfigMap: doc-triage-policy-config"] -->|Read-Only Mount /app/config| POD
    TMP["emptyDir (/tmp)"] --> POD
    K8S["Kubelet Probes"] -->|GET /healthz| POD
```

## Project Structure

* `config/` — Externalized PII redaction and routing policy JSON configs.
* `src/classifier.py` — Category profiles, confidence scoring, and queue routing.
* `src/triage_service.py` — Core orchestration, redaction, idempotency, locking, and metrics.
* `src/cli.py` — CLI runner supporting single text, JSONL batch, and `--state-file`.
* `src/server.py` — HTTP API server exposing `/healthz`, `/triage`, and `/metrics`.
* `tests/` — Unit and HTTP integration tests (`unittest`).
* `Dockerfile` & `.dockerignore` — Non-root container image definition.
* `k8s/deployment.yaml` & `k8s/service.yaml` — Hardened Kubernetes manifests.
* `docs/` — Project documentation PDF.
* `.github/workflows/doc-triage-ci.yml` — Automated CI running tests on Python 3.12 (`ubuntu-latest`).

## Running Locally

```bash
# 1. Run full unit and HTTP integration test suite
cd ~/Desktop/devops-lab/projects/14-doc-triage-platform
PYTHONPATH=src python3 -m unittest discover -s tests -v

# 2. Run CLI with persistent state
PYTHONPATH=src python3 src/cli.py \
  --text "Invoice total due 500 EUR, email ap@example.de" \
  --doc-id "demo-1" \
  --state-file /tmp/triage_state.json

# 3. Start HTTP server
PYTHONPATH=src python3 src/server.py
```

In a second terminal, verify the API:

```bash
curl -s [http://127.0.0.1:8080/healthz](http://127.0.0.1:8080/healthz)
curl -s -X POST [http://127.0.0.1:8080/triage](http://127.0.0.1:8080/triage) \
  -H "Content-Type: application/json" \
  -d '{"doc_id": "live-1", "text": "Invoice total due 500 EUR, email ap@example.de"}'
curl -s [http://127.0.0.1:8080/metrics](http://127.0.0.1:8080/metrics)
```

## Author

* **Name:** Md Abdulla Al Mahamud Rosi
* **Email:** abdullahalmahamudrosi@gmail.com
* **GitHub:** [almahamud1234](https://github.com/almahamud1234)
