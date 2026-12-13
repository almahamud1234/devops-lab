# Project 13: Enterprise GDPR-Aware AI Document Classification & Routing Platform

---

## 1. Project Overview

Enterprise document intake pipelines ingest invoices (`Rechnung`), legal contracts (`Vertrag`/`NDA`), and operational incident reports containing sensitive German/EU PII (`IBAN`, `USt-IdNr`, email addresses, phone numbers). Forwarding raw documents directly to downstream processors or models without PII redaction creates GDPR exposure, while routing low-confidence predictions blindly causes downstream triage errors.

This platform implements a modular, observable classification service with pre-inference PII redaction, cosine-similarity + weighted keyword scoring, confidence-gated human-in-the-loop fallback (`unclassified-review` -> `human-triage`), Prometheus metrics (`/metrics`), and hardened non-root Kubernetes deployment manifests.

---

## 2. System Architecture & Design Decisions

| Component | Path | Purpose & Trade-off |
| :--- | :--- | :--- |
| PII Redaction Engine | `agent/pii_redactor.py` | Strips IBAN, email, German phone, and `USt-IdNr` patterns prior to classification and returns redacted entity audit tags. |
| Hybrid Classifier | `agent/classifier.py` | Combines cosine vector similarity with bilingual (`EN`/`DE`) domain keyword weighting and enforces a `0.65` confidence threshold for human-in-the-loop routing. |
| HTTP & Metrics Server | `agent/server.py` | Exposes `POST /classify`, `GET /healthz`, `GET /readyz`, and `GET /metrics` (`doc_agent_requests_total`, `doc_agent_human_review_total`, `doc_agent_pii_redacted_total`). |
| Batch Evaluation & Tests | `samples/documents.jsonl`, `tests/test_pipeline.py` | Verifies classification accuracy, human-review fallback, and zero raw IBAN leakage across sample documents. |
| Container, K8s & Alerts | `deploy/Dockerfile`, `deploy/k8s-deployment.yaml`, `prometheus/alerts.yml` | Runs as non-root UID `10001` with readiness probes, resource limits, and Prometheus alerting on fallback drift. |

---

## 3. Operational Runbook & Troubleshooting

```bash
bash projects/13-ai-document-classification-agent/scripts/verify.sh
```

* **High `doc_agent_human_review_total` alert firing:** Inspect recent `unclassified-review` samples for emerging vocabulary and update `CATEGORY_PROFILES` or calibration thresholds.
* **New regional PII identifier required:** Add a compiled regex rule to `PII_RULES` in `agent/pii_redactor.py` and add a negative leak assertion in `tests/test_pipeline.py`.
