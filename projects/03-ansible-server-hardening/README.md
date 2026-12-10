# Project 03: Automated Linux Server Hardening & Provisioning (Ansible)

## 1. Architecture Overview
- **Inventory (`inventory/hosts.ini`):** Defines target host groups (`web_servers`) and connection parameters.
- **Idempotent Role (`roles/base_hardening/`):** Separates policy variables (`vars/`), pre-flight assertions and config tasks (`tasks/`), Jinja2 SSH hardening template (`templates/`), and change-triggered notifications (`handlers/`).

## 2. System Architecture Diagram
[Control Node: site.yml] + [inventory/hosts.ini]
              |
              v
   [roles/base_hardening/]
     |---> vars/main.yml (SSH port, root policy, timezone)
     |---> tasks/main.yml (assert -> template -> baseline audit)
     |---> templates/sshd_hardening.conf.j2
     |---> handlers/main.yml (triggered only on config drift)
              |
              v
   [Target Linux Host (web_servers)]

## 3. Idempotent Execution Flowchart
[Run ansible-playbook -i inventory/hosts.ini site.yml]
      |
      v
[Step 1: Assert Valid SSH Port & Root Policy] ---> (Invalid?) ---> [Fail Fast Before Changes]
      |
   (Valid)
      v
[Step 2: Render sshd_hardening.conf.j2] ---> (Changed?) ---> [Notify Reload Handler]
      |
   (Unchanged / Done)
      v
[Step 3: Write /tmp/hardening_summary.txt] ---> [Play Recap: ok / changed / failed=0]

## 4. Quick Verification & Run
- Static structure check: `./scripts/verify.sh`
- Playbook syntax check: `ansible-playbook -i inventory/hosts.ini site.yml --syntax-check`
- Dry-run preview: `ansible-playbook -i inventory/hosts.ini site.yml --check --diff`

## 5. Troubleshooting & Interview Notes
- **SSH Lockout Prevention:** Always test with `--check --diff` and keep an active SSH session open before enforcing `PasswordAuthentication no`.
- **Idempotency:** Running `site.yml` twice produces `changed=0` on the second run if no configuration drifted.
