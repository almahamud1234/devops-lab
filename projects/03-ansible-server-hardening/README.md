# Ansible Server Hardening & Configuration Management

> **Module:** `projects/03-ansible-server-hardening`  
> **Core Stack:** Ansible, SSH/UFW Hardening, Idempotent Roles & Audits

## 1. Overview & Problem Statement

Manual configuration across environments causes drift, security gaps, and fragile releases. This module establishes a repeatable, version-controlled engineering workflow for `Ansible Server Hardening & Configuration Management` with explicit verification gates and operational runbooks.

## 2. Architecture Diagram

```mermaid
flowchart LR
    Ansible["Ansible"] -->|"SSH"| Linux["Target Host"] --> SSH["SSH/UFW Hardening"] --> Audit["Verify"]
```

## 3. Design Decisions & Trade-offs

* **Declarative State:** Keeps configuration and automation in Git for auditability and safe rollbacks.
* **Least Privilege & Hygiene:** Restricts exposed surfaces and validates secret hygiene before promotion.
* **Trade-off:** Adds structured setup overhead upfront in exchange for predictable, low-risk production operations.

## 4. Verification & Operational Runbook

1. Run `./security/check-hygiene.sh` and validate syntax/configuration before applying changes.
2. Verify service endpoints, health probes, or plan outputs after execution.
3. On failure, inspect logs/diffs, patch the declarative definition, and re-verify before pushing.

## Author

* **Name:** Md Abdulla Al Mahamud Rosi
* **Email:** abdullahalmahamudrosi@gmail.com
* **GitHub:** [almahamud1234](https://github.com/almahamud1234)
