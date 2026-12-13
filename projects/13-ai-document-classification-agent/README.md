# Project 13: Enterprise GDPR-Aware AI Document Classification & Routing Platform

> **Domain:** Applied AI Platform Engineering, GDPR/DSGVO Privacy & Cloud Observability
> **Stack:** Python 3.12, Cosine Similarity, Regex PII Redaction, Prometheus Metrics, Docker (Non-Root), Kubernetes

## 1. Overview & Problem Statement

European enterprise pipelines receive invoices (`Rechnung`), legal contracts (`Vertrag` / `NDA`), and incident reports (`SEV1`) containing German IBANs, VAT IDs (`USt-IdNr`), phone numbers, and emails. Forwarding raw payloads without PII masking creates GDPR exposure, while routing low-confidence predictions without review causes triage errors.

## 2. Architecture & Request Pipeline

1. **PII Redaction (`agent/pii_redactor.py`):** Masks IBAN, email, `+49` phone, and `DE` VAT ID before inference and records entity audit tags.
2. **Hybrid Classifier (`agent/classifier.py`):** Combines token cosine similarity and bilingual (`DE`/`EN`) keyword scoring with a `0.65` confidence gate (`finance-ap`, `legal-ops`, `sre-oncall`, or `human-triage` fallback).
3. **HTTP & Metrics Service (`agent/server.py`):** Exposes `POST /classify`, `GET /healthz`, `GET /readyz`, and `GET /metrics` for Prometheus.
4. **Tests, Container & Kubernetes:** Includes `samples/documents.jsonl`, `tests/test_pipeline.py`, `deploy/Dockerfile`, `deploy/k8s-deployment.yaml` (non-root UID `10001`), and `prometheus/alerts.yml`.

## 3. Verification & Runbook

```bash
bash projects/13-ai-document-classification-agent/scripts/verify.sh
```

* **High `HighHumanReviewFallbackRate` alert:** Review `unclassified-review` inputs, add domain keywords to `CATEGORY_PROFILES` in `agent/classifier.py`, and re-run `tests/test_pipeline.py`.
* **New PII identifier required:** Add a regex rule to `PII_RULES` in `agent/pii_redactor.py` and add a test in `tests/test_pipeline.py`.
