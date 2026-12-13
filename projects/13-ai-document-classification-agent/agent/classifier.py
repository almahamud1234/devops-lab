#!/usr/bin/env python3
import json
import re
import sys

PII_PATTERNS = [
    (re.compile(r"\b[A-Z]{2}\d{2}[A-Z0-9]{11,30}\b"), "[REDACTED_IBAN]"),
    (re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"), "[REDACTED_EMAIL]"),
]

RULES = [
    ("invoice", "finance-ap", "high", ["invoice", "rechnung", "iban", "total due", "vat", "mwst"]),
    ("contract", "legal-ops", "medium", ["agreement", "vertrag", "nda", "clause", "liability"]),
    ("incident", "sre-oncall", "critical", ["outage", "502", "oomkilled", "latency", "sev1", "incident"]),
]

def redact_pii(text: str) -> str:
    cleaned = text
    for pattern, token in PII_PATTERNS:
        cleaned = pattern.sub(token, cleaned)
    return cleaned

def classify_document(raw_text: str) -> dict:
    sanitized = redact_pii(raw_text.strip())
    lowered = sanitized.lower()
    best_category = "general-admin"
    best_queue = "ops-triage"
    best_priority = "low"
    best_hits = 0
    for category, queue, priority, keywords in RULES:
        hits = sum(1 for kw in keywords if kw in lowered)
        if hits > best_hits:
            best_hits = hits
            best_category = category
            best_queue = queue
            best_priority = priority
    confidence = round(min(0.55 + best_hits * 0.14, 0.98), 2) if best_hits > 0 else 0.50
    return {
        "category": best_category,
        "target_queue": best_queue,
        "priority": best_priority,
        "confidence": confidence,
        "pii_redacted": sanitized != raw_text.strip(),
        "sanitized_preview": sanitized[:160],
    }

if __name__ == "__main__":
    sample = " ".join(sys.argv[1:]).strip() or "Rechnung #2026-88: Total due 1450 EUR with MwSt. Contact billing@vendor.de IBAN DE89370400440532013000"
    print(json.dumps(classify_document(sample), indent=2))
