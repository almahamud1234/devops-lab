# Project 07: Guardrailed Python DevOps AI Audit Agent

A modular Python DevOps engineering agent designed with strict operational guardrails to audit repository readiness, Kubernetes security baselines, observability alerting coverage, and Git workspace health without risking unapproved state mutations.

## Agent Architecture & Safety Guardrails

```text
  Operator / CI Pipeline
           |
           v
  +-------------------------------------------------------------+
  |                 CLI Entrypoint (agent/cli.py)               |
  +-------------------------------------------------------------+
           |
           v
  +-------------------------------------------------------------+
  |            Agent Orchestrator (agent/core.py)               |
  |  - Enforces Human-in-the-Loop (requires_human_approval=True)|
  |  - Aggregates structured diagnostic reports (JSON / Text)   |
  +-------------------------------------------------------------+
           |                  |                  |
           v                  v                  v
  +----------------+ +----------------+ +-----------------------+
  | Repo Structure | | K8s Security   | | Observability & Git   |
  | Auditor        | | Baseline Check | | Allowlisted Commands  |
  +----------------+ +----------------+ +-----------------------+
           |                  |                  |
           +------------------+------------------+
                              |
                              v
              [Strict Read-Only Allowlist Boundary]
              (Arbitrary shell execution is blocked)
```

## Core Design & Security Principles

| Guardrail Layer | Implementation | Why It Matters in Production |
| :--- | :--- | :--- |
| **Command Allowlisting** | `ALLOWED_READONLY_CMDS` permits only pre-approved read-only commands (`git status`, `git log`) | Eliminates shell injection and prevents hallucinated destructive commands (`rm`, `delete`, `apply`) |
| **Deterministic Policy Auditors** | Dedicated Python inspectors verify `README.md`, `verify.sh`, K8s security tokens, and Prometheus alerts | Produces repeatable, machine-readable compliance output suitable for CI gates |
| **Human-in-the-Loop Gate** | `requires_human_approval` defaults to `True` unless `--approve-mutations` is explicitly passed | Separates safe automated diagnosis from human-authorized remediation |
| **Automated Unit Testing** | `tests/test_agent.py` validates root resolution, full portfolio audits, and blocked command rejection | Prevents regressions in security boundaries during refactoring |

## Directory Structure

```text
07-python-devops-ai-agent/
├── agent/
│   ├── __init__.py
│   ├── cli.py          # Command-line interface supporting text and --json output
│   ├── core.py         # Audit orchestration & human-approval policy enforcement
│   └── tools.py        # Allowlisted read-only diagnostic & compliance tools
├── tests/
│   └── test_agent.py   # Unit tests for audit accuracy & allowlist enforcement
├── scripts/
│   └── verify.sh       # Bytecode compilation, unittest execution & CLI smoke test
└── README.md
```

## Usage & Verification

```bash
# Run full verification (py_compile + unittest + CLI smoke test)
./scripts/verify.sh

# Run structured JSON audit across the repository
PYTHONPATH=. python3 -m agent.cli --goal "Audit portfolio readiness" --json
```

## Production Focus & Trade-offs

- **Determinism over unrestricted autonomy:** Rather than giving an agent raw shell access, encapsulating diagnostics into typed Python functions guarantees predictable CI behavior and zero unintended cluster side effects.
- **Auditability:** Every check returns structured status dictionaries (`ok`, `missing_controls`, `command`, `stdout`), enabling seamless integration with CI/CD pipelines and incident tickets.
