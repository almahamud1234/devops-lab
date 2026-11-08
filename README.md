# Enterprise DevOps, Cloud Infrastructure & Applied AI Engineering Portfolio

> **Author:** Md Abdulla Al Mahamud Rosi
> **Focus:** Terraform IaC, Ansible, Kubernetes/Helm GitOps, DevSecOps, Observability & Applied AI Platform Engineering

## 1. Overview

This repository provides 13 production-oriented engineering modules covering infrastructure-as-code, Linux hardening, container orchestration, CI/CD pipelines, supply-chain security, observability, and privacy-aware AI services with hygiene checks and operational runbooks.

## 2. Architecture Diagram

```mermaid
flowchart LR
    Dev["Git Push"] --> CI["05 CI & 12 DevSecOps"]
    CI --> Infra["02/11 Terraform & 03 Ansible"]
    CI --> Ops["10 Helm -> 01/04/06/09 Runtime"]
    Ops --> AI["07/13 AI Agents"]
    Ops --> Mon["08 Prometheus & Grafana"]
```

## 3. Verification

```bash
./security/check-hygiene.sh
bash projects/13-ai-document-classification-agent/scripts/verify.sh
```

## Author

* **Name:** Md Abdulla Al Mahamud Rosi
* **Email:** abdullahalmahamudrosi@gmail.com
* **GitHub:** [almahamud1234](https://github.com/almahamud1234)
