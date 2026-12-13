# Project 12: DevSecOps, Secrets Management & Software Supply-Chain Security

## Problem Statement

Managing credentials and container artifacts in production is not like managing local configuration files. Storing a database password, API token, or private key as plain text or base64 inside a Kubernetes `Secret` manifest committed to Git exposes sensitive credentials to anyone with repository access, leaked CI logs, or compromised commit history. Base64 is an encoding format, not encryption—anyone with read access to `Secret` objects can decode it immediately.

Similarly, shipping a container image without an auditable package inventory (**SBOM — Software Bill of Materials**) or hardened runtime constraints leaves teams exposed during zero-day vulnerability disclosures and compliance audits (such as **GDPR / DSGVO** environments in Germany). When a critical dependency vulnerability is announced, engineering teams need a deterministic bill of materials and automated verification gates rather than manual guesswork.

This project solves both problems by keeping secret values out of Git via declarative `ExternalSecret` synchronization, codifying container runtime hardening invariants, and generating structured CycloneDX SBOM artifacts with repeatable verification.

---

## Architecture & Security Design

Rather than placing secret payloads in version control or relying on ad-hoc release checklists, this design separates **secret key references and policy definitions** (stored declaratively in Git) from **actual secret values** (stored in an external secret store such as HashiCorp Vault or a cloud secret manager and synced into Kubernetes).

| Component / Control | Role in Architecture | Why This Approach Is Used |
| :--- | :--- | :--- |
| `k8s/external-secret-db.yaml` | Declares an `ExternalSecret` mapping `secret/data/prod/order-service/postgres` to `order-service-db-secret` with `refreshInterval: 1h`. | Keeps raw credentials out of Git while allowing periodic secret rotation without editing application manifests. |
| `policies/container-security-policy.yaml` | Defines supply-chain and runtime invariants (`runAsNonRoot: true`, `UID 10001`, `readOnlyRootFilesystem: true`, capability drop `ALL`, CycloneDX SBOM). | Reduces container escape blast radius and makes security expectations explicit and reviewable in pull requests. |
| `scripts/generate-sbom-and-verify.sh` | Generates `sbom/order-service-sbom.json` via `syft` when available, or a deterministic CycloneDX manifest in offline/CI runs. | Ensures verification works reliably even when external SBOM binaries are not pre-installed on a workstation or runner. |
| `scripts/verify.sh` | Checks required files, scans manifests for plaintext secret assignments, and runs policy + SBOM checks. | Fails fast locally and in CI before unverified changes reach `origin/main`. |

---

## Project Structure

* `k8s/external-secret-db.yaml` — `ExternalSecret` mapping external KV path to Kubernetes `Secret`
* `policies/container-security-policy.yaml` — Runtime & supply-chain security policy specification
* `sbom/order-service-sbom.json` — Generated CycloneDX SBOM artifact
* `scripts/generate-sbom-and-verify.sh` — SBOM generator & policy invariant check
* `scripts/verify.sh` — End-to-end verification & plaintext-secret check
* `README.md` — Problem statement, architecture, runbook & troubleshooting

---

## Operational Runbook

```bash
./scripts/generate-sbom-and-verify.sh order-service:1.1.0
./scripts/verify.sh
kubectl apply -f k8s/external-secret-db.yaml
```

---

## Troubleshooting & Failure Modes

* **`ExternalSecret` stays unready or reports a sync error:** Inspect `kubectl describe externalsecret order-service-db-credentials -n prod-orders` and verify `ClusterSecretStore` (`vault-prod-kv`) authentication and secret path permissions.
* **SBOM generation falls back to deterministic manifest instead of `syft`:** Install `syft` and re-run `./scripts/generate-sbom-and-verify.sh <image:tag>` when full image-layer package scanning is required.
* **`verify.sh` fails on a potential hardcoded secret match:** Inspect `k8s/` and `policies/` for literal secret/password/token assignments and keep only references or non-secret policy settings.
