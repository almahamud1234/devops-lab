# Project 03: Automated Linux Server Hardening & Provisioning (Ansible)

## 1. Overview & Problem Statement
Manual Linux server configuration causes drift and inconsistent SSH security policies. This project implements an idempotent Ansible role (`roles/base_hardening/`) with variable assertions, a Jinja2 SSH hardening template, and change-triggered handlers.

## 2. System Architecture & Components
- **Inventory & Playbook (`inventory/hosts.ini`, `site.yml`):** Targets `web_servers` and runs `base_hardening`.
- **Role `base_hardening`:**
  - `vars/main.yml`: Defines SSH port, root login policy, timezone, and baseline packages.
  - `tasks/main.yml`: Runs `assert` checks, renders `sshd_hardening.conf.j2`, and writes `/tmp/hardening_summary.txt`.
  - `templates/sshd_hardening.conf.j2`: Applies hardened SSH directives.
  - `handlers/main.yml`: Triggered only when configuration files change.

## 3. System Architecture Diagram
```
[site.yml + inventory/hosts.ini] ---> [roles/base_hardening/]
                                         |---> vars/main.yml
                                         |---> tasks/main.yml (assert + template)
                                         |---> templates/sshd_hardening.conf.j2
                                         +---> handlers/main.yml (on change)
                                                     |
                                                     v
                                          [Target Linux Host]
```

## 4. Execution Flowchart
```
[Run Playbook] ---> [Assert Vars] --Fail--> [Stop]
                          |
                        Pass
                          v
                 [Render SSH Template] ---> (Changed?) --Yes--> [Notify Handler]
                          |                                           |
                        No <------------------------------------------+
                          v
                 [Write Audit Summary] ---> [Recap: failed=0]
```

## 5. Directory Structure
```
03-ansible-server-hardening/
├── README.md
├── site.yml
├── inventory/hosts.ini
├── roles/base_hardening/
│   ├── vars/main.yml
│   ├── tasks/main.yml
│   ├── templates/sshd_hardening.conf.j2
│   └── handlers/main.yml
└── scripts/verify.sh
```

## 6. Key Role Variables
| Variable | Default | Purpose |
| :--- | :--- | :--- |
| `hardening_ssh_port` | `22` | SSH daemon port |
| `hardening_allow_root_login` | `"no"` | Disables direct root SSH login |
| `hardening_timezone` | `"Europe/Berlin"` | Sets system timezone |

## 7. Verification & Quickstart
```bash
./scripts/verify.sh
ansible-playbook -i inventory/hosts.ini site.yml --syntax-check
ansible-playbook -i inventory/hosts.ini site.yml --check --diff
```

## 8. Troubleshooting & Interview Notes
- **Avoid SSH Lockout:** Test with `--check --diff` and verify key auth before disabling password login.
- **Idempotency:** Repeat runs report `changed=0` when no configuration drift exists.

## Production Focus & Trade-offs

- **Idempotency first:** Re-running playbooks/tasks converges host state safely without duplicating firewall rules or breaking active services.
- **Least-privilege baseline:** Hardens SSH/OS defaults and verifies service health before declaring convergence complete.
