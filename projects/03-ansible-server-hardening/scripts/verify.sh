#!/usr/bin/env bash
set -euo pipefail

BASE_DIR="$(cd "$(dirname "$0")/.." && pwd)"
test -f "$BASE_DIR/inventory/hosts.ini"
test -f "$BASE_DIR/site.yml"
test -f "$BASE_DIR/roles/base_hardening/vars/main.yml"
test -f "$BASE_DIR/roles/base_hardening/tasks/main.yml"
test -f "$BASE_DIR/roles/base_hardening/templates/sshd_hardening.conf.j2"
test -f "$BASE_DIR/roles/base_hardening/handlers/main.yml"
grep -q "PermitRootLogin" "$BASE_DIR/roles/base_hardening/templates/sshd_hardening.conf.j2"
echo "[OK] Project 03 Ansible role, inventory, template, and handlers verified."
