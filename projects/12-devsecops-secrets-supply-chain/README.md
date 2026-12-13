# Project 12: Enterprise DevSecOps, Secrets Management & Software Supply-Chain Security

## Problem Statement

Storing credentials or tokens inside Kubernetes manifests committed to Git—or relying on base64 encoding as if it were encryption—exposes sensitive secrets in version control, CI logs, and cluster objects. Equally risky is running production containers as `root` with writable root filesystems or shipping images without a Software Bill of Materials (**SBOM**), which slows incident response during vulnerability disclosures and complicates **GDPR / DSGVO** compliance in European production environments.

This project models an end-to-end DevSecOps baseline combining a Vault-backed `ClusterSecretStore` and `ExternalSecret` synchronization, a hardened `Deployment` (`runAsNonRoot`, `UID 10001`, `readOnlyRootFilesystem: true`, `drop: ["ALL"]`, `automountServiceAccountToken: false`), supply-chain policy checks, and CycloneDX SBOM generation.

---

## Architecture & Security Design

| Component | Role in Architecture | Security & Operational Benefit |
| :--- | :--- | :--- |
| `k8s/cluster-secret-store.yaml` | Configures cluster-wide access to Vault KV v2 (`vault-prod-kv`) using Kubernetes service-account auth. | Centralizes secret store connection details and avoids duplicating auth configs per namespace. |
| `k8s/external-secret-db.yaml` | Syncs `secret/data/prod/order-service/postgres` into `order-service-db-secret` every `1h`. | Keeps secret values out of Git while enabling periodic rotation without manual manifest edits. |
| `k8s/hardened-order-deployment.yaml` | Runs `order-service` as non-root (`10001`), read-only root FS with `/tmp` `emptyDir`, dropped capabilities (`ALL`), and disabled token automount. | Shrinks container escape blast radius and blocks unauthorized writes to the container filesystem. |
| `policies/container-security-policy.yaml` | Codifies SBOM format (`cyclonedx-json`), secret-hygiene rules, and pod security invariants. | Makes runtime and supply-chain requirements explicit, auditable, and testable. |
| `scripts/generate-sbom-and-verify.sh` & `scripts/verify.sh` | Generates `sbom/order-service-sbom.json` and checks manifests for secret leaks and security invariants. | Catches misconfigurations and secret hygiene issues before changes reach `origin/main`. |

---

## Project Structure

* `k8s/cluster-secret-store.yaml` — Vault KV v2 `ClusterSecretStore` definition
* `k8s/external-secret-db.yaml` — `ExternalSecret` syncing PostgreSQL credentials every hour
* `k8s/hardened-order-deployment.yaml` — Hardened `order-service` Kubernetes `Deployment`
* `policies/container-security-policy.yaml` — Supply-chain and runtime security policy
* `sbom/order-service-sbom.json` — Generated CycloneDX SBOM output
* `scripts/generate-sbom-and-verify.sh` — SBOM generator and policy checker
* `scripts/verify.sh` — End-to-end verification and secret-hygiene gate
* `README.md` — Problem statement, design rationale, structure, runbook & troubleshooting

---

## Operational Runbook

```bash
./scripts/generate-sbom-and-verify.sh order-service:1.1.0
./scripts/verify.sh
kubectl apply -f k8s/cluster-secret-store.yaml -f k8s/external-secret-db.yaml -f k8s/hardened-order-deployment.yaml
```

---

## Troubleshooting & Failure Modes

* **Pod fails with `ReadOnlyRootFilesystem` error:** If the application writes temporary files or logs outside `/tmp`, mount an explicit `emptyDir` volume at the required path rather than weakening `readOnlyRootFilesystem: false`.
* **`ExternalSecret` shows sync failure:** Check `kubectl describe externalsecret order-service-db-credentials -n prod-orders` and verify Vault KV v2 path permissions and `ClusterSecretStore` connectivity.
* **`verify.sh` fails on plaintext secret pattern:** Remove any literal secret/password/token assignment in `k8s/` or `policies/` and keep only references or policy settings.
