# ADR-002: Allowlisted Diagnostics & Human-in-the-Loop in DevOps AI Agent

- **Status:** Accepted
- **Context:** Autonomous automation or LLM-driven tooling can execute unsafe shell commands or mutate production state unexpectedly.
- **Decision:** Restrict tool execution to explicit allowlisted read-only functions/commands (`ALLOWED_READONLY_CMDS` and structured repository/manifest auditors) and default `requires_human_approval` to `True` unless mutations are explicitly approved.
- **Trade-offs & Consequences:** Reduces autonomous side effects and makes CI verification deterministic, while requiring deliberate operator sign-off for state-changing actions.
