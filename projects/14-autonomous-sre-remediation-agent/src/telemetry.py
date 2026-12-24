from .models import DeploymentContext, IncidentContext


def build_incident_context(payload: dict) -> IncidentContext:
    labels = payload.get("labels", {})
    metrics = payload.get("metrics", {})
    context = payload.get("context", {})
    dep_raw = context.get("deployment", {})

    deployment = DeploymentContext(
        revision=dep_raw.get("revision"),
        minutes_since_deploy=dep_raw.get("minutes_since_deploy"),
        previous_revision=dep_raw.get("previous_revision"),
        is_canary=bool(dep_raw.get("is_canary", False)),
    )

    return IncidentContext(
        alert_name=labels.get("alertname", "UnknownAlert"),
        service=labels.get("service", "unknown-service"),
        namespace=labels.get("namespace", "default"),
        severity=labels.get("severity", "warning"),
        memory_utilization=float(metrics.get("memory_utilization", 0.0)),
        cpu_utilization=float(metrics.get("cpu_utilization", 0.0)),
        disk_free_ratio=float(metrics.get("disk_free_ratio", 1.0)),
        error_rate_5xx=float(metrics.get("error_rate_5xx", 0.0)),
        p99_latency_ms=float(metrics.get("p99_latency_ms", 0.0)),
        restarts_15m=int(metrics.get("restarts_15m", 0)),
        oom_kills_1h=int(metrics.get("oom_kills_1h", 0)),
        blast_radius_tier=context.get("blast_radius_tier", "standard"),
        downstream_services=list(context.get("downstream_services", [])),
        recent_remediations_1h=int(context.get("recent_remediations_1h", 0)),
        seconds_since_last_remediation=context.get("seconds_since_last_remediation"),
        deployment=deployment,
        raw_labels=labels,
    )
