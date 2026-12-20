# Part 10: GitHub Actions CI/CD Pipeline

## Key Concepts
- **Continuous Integration (CI):** Automatically validates code, syntax, tests, and container builds on every `push` or `pull_request` before issues reach production.
- **Continuous Deployment (CD):** Automatically deploys verified builds to target environments using encrypted secrets (SSH keys, registry tokens).
- **Workflow Anatomy:** Defined in `.github/workflows/*.yml` with triggers (`on`), runners (`runs-on`), jobs, and sequential `steps` (`uses` for reusable actions, `run` for shell commands).
- **Secrets in CI/CD:** Stored in GitHub Repository/Environment Secrets and referenced via `${{ secrets.SECRET_NAME }}`—never hardcoded in YAML files.

## Commands & Config Practiced
- Created `.github/workflows/ci.yml` triggered on `push` and `pull_request` to `main`.
- Automated checks: `actions/checkout@v4`, `bash -n` shell syntax validation, and `docker compose ... config -q`.

## Interview Q&A
1. **What is the difference between Continuous Integration (CI) and Continuous Deployment (CD)?**
   - CI automates building and testing every code change early, whereas CD automates releasing and deploying validated builds to staging or production environments.
2. **How do you securely use credentials inside a GitHub Actions workflow?**
   - Store them in GitHub Secrets and inject them into steps via `${{ secrets.NAME }}` or environment variables; GitHub automatically masks secret values in workflow logs.
3. **Why use `bash -n` or `docker compose config -q` in a CI pipeline?**
   - They act as fast static gates that catch shell syntax errors or invalid Compose YAML/variables in seconds before expensive builds or deployments run.
