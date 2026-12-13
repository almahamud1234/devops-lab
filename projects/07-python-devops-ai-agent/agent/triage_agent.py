#!/usr/bin/env python3
import json
import sys

def triage_incident(raw_log: str) -> dict:
    text = raw_log.strip()
    upper = text.upper()
    if "OOMKILLED" in upper or "OUT OF MEMORY" in upper:
        return {"severity": "high", "category": "memory-limit", "action": "Inspect container memory profile and tune resource limits.", "sample": text[:120]}
    if "502" in upper or "504" in upper or "UPSTREAM" in upper:
        return {"severity": "high", "category": "upstream-routing", "action": "Check backend readiness probes, timeouts, and upstream health.", "sample": text[:120]}
    return {"severity": "medium", "category": "general-ops", "action": "Correlate metrics, recent deploys, and application logs.", "sample": text[:120]}

if __name__ == "__main__":
    sample_input = " ".join(sys.argv[1:]).strip() or "Pod checkout-api exited with OOMKilled on node-02"
    print(json.dumps(triage_incident(sample_input), indent=2))
