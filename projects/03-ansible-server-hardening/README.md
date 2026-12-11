# Project 03: Ansible Server Hardening & Baseline Configuration

Idempotent host configuration and security baseline automation for Linux servers.

## Production Focus & Trade-offs
- **Idempotency first:** Re-running playbooks/tasks converges host state safely without duplicating firewall rules or breaking active services.
- **Least-privilege baseline:** Hardens SSH/OS defaults and verifies service health before declaring convergence complete.

## Verification
```bash
./scripts/verify.sh
```
