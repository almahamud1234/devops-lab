# Project 03: Automated Linux Server Hardening and Provisioning

Idempotent Ansible role (`roles/base_hardening/`) and playbook (`site.yml`) for baseline SSH and host hardening.

## What It Configures
- Inventory in `inventory/hosts.ini`
- SSH hardening template (`roles/base_hardening/templates/sshd_hardening.conf.j2`)
- Variable assertions, tasks, and reload handlers

## Quick Verify
ansible-playbook -i inventory/hosts.ini site.yml --syntax-check
