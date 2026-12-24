# Project 14 - Autonomous SRE & Incident Auto-Remediation Agent

Config-driven and policy-guarded AIOps incident triage and remediation agent with externalized rules/playbooks/policies, SQLite cooldown state, optional OpenAI/Ollama LLM adapter, and dry-run audit CLI.

## Architecture
- **Config & Payloads (`config/`, `payloads/`):** `rules.yml`, `playbooks.yml`, `policies.yml`, and incident JSON payloads.
- **Triage, State & AI (`src/`):** `models.py`, `telemetry.py`, `config_loader.py`, `state_store.py` (SQLite), `llm_adapter.py` (OpenAI/Ollama via stdlib HTTP), `agent_engine.py`, `policy_engine.py`, `executor.py`, `cli.py`.

## Triage Flow
1. Load config (`rules.yml`, `playbooks.yml`, `policies.yml`) and JSON payload.
2. Build `IncidentContext` from telemetry, deployment age, and blast radius.
3. Sync SQLite remediation count and cooldown elapsed time.
4. Score root-cause hypotheses via `ConfigDrivenSRETriageEngine`.
5. Optionally adjust confidence and add reasoning via `LLMTriageAdapter`.
6. Enforce guardrails in `GuardrailPolicyEngine` (`auto_execute`, `require_approval`, `block_cooldown`, `escalate_manual`).
7. Build plan, run safe dry-run/audit output, and optionally persist state.

## Verification
```bash
PYTHONPATH=. python3 -m src.cli --payload-file payloads/bad-deploy-crashloop.json
bash scripts/verify.sh
```
