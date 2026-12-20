# Part 21: CI/CD Pipelines & GitHub Actions

## Why We Need It
- Running checks and validations manually after every code change is slow and error-prone.
- CI automates verification on every push or pull request so broken configurations and missing files are caught early.
- CD extends automated pipelines toward reliable packaging and deployment across environments.

## How It Works
- **Workflows (`.github/workflows/*.yml`):** Define automated pipelines in YAML.
- **Triggers (`on:`):** Specify events such as `push` or `pull_request` that start a workflow run.
- **Runners (`runs-on`):** Provide clean execution environments (such as `ubuntu-latest`) for each job.
- **Jobs & Steps:** Jobs group related tasks; steps run actions (like `actions/checkout@v4`) or shell commands sequentially.

## Common Interview Questions
1. **What is the difference between CI and CD?** Continuous Integration automatically builds and tests changes frequently; Continuous Delivery keeps code ready to release safely, while Continuous Deployment pushes passing changes to production automatically.
2. **Why run checks on pull requests before merging to `main`?** To prevent broken code or invalid configurations from entering the main branch and affecting other contributors or downstream pipelines.
3. **What is a runner in GitHub Actions?** The host environment or VM that executes the steps defined inside a workflow job.
