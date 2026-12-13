# Project 13: GDPR-Aware AI Document Classification & Routing Agent

---

## 1. Project Overview

Organizations process incoming invoices, legal contracts, and operational incident reports containing sensitive personally identifiable information (`IBAN`, email addresses). Sending unredacted documents directly to external model endpoints or routing them manually slows triage and creates GDPR compliance exposure.

This agent (`agent/classifier.py`) strips sensitive PII patterns (`[REDACTED_IBAN]`, `[REDACTED_EMAIL]`) prior to classification, assigns structured routing queues (`finance-ap`, `legal-ops`, `sre-oncall`), and computes confidence scores.

---

## 2. System Architecture & Design Decisions

| Component | Path | Purpose & Trade-off |
| :--- | :--- | :--- |
| PII Redaction & Classifier | `agent/classifier.py` | Redacts IBANs and emails before classification and maps bilingual (`EN`/`DE`) keywords to deterministic routing queues with zero external runtime dependencies. |
| Verification Gate | `scripts/verify.sh` | Compiles bytecode and verifies both invoice classification and PII redaction invariants. |

---

## 3. Operational Runbook & Troubleshooting

```bash
bash projects/13-ai-document-classification-agent/scripts/verify.sh
python3 projects/13-ai-document-classification-agent/agent/classifier.py "SEV1 outage: 502 latency spike"
```

* **New document types land in `general-admin`:** Extend `RULES` in `agent/classifier.py` with domain keywords and corresponding target queue mappings.
* **Additional regional PII formats:** Add compiled regex patterns to `PII_PATTERNS` before `classify_document` executes.
