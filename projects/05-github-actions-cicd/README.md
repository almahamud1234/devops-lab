# Project 05: GitHub Actions CI/CD & Quality Gates

Automated CI quality gates validating repository hygiene, configuration integrity, and reproducible checks on every change.

## Production Focus & Trade-offs
- **Fast feedback in CI:** Catches syntax errors, missing artifacts, and secret hygiene issues before merge.
- **Single source of truth:** Invokes the same project `verify.sh` scripts locally and in CI so local passes match pipeline runs.

## Verification
```bash
./scripts/verify.sh
```
