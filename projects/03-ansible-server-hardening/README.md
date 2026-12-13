# Project 03: Enterprise Linux Server Hardening with Ansible

---

## 1. Project Overview

Fresh Linux servers left with default SSH or permissive access settings quickly become high-value targets for automated brute-force and privilege-escalation attacks. Codifying server hardening into reusable Ansible roles (`roles/ssh-hardening/tasks/main.yml`) and environment inventories (`inventory/hosts.ini`) makes security baselines repeatable and auditable across staging and production nodes.

---

## 2. System Architecture & Design Decisions

| Component | Path | Purpose & Trade-off |
| :--- | :--- | :--- |
| SSH Hardening Role | `roles/ssh-hardening/tasks/main.yml` | Disables `PermitRootLogin` and `PasswordAuthentication` with `sshd -t` validation before applying changes. |
| Host Inventory | `inventory/hosts.ini` | Separates `staging` from multi-node `prod` so rollouts can be validated on staging first. |
| Verification Gate | `scripts/verify.sh` | Verifies role invariants, inventory structure, and required documentation before merging. |

---

## 3. Operational Runbook & Troubleshooting

```bash
bash projects/03-ansible-server-hardening/scripts/verify.sh
```

* **Locked out after disabling password auth:** Always confirm SSH public-key authentication (`~/.ssh/authorized_keys`) works from a separate session before enforcing `PasswordAuthentication no`.
* **`sshd -t` validation fails:** Fix syntax issues in `sshd_config` before restarting `ssh`/`sshd` so the daemon never reloads into a broken state.
