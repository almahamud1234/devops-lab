# Project 05: Production CI Quality Gates & Release Validation Pipeline (GitHub Actions)

## 1. Executive Summary & Engineering Problem
Manual code reviews alone can miss shell syntax errors, drifted configs, or leaked secrets before changes hit `main`.
This project implements a four-stage, least-privilege GitHub Actions CI pipeline enforcing secret hygiene, shell syntax validation, and automated multi-project verification.

## 2. Architecture & Multi-Stage Gate Design
- **Triggers & Concurrency:** Runs on `push` and `pull_request` to `main` plus `workflow_dispatch`, canceling superseded runs on the same ref.
- **Least Privilege:** Sets `permissions: contents: read` at the workflow level.
- **Gate 1 (`security-and-hygiene`):** Runs `./security/check-hygiene.sh` to catch exposed secrets and verify `.gitignore` coverage.
- **Gate 2 (`static-lint-and-config`):** Runs `bash -n` across all shell scripts under `projects/` and `security/`.
- **Gate 3 (`project-verification-suite`):** Executes every project verification script in `projects/*/scripts/verify.sh`.
- **Gate 4 (`release-readiness-gate`):** Aggregates upstream checks into a clean branch-protection signal.

## 3. System Architecture Diagram
```text
[Push / PR to main] ---> [GitHub Actions (ubuntu-latest | contents: read)]
                            |---> Gate 1: ./security/check-hygiene.sh
                            |---> Gate 2: bash -n projects/**/*.sh
                            |---> Gate 3: projects/*/scripts/verify.sh
                            +---> Gate 4: Release Readiness Summary
```

## 4. Pipeline Execution Flowchart
```text
[Push / PR to main] ---> [Cancel Duplicate Run] ---> [Gate 1: Security] --Fail--> [Block Merge]
                                                            |
                                                          Pass
                                                            v
[Gate 4: Green Check] <--- (Pass) <--- [Gate 3: verify.sh] <--- (Pass) <--- [Gate 2: bash -n]
```

## 5. Directory Structure
```text
05-github-actions-cicd/
├── .env.example
├── README.md
├── .github/workflows/ci.yml
└── scripts/verify.sh
```

## 6. ADRs & Design Trade-offs
| Decision | Choice | Why & Trade-off |
| :--- | :--- | :--- |
| **Fail-Fast Order** | Security & syntax before smoke scripts | Catches typos and leaks fast before heavier checks. |
| **Token Scope** | `permissions: contents: read` | Minimizes blast radius if a step or action is compromised. |
| **Concurrency** | `cancel-in-progress: true` | Avoids stale queued runs on rapid PR updates. |
| **Job Timeouts** | `timeout-minutes: 5` to `10` | Prevents hung jobs from burning runner minutes. |

## 7. Local Verification & Quickstart
```bash
./security/check-hygiene.sh
find projects security -name "*.sh" -exec bash -n {} +
for s in projects/*/scripts/verify.sh; do echo "=== $s ==="; "$s"; done
```

## 8. Failure Modes & Interview Q&A
- **Script Permission Denied:** Ensure `.sh` scripts have executable mode (`chmod +x`) committed in Git.
- **Workflow Drift:** Checked automatically via `diff -u` between Project 05 workflow and root `.github/workflows/ci.yml`.
- **CI vs. CD:** CI automates validation and builds; CD delivers or deploys verified releases to target environments.

## Production Focus & Trade-offs

- **Fast feedback in CI:** Catches syntax errors, missing artifacts, and secret hygiene issues before merge.
- **Single source of truth:** Invokes the same project `verify.sh` scripts locally and in CI so local passes match pipeline runs.
