import hashlib
import json
import threading
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Sequence

from classifier import RoutingPolicy, classify_and_route, load_routing_policy
from pii_redactor import CompiledRule, load_policy_rules


@dataclass
class TriageStore:
    processed_by_key: Dict[str, dict] = field(default_factory=dict)
    queues: Dict[str, List[dict]] = field(default_factory=dict)
    audit_log: List[dict] = field(default_factory=list)


def build_idempotency_key(raw_text: str, explicit_key: Optional[str] = None) -> str:
    if isinstance(explicit_key, str) and explicit_key.strip():
        return explicit_key.strip()
    digest = hashlib.sha256(raw_text.strip().encode("utf-8")).hexdigest()
    return f"sha256:{digest[:16]}"


class DocTriageService:
    def __init__(
        self,
        routing_policy: RoutingPolicy,
        pii_rules: Sequence[CompiledRule],
        store: Optional[TriageStore] = None,
    ) -> None:
        self.routing_policy = routing_policy
        self.pii_rules = list(pii_rules)
        self.store = store if store is not None else TriageStore()
        self._lock = threading.Lock()

    @classmethod
    def from_config_dir(cls, config_dir: Path) -> "DocTriageService":
        pii_rules = load_policy_rules(config_dir / "pii_policy.json")
        routing_policy = load_routing_policy(config_dir / "routing_policy.json")
        return cls(routing_policy=routing_policy, pii_rules=pii_rules)

    def submit_document(
        self,
        raw_text: str,
        doc_id: Optional[str] = None,
        idempotency_key: Optional[str] = None,
    ) -> dict:
        if not isinstance(raw_text, str) or not raw_text.strip():
            raise ValueError("Document 'raw_text' must be a non-empty string.")

        idem_key = build_idempotency_key(raw_text, idempotency_key)

        with self._lock:
            if idem_key in self.store.processed_by_key:
                cached = dict(self.store.processed_by_key[idem_key])
                cached["duplicate"] = True
                return cached

        decision = classify_and_route(raw_text, self.routing_policy, self.pii_rules)
        timestamp = datetime.now(timezone.utc).isoformat()
        resolved_doc_id = (doc_id.strip() if isinstance(doc_id, str) and doc_id.strip() else idem_key)

        record = {
            "doc_id": resolved_doc_id,
            "idempotency_key": idem_key,
            "processed_at": timestamp,
            "duplicate": False,
            **decision,
        }

        with self._lock:
            if idem_key in self.store.processed_by_key:
                cached = dict(self.store.processed_by_key[idem_key])
                cached["duplicate"] = True
                return cached

            self.store.processed_by_key[idem_key] = record
            target_queue = record["target_queue"]
            self.store.queues.setdefault(target_queue, []).append(record)
            self.store.audit_log.append(
                {
                    "doc_id": resolved_doc_id,
                    "idempotency_key": idem_key,
                    "processed_at": timestamp,
                    "category": record["category"],
                    "target_queue": target_queue,
                    "priority": record["priority"],
                    "confidence": record["confidence"],
                    "margin_gap": record["margin_gap"],
                    "needs_human_review": record["needs_human_review"],
                    "routing_reason": record["routing_reason"],
                    "pii_redacted": record["pii_redacted"],
                    "redacted_entities": record["redacted_entities"],
                }
            )
            return dict(record)

    def export_state(self, output_path: Path) -> None:
        with self._lock:
            payload = {
                "queues": self.store.queues,
                "audit_log": self.store.audit_log,
            }
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parents[1]
    svc = DocTriageService.from_config_dir(project_root / "config")

    sample_doc = "Outage SEV1: 502 and 504 errors with OOMKilled on worker. Admin: ops@example.de"
    first = svc.submit_document(sample_doc, doc_id="inc-101")
    second = svc.submit_document(sample_doc, doc_id="inc-101")

    print("First submission :", json.dumps({"doc_id": first["doc_id"], "queue": first["target_queue"], "duplicate": first["duplicate"], "pii_redacted": first["pii_redacted"]}))
    print("Second submission:", json.dumps({"doc_id": second["doc_id"], "queue": second["target_queue"], "duplicate": second["duplicate"]}))
    print("Queue counts     :", {q: len(items) for q, items in svc.store.queues.items()})
