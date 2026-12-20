# DevOps Portfolio — Mock Interview Q&A (Round 1 & 2)

Concise, interview-ready answers covering Kubernetes zero-downtime rollouts, container hardening, observability triage, and AI agent guardrails.

---

## Q1. Kubernetes Zero-Downtime & Readiness Probes (`Project 06`)
**Question:** *In your `prod-web` Kubernetes deployment, you configured `maxUnavailable: 0` with a `readinessProbe`, and dropped all Linux capabilities (`capabilities.drop: ["ALL"]`). What happens during a rolling deployment if the new container image has a bug and fails its `readinessProbe`?*

**Interview Answer:**
> "Because `maxUnavailable` is set to `0` and `maxSurge` is `1`, Kubernetes creates one new pod with the buggy image, routes no traffic to it while its `readinessProbe` is failing, and refuses to terminate any of the existing healthy pods. The rollout pauses safely at zero downtime, allowing us to inspect the failing pod's logs and run `kubectl rollout undo` to roll back cleanly."

**Key Takeaway:** `readinessProbe` prevents unready pods from joining `Service` endpoints, while `maxUnavailable: 0` preserves existing healthy capacity.

---

## Q2. Observability & Incident Triage (`Project 08`)
**Question:** *Your `HighContainerMemoryPressure` alert fires in production (`> 85%` of memory limit for 5 minutes). Walk me through your step-by-step triage process before making any changes.*

**Interview Answer:**
> "First, I stay in read-only mode to avoid making blind changes. I check `kubectl top pods` and `kubectl describe pod` in `prod-web` to see current memory consumption, check for recent `OOMKilled` events, and inspect container logs for errors or traffic spikes. Next, I compare recent deployments or config changes to distinguish between an application memory leak and an under-sized memory limit, and only then apply a controlled fix or rollback."

**Key Takeaway:** Always diagnose root cause using read-only metrics, events, and logs before restarting or mutating production state.

---

## Q3. DevOps AI Agent Guardrails (`Project 07`)
**Question:** *If a company asks you to integrate your Python DevOps Agent with a live production cluster, how would you prevent prompt injection or hallucinated commands from causing an outage?*

**Interview Answer:**
> "I enforce defense in depth at three layers: first, the agent can only invoke strictly allowlisted Python diagnostic functions—never arbitrary shell commands. Second, its Kubernetes ServiceAccount is bound to a read-only RBAC Role, so it physically lacks cluster permissions to delete or mutate workloads. Third, any remediation action requires explicit human-in-the-loop approval and audit logging before execution."

**Key Takeaway:** Combine code-level command allowlisting, cluster-level read-only RBAC, and human-in-the-loop approval.

---

## Q4. Non-Root Containers & Unprivileged Ports (`Project 06`)
**Question:** *Why did you run `nginx-unprivileged` on port `8080` instead of standard `nginx` on port `80` in your Kubernetes deployment?*

**Interview Answer:**
> "Binding to ports below 1024 requires root privileges in Linux. Running `nginx-unprivileged` on port `8080` allows the container to run strictly as a non-root user (`runAsNonRoot: true`, UID `101`), while the Kubernetes `Service` maps external port `80` to `targetPort: 8080`—eliminating root access inside the container without changing how clients connect."

**Key Takeaway:** Non-root execution reduces container breakout impact while `Service` port mapping handles external port `80`.

---

## Q5. Default-Deny Egress NetworkPolicy (`Project 06`)
**Question:** *In Project 06, why did you configure a `NetworkPolicy` that denies all egress traffic except DNS (`UDP :53`)?*

**Interview Answer:**
> "A stateless web frontend has no reason to initiate outbound connections to external servers or internal databases. By restricting egress solely to `UDP :53` for CoreDNS resolution, we block data exfiltration, reverse shells, and lateral movement even if the web container is compromised."

**Key Takeaway:** Egress isolation enforces zero-trust networking and limits blast radius after a compromise.
