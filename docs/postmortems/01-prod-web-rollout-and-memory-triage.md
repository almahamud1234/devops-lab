# Postmortem: Simulated Rollout Degradation & Memory Pressure Triage (`prod-web`)

- **Severity:** SEV-2 (Simulated Production Rollout & Alerting Drill)
- **Components:** `06-kubernetes-k3s-production-app` (`prod-web`), `08-observability-prometheus-grafana-stack`

## Summary
During rollout and alerting verification on the `k3s` lab environment, we validated how `readinessProbe` + `maxUnavailable: 0` protects active traffic on a failed probe, and how `HighContainerMemoryPressure` / `HighPodRestartRate` rules guide root-cause investigation before changing workload limits or rolling back.

## Timeline & Triage Sequence
1. **Detection:** Readiness check failure or elevated container memory/restart metrics indicate workload instability.
2. **Read-Only Triage:** Inspect pod status, events, `OOMKilled` exit codes, and logs before modifying cluster state.
3. **Mitigation & Rollback:** Roll back bad deployments (`kubectl rollout undo`) or adjust resource requests/limits with verified `verify.sh` and hygiene checks.

## Action Items & Prevention
- Keep `maxUnavailable: 0` and `maxSurge: 1` on stateless web rollouts so unready pods never drop existing capacity.
- Enforce `runAsNonRoot: true`, `allowPrivilegeEscalation: false`, capability dropping (`ALL`), and default-deny egress `NetworkPolicy` (allowing `UDP :53`).
- Run `./security/check-hygiene.sh` and `scripts/verify.sh` across all projects in CI before merging to `main`.
