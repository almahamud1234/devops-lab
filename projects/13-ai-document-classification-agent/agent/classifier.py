#!/usr/bin/env python3
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pii_redactor import redact_pii

CONFIDENCE_THRESHOLD = 0.65

CATEGORY_PROFILES: Dict[str, Dict] = {
    "invoice": {
        "queue": "finance-ap",
        "priority": "high",
        "terms": ["invoice", "rechnung", "iban", "total", "due", "vat", "mwst", "eur", "payment", "zahlungsziel"],
    },
    "contract": {
        "queue": "legal-ops",
        "priority": "medium",
        "terms": ["agreement", "vertrag", "nda", "clause", "liability", "haftung", "kuendigung", "confidential"],
    },
    "incident": {
        "queue": "sre-oncall",
        "priority": "critical",
        "terms": ["outage", "502", "504", "oomkilled", "latency", "sev1", "incident", "downtime", "rollback"],
    },
}

def tokenize(text: str) -> List[str]:
    return re.findall(r"[a-z0-9]+", text.lower())

def cosine_similarity(a: Counter, b: Counter) -> float:
    common = set(a.keys()) & set(b.keys())
    dot = sum(a[k] * b[k] for k in common)
    norm_a = math.sqrt(sum(v * v for v in a.values()))
    norm_b = math.sqrt(sum(v * v for v in b.values()))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)

def classify_document(raw_text: str) -> dict:
    sanitized, redacted_types = redact_pii(raw_text.strip())
    tokens = tokenize(sanitized)
    doc_vec = Counter(tokens)

    scores: Dict[str, float] = {}
    for category, cfg in CATEGORY_PROFILES.items():
        proto_vec = Counter(cfg["terms"])
        cos = cosine_similarity(doc_vec, proto_vec)
        keyword_hits = sum(1 for t in cfg["terms"] if t in doc_vec)
        score = min(0.99, round(cos * 1.45 + keyword_hits * 0.08, 3))
        scores[category] = score

    best_category = max(scores, key=scores.get)
    best_score = scores[best_category]
    needs_review = best_score < CONFIDENCE_THRESHOLD

    if needs_review:
        final_category = "unclassified-review"
        target_queue = "human-triage"
        priority = "medium"
    else:
        final_category = best_category
        target_queue = CATEGORY_PROFILES[best_category]["queue"]
        priority = CATEGORY_PROFILES[best_category]["priority"]

    return {
        "category": final_category,
        "target_queue": target_queue,
        "priority": priority,
        "confidence": best_score,
        "needs_human_review": needs_review,
        "pii_redacted": len(redacted_types) > 0,
        "redacted_entities": redacted_types,
        "scores": scores,
        "sanitized_preview": sanitized[:180],
    }

if __name__ == "__main__":
    sample = " ".join(sys.argv[1:]).strip() or "Rechnung #2026-88: Total due 1450 EUR with MwSt. Contact billing@vendor.de IBAN DE89370400440532013000 USt-IdNr DE123456789"
    print(json.dumps(classify_document(sample), indent=2))
