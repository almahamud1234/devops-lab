# Project 03: Automated Linux Server Hardening and Provisioning

## Architecture
Playbook `site.yml` targets hosts from `inventory/hosts.ini` using role `roles/base_hardening/`, validating variables (`tasks/main.yml`), rendering `templates/sshd_hardening.conf.j2`, and triggering `handlers/main.yml` on changes.

## Diagram
inventory/hosts.ini + site.yml -> roles/base_hardening (vars -> tasks/assert/template -> handlers) -> Hardened Linux Host

## Quick Verify
ansible-playbook -i inventory/hosts.ini site.yml --syntax-check
