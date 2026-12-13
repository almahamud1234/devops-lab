# Project 07: Python DevOps Incident Triage Agent

---

## 1. Project Overview

During production incidents, engineers often waste valuable minutes sorting raw error messages before identifying whether an issue points to memory exhaustion, upstream routing failures, or general operational anomalies. A deterministic triage helper (`agent/triage_agent.py`) classifies common incident signals into structured severity, category, and next-step actions while keeping external API dependencies optional.

---

## 2. System Architecture & Design Decisions

| Component | Path | Purpose & Trade-off |
| :--- | :--- | :--- |
| Incident Triage Engine | `agent/triage_agent.py` | Maps raw log/alert text to structured JSON (`severity`, `category`, `action`) with zero external network calls required for baseline checks. |
| Verification Gate | `scripts/verify.sh` | Compiles Python bytecode and tests classification behavior on sample incident inputs. |

---

## 3. Operational Runbook & Troubleshooting

```bash
bash projects/07-python-devops-ai-agent/scripts/verify.sh
python3 projects/07-python-devops-ai-agent/agent/triage_agent.py "Container OOMKilled"
```

* **Ambiguous alert text defaults to `general-ops`:** Include specific error codes (`502`, `504`), kill reasons (`OOMKilled`), or component context when triaging.
* **Python version mismatch:** Ensure `python3` (`Python 3.10+`) is available in `PATH` before running scripts.
