# Project 02: Terraform Multi-Environment Infrastructure

Declarative Infrastructure-as-Code structure separating environment variables/state boundaries so staging and production changes stay reviewable and reproducible.

## Production Focus & Trade-offs
- **Environment isolation:** Keeps environment-specific sizing and parameters isolated from shared module logic.
- **State & secret hygiene:** Enforces `.gitignore` protection for state files and local secrets so sensitive artifacts never enter Git.

## Verification
```bash
./scripts/verify.sh
```
