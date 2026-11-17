#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${ROOT_DIR}"
test -f README.md
test -f roles/ssh-hardening/tasks/main.yml
test -f inventory/hosts.ini
grep -q "PermitRootLogin no" roles/ssh-hardening/tasks/main.yml
grep -q "PasswordAuthentication no" roles/ssh-hardening/tasks/main.yml
grep -q "\[prod\]" inventory/hosts.ini
echo "[OK] Project 03 Ansible server hardening architecture verified."
