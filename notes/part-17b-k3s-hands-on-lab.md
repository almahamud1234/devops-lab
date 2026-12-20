# Part 17B: Hands-On Kubernetes Lab with k3s

## What Was Tested
- Installed lightweight single-node `k3s` (`v1.37.3+k3s1`) inside `ubuntu-lab` VM (`linux/arm64`) with `--disable=traefik,servicelb,metrics-server` and verified node readiness (`kubectl get nodes`).
- Applied a combined manifest containing `ConfigMap` (`app-config`), `Secret` (`app-secrets`), `Deployment` (`web-app`, 2 replicas with `readinessProbe` and `livenessProbe`), and `ClusterIP` `Service` (`web-app-svc`).
- Verified injected environment variables (`APP_MODE`, `LOG_LEVEL`, `DB_PASSWORD`), confirmed `Liveness` and `Readiness` probe settings via `kubectl describe pod`, and tested internal service reachability using an ephemeral `curl-test` pod.
- Cleaned up manifests, removed `~/k8s-lab`, uninstalled `k3s` (`k3s-uninstall.sh`), and stopped `ubuntu-lab`.

## Key Takeaways
- `envFrom` with `configMapRef` and `secretRef` injects configuration and credentials cleanly into containers.
- Disabling unused `k3s` add-ons keeps lightweight single-node labs responsive on constrained VMs.
