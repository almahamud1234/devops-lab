from typing import Tuple
import json
import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Sequence

from pii_redactor import CompiledRule, redact_text


class RoutingPolicyError(ValueError):
    """Raised when the routing policy configuration is missing or invalid."""


@dataclass(frozen=True)
class CategoryProfile:
    name: str
    queue: str
    priority: str
    terms: Tuple[str, ...]


@dataclass(frozen=True)
class RoutingPolicy:
    confidence_threshold: float
    ambiguity_margin: float
    cosine_multiplier: float
    keyword_bonus: float
    max_score: float
    fallback_category: str
    fallback_queue: str
    fallback_priority: str
    categories: Dict[str, CategoryProfile]


def _require_number(value: object, label: str, min_val: float, max_val: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise RoutingPolicyError(f"'{label}' must be a number.")
    num = float(value)
    if math.isnan(num) or math.isinf(num) or not (min_val <= num <= max_val):
        raise RoutingPolicyError(f"'{label}' must be between {min_val} and {max_val}.")
    return num


def _require_non_empty_str(value: object, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise RoutingPolicyError(f"'{label}' must be a non-empty string.")
    return value.strip()


def load_routing_policy(policy_path: Path) -> RoutingPolicy:
    if not policy_path.exists() or not policy_path.is_file():
        raise RoutingPolicyError(f"Routing policy file not found: {policy_path}")

    try:
        data = json.loads(policy_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise RoutingPolicyError(f"Failed to parse routing policy JSON: {exc}") from exc

    if not isinstance(data, dict):
        raise RoutingPolicyError("Routing policy root must be a JSON object.")

    threshold = _require_number(data.get("confidence_threshold"), "confidence_threshold", 0.0, 1.0)
    margin = _require_number(data.get("ambiguity_margin"), "ambiguity_margin", 0.0, 1.0)

    weights = data.get("scoring_weights")
    if not isinstance(weights, dict):
        raise RoutingPolicyError("'scoring_weights' must be an object.")
    cos_mult = _require_number(weights.get("cosine_multiplier"), "scoring_weights.cosine_multiplier", 0.0, 10.0)
    kw_bonus = _require_number(weights.get("keyword_bonus"), "scoring_weights.keyword_bonus", 0.0, 1.0)
    max_score = _require_number(weights.get("max_score"), "scoring_weights.max_score", 0.01, 1.0)

    fallback = data.get("fallback")
    if not isinstance(fallback, dict):
        raise RoutingPolicyError("'fallback' must be an object.")
    fb_cat = _require_non_empty_str(fallback.get("category"), "fallback.category")
    fb_queue = _require_non_empty_str(fallback.get("queue"), "fallback.queue")
    fb_prio = _require_non_empty_str(fallback.get("priority"), "fallback.priority")

    raw_cats = data.get("categories")
    if not isinstance(raw_cats, dict) or not raw_cats:
        raise RoutingPolicyError("'categories' must be a non-empty object.")

    categories: Dict[str, CategoryProfile] = {}
    for cat_name, cat_cfg in raw_cats.items():
        clean_cat = _require_non_empty_str(cat_name, "category name")
        if not isinstance(cat_cfg, dict):
            raise RoutingPolicyError(f"Category '{clean_cat}' must be an object.")
        queue = _require_non_empty_str(cat_cfg.get("queue"), f"categories.{clean_cat}.queue")
        priority = _require_non_empty_str(cat_cfg.get("priority"), f"categories.{clean_cat}.priority")
        raw_terms = cat_cfg.get("terms")
        if not isinstance(raw_terms, list) or not raw_terms:
            raise RoutingPolicyError(f"Category '{clean_cat}' must have a non-empty 'terms' list.")
        terms_list: List[str] = []
        for term in raw_terms:
            clean_term = _require_non_empty_str(term, f"categories.{clean_cat}.terms item").lower()
            terms_list.append(clean_term)
        categories[clean_cat] = CategoryProfile(
            name=clean_cat,
            queue=queue,
            priority=priority,
            terms=tuple(terms_list),
        )

    return RoutingPolicy(
        confidence_threshold=threshold,
        ambiguity_margin=margin,
        cosine_multiplier=cos_mult,
        keyword_bonus=kw_bonus,
        max_score=max_score,
        fallback_category=fb_cat,
        fallback_queue=fb_queue,
        fallback_priority=fb_prio,
        categories=categories,
    )


def tokenize(text: str) -> List[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def cosine_similarity(a: Counter, b: Counter) -> float:
    common = set(a.keys()) & set(b.keys())
    if not common:
        return 0.0
    dot = sum(a[k] * b[k] for k in common)
    norm_a = math.sqrt(sum(v * v for v in a.values()))
    norm_b = math.sqrt(sum(v * v for v in b.values()))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)


def classify_and_route(
    raw_text: str,
    policy: RoutingPolicy,
    pii_rules: Sequence[CompiledRule],
) -> dict:
    if not isinstance(raw_text, str):
        raise TypeError("raw_text must be a string.")

    sanitized, redacted_entities = redact_text(raw_text.strip(), pii_rules)
    doc_vec = Counter(tokenize(sanitized))

    scores: Dict[str, float] = {}
    for cat_name, profile in policy.categories.items():
        proto_vec = Counter(profile.terms)
        cos = cosine_similarity(doc_vec, proto_vec)
        keyword_hits = sum(1 for term in profile.terms if term in doc_vec)
        raw_score = cos * policy.cosine_multiplier + keyword_hits * policy.keyword_bonus
        scores[cat_name] = min(policy.max_score, round(raw_score, 3))

    ranked = sorted(scores.items(), key=lambda item: item[1], reverse=True)
    best_cat, best_score = ranked[0]
    second_score = ranked[1][1] if len(ranked) > 1 else 0.0
    margin_gap = round(best_score - second_score, 3)

    if best_score < policy.confidence_threshold:
        needs_review = True
        category = policy.fallback_category
        target_queue = policy.fallback_queue
        priority = policy.fallback_priority
        reason = f"below_threshold ({best_score} < {policy.confidence_threshold})"
    elif len(ranked) > 1 and margin_gap < policy.ambiguity_margin:
        needs_review = True
        category = policy.fallback_category
        target_queue = policy.fallback_queue
        priority = policy.fallback_priority
        reason = f"ambiguous_margin ({margin_gap} < {policy.ambiguity_margin})"
    else:
        needs_review = False
        profile = policy.categories[best_cat]
        category = profile.name
        target_queue = profile.queue
        priority = profile.priority
        reason = f"matched_{best_cat}"

    return {
        "category": category,
        "candidate_category": best_cat,
        "target_queue": target_queue,
        "priority": priority,
        "confidence": best_score,
        "margin_gap": margin_gap,
        "needs_human_review": needs_review,
        "routing_reason": reason,
        "pii_redacted": len(redacted_entities) > 0,
        "redacted_entities": redacted_entities,
        "scores": scores,
        "sanitized_preview": sanitized[:180],
    }


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parents[1]
    from pii_redactor import load_policy_rules

    rules = load_policy_rules(base_dir / "config" / "pii_policy.json")
    routing = load_routing_policy(base_dir / "config" / "routing_policy.json")
    sample = "Rechnung #2026-10: Total due 980 EUR with MwSt. Contact pay@example.de IBAN DE89370400440532013000"
    print(json.dumps(classify_and_route(sample, routing, rules), indent=2))
