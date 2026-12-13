# Project 13: Enterprise GDPR-Aware AI Document Classification & Routing Platform

> **Domain:** Applied AI Platform Engineering, Data Privacy (GDPR/DSGVO) & Cloud-Native Observability  
> **Stack:** Python 3.12, Vector Cosine Scoring, Regex PII Redaction, Prometheus Metrics, Docker (Non-Root), Kubernetes

---

## 1. Executive Summary & Problem Statement

Modern enterprises in regulated European environments process high volumes of inbound documents—including invoices (`Rechnung`), legal agreements (`Vertrag` / `NDA`), and operational incident alerts (`SEV1`). Manual triage slows response times, while sending unredacted text containing German IBANs, VAT IDs (`USt-IdNr`), phone numbers, or email addresses to downstream models creates **GDPR (DSGVO)** compliance exposure.

This platform provides a self-contained **GDPR-Aware Document Classification & Routing Service** that:
* **Redacts Sensitive PII Pre-Inference:** Masks IBANs, email addresses, German phone numbers, and `USt-IdNr` values before tokenization and classification.
* **Executes Bilingual Hybrid Classification:** Combines cosine vector similarity with weighted English/German domain keywords to route documents to `finance-ap`, `legal-ops`, or `sre-oncall`.
* **Enforces Confidence-Gated Fallback:** Routes low-confidence (`< 0.65`) inputs to `human-triage` (`unclassified-review`) instead of forcing uncertain automated routing.
* **Exposes Health & Prometheus Telemetry:** Serves `/healthz`, `/readyz`, and `/metrics` along with Prometheus alerting rules for fallback drift.

---

## 2. System Architecture & Request Lifecycle

```text
  Inbound Document (DE / EN)
             │
             ▼
  ┌──────────────────────────────────────────────┐
  │ 1. PII Redaction Layer (agent/pii_redactor.py)│
  │    • IBAN -> [REDACTED_IBAN]                 │
  │    • Email -> [REDACTED_EMAIL]               │
  │    • +49 Phone -> [REDACTED_PHONE]           │
  │    • DE VAT ID -> [REDACTED_VAT_ID]          │
  └──────────────────────┬───────────────────────┘
                         │ Sanitized Text + Audit Tags
                         ▼
  ┌──────────────────────────────────────────────┐
  │ 2. Hybrid Classifier (agent/classifier.py)   │
  │    • Cosine Similarity + Keyword Weighting   │
  │    • Confidence Gate (>= 0.65 threshold)     │
  └──────────┬───────────────────────┬───────────┘
             │ Score >= 0.65         │ Score < 0.65
             ▼                       ▼
  ┌────────────────────┐  ┌──────────────────────┐
  │ Automated Queue    │  │ Human-in-the-Loop    │
  │ • finance-ap       │  │ • human-triage       │
  │ • legal-ops        │  │ • unclassified-review│
  │ • sre-oncall       │  └──────────────────────┘
  └──────────┬─────────┘
             │
             ▼
  ┌──────────────────────────────────────────────┐
  │ 3. HTTP & Telemetry API (agent/server.py)    │
  │    • POST /classify | GET /healthz | /readyz │
  │    • GET /metrics (Prometheus counters)      │
  └──────────────────────────────────────────────┘
```

---

## 3. Repository Structure & Component Breakdown

| Component | File Path | Engineering Responsibility |
| :--- | :--- | :--- |
| **PII Redaction Engine** | `agent/pii_redactor.py` | Masks IBAN, email, German phone (`+49`), and `USt-IdNr` patterns prior to classification and returns redacted entity tags. |
| **Hybrid Classifier** | `agent/classifier.py` | Computes token cosine similarity and bilingual keyword scores with a `0.65` confidence gate. |
| **HTTP & Metrics Server** | `agent/server.py` | Provides `POST /classify`, `GET /healthz`, `GET /readyz`, and `GET /metrics` (`doc_agent_requests_total`, `doc_agent_human_review_total`, `doc_agent_pii_redacted_total`). |
| **Evaluation Dataset** | `samples/documents.jsonl` | Sample JSONL dataset covering invoices, NDAs, SEV1 incidents, and low-confidence review inputs. |
| **Automated Test Suite** | `tests/test_pipeline.py` | Unit and batch regression tests verifying routing categories, fallback behavior, and zero raw IBAN/email leakage. |
| **Container & K8s Manifests** | `deploy/Dockerfile`, `deploy/k8s-deployment.yaml` | Non-root container (`UID 10001`), resource limits, readiness probes, and Prometheus scrape annotations. |
| **Alerting Rules** | `prometheus/alerts.yml` | Defines `HighHumanReviewFallbackRate` when fallback traffic exceeds 25% over 10 minutes. |
| **Verification Gate** | `scripts/verify.sh` | Compiles modules, runs `unittest`, checks K8s/Prometheus rules, and tests live HTTP `/classify` and `/metrics`. |

---

## 4. Design Decisions & Trade-offs

1. **Pre-Inference Redaction:** Masking PII before classification prevents sensitive identifiers from entering logs, telemetry previews, or downstream services.
2. **Confidence Threshold (`0.65`):** Low-confidence documents route to `human-triage` instead of forcing uncertain automated classification.
3. **Standard Library Runtime:** Uses Python standard library modules for predictable builds and minimal dependency footprint.

---

## 5. Verification & Execution

```bash
bash projects/13-ai-document-classification-agent/scripts/verify.sh
python3 projects/13-ai-document-classification-agent/agent/classifier.py "Rechnung #2026-88: Total due 1450 EUR with MwSt. IBAN DE89370400440532013000 billing@vendor.de"
```

---

## 6. Operational Runbook & Troubleshooting

* **High `doc_agent_human_review_total` alert:** Inspect `unclassified-review` samples, add missing bilingual keywords to `CATEGORY_PROFILES` in `agent/classifier.py`, and re-run `tests/test_pipeline.py`.
* **New PII format needed:** Add a regex rule to `PII_RULES` in `agent/pii_redactor.py` and add a negative leak assertion in `tests/test_pipeline.py`.
