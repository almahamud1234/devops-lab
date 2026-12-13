# Project 05: Enterprise GitHub Actions CI/CD & Quality Gates

---

## 1. Project Overview

Merging unverified code or skipping automated security checks on pull requests turns CI/CD into a rubber stamp rather than a release safeguard. A structured GitHub Actions workflow (`.github/workflows/ci-cd.yml`) enforces repeatable validation on both pull requests and `main` branch pushes.

---

## 2. System Architecture & Design Decisions

| Component | Path | Purpose & Trade-off |
| :--- | :--- | :--- |
| CI/CD Pipeline | `.github/workflows/ci-cd.yml` | Runs on `pull_request` and `main` pushes, executing repository hygiene and verification gates before changes advance. |
| Verification Gate | `scripts/verify.sh` | Verifies workflow presence, PR triggers, and hygiene checks locally as well as in CI. |

---

## 3. Operational Runbook & Troubleshooting

```bash
bash projects/05-github-actions-cicd/scripts/verify.sh
```

* **Workflow fails on hygiene check:** Inspect staged/committed files for secret patterns or unprotected `.env` / state artifacts before re-running.
* **PRs skip validation:** Keep `pull_request` and `push` triggers aligned so broken changes are caught prior to merge.
