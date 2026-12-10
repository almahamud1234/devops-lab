# Project 07: Python DevOps Troubleshooting & Audit Agent

A modular Python DevOps agent designed around allowlisted read-only diagnostic tools, Kubernetes manifest security auditing, and explicit human-in-the-loop mutation approval.

## Architecture Overview

```text
Goal / Prompt --> Agent Orchestrator (agent/core.py)
                    |-- Allowlisted Diagnostics (agent/tools.py)
                    |     |-- Repository layout & verify.sh audit
                    |     |-- Kubernetes hardening control audit
                    |     |-- Read-only Git status & commit checks
                    +-- Human-in-the-Loop Guardrail (explicit approval required for mutations)
```

## Security & Engineering Controls

| Control | Implementation | Purpose |
| :--- | :--- | :--- |
| **Command Allowlisting** | Fixed `ALLOWED_READONLY_CMDS` dictionary without shell interpolation | Prevents command injection and arbitrary command execution |
| **Human-in-the-Loop Gate** | `requires_human_approval` defaults to `True` unless `--approve-mutations` is passed | Blocks unintended state modifications |
| **Deterministic CI Execution** | Zero external API dependencies in `scripts/verify.sh` | Guarantees reproducible automated verification in GitHub Actions |

## Directory Structure

```text
07-python-devops-ai-agent/
├── agent/
│   ├── __init__.py
│   ├── cli.py          # CLI entrypoint with human-readable and --json output
│   ├── core.py         # Orchestrator loop and Human-in-the-Loop policy gate
│   └── tools.py        # Allowlisted repository, Kubernetes, and Git diagnostic tools
├── scripts/
│   └── verify.sh       # Bytecode compilation and end-to-end CLI verification
└── README.md
```

## Usage & Verification

```bash
./scripts/verify.sh
PYTHONPATH=. python3 -m agent.cli --json
```
