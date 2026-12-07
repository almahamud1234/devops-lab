# Part 16: Kubernetes Core Architecture, Pods, Deployments & Services

## Key Concepts
- **Control Plane & Worker Nodes:** Control plane manages cluster state (`kube-apiserver`, `etcd`, `scheduler`, `controller-manager`); worker nodes run workloads via `kubelet`, `kube-proxy`, and a container runtime (`containerd`).
- **Pod:** Smallest deployable unit in Kubernetes; shares network namespace and storage volumes among co-located containers.
- **Deployment:** Declaratively manages replica counts, rolling updates, self-healing replacements, and rollbacks.
- **Service:** Provides stable networking and load balancing across dynamic Pods using label selectors (`ClusterIP`, `NodePort`, `LoadBalancer`).

## Manifests & Commands Reviewed
- Declarative `Deployment` (`replicas`, `selector`, `template`) and `Service` (`ClusterIP`, `port`, `targetPort`) YAML definitions.
- Core inspection/management workflow: `kubectl get pods`, `kubectl describe pod <name>`, `kubectl logs <name>`, `kubectl apply -f <manifest.yaml>`.

## Interview Q&A
1. **What is the difference between a Pod and a Deployment in Kubernetes?**
   - A Pod runs one or more tightly coupled containers, whereas a Deployment manages ReplicaSets of Pods to ensure desired scale, rolling updates, and rollbacks.
2. **Why is a Kubernetes Service needed when Pods already have IP addresses?**
   - Pod IPs are ephemeral and change when Pods restart or reschedule; a Service provides a stable virtual IP, DNS name, and load balancing across matching Pods.
3. **What role does `etcd` play in a Kubernetes cluster?**
   - It is the distributed key-value store holding the cluster's authoritative configuration and state data.
