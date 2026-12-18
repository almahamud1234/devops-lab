import argparse
import json
import sys
from pathlib import Path

from classifier import RoutingPolicyError, load_routing_policy
from pii_redactor import PolicyError, load_policy_rules
from triage_service import DocTriageService, TriageStore


def load_store_from_file(state_path: Path) -> TriageStore:
    store = TriageStore()
    if not state_path.exists():
        return store

    data = json.loads(state_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("State file must contain a JSON object.")

    queues = data.get("queues", {})
    audit_log = data.get("audit_log", [])
    if not isinstance(queues, dict) or not isinstance(audit_log, list):
        raise ValueError("Invalid state structure: 'queues' must be object and 'audit_log' must be list.")

    store.queues = {str(k): list(v) for k, v in queues.items() if isinstance(v, list)}
    store.audit_log = list(audit_log)

    for queue_items in store.queues.values():
        for record in queue_items:
            if isinstance(record, dict) and isinstance(record.get("idempotency_key"), str):
                clean_rec = dict(record)
                clean_rec["duplicate"] = False
                store.processed_by_key[clean_rec["idempotency_key"]] = clean_rec

    return store


def process_jsonl_file(service: DocTriageService, input_path: Path) -> list:
    if not input_path.exists() or not input_path.is_file():
        raise FileNotFoundError(f"Input JSONL file not found: {input_path}")

    results = []
    for line_no, line in enumerate(input_path.read_text(encoding="utf-8").splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue
        item = json.loads(stripped)
        if not isinstance(item, dict) or "text" not in item:
            raise ValueError(f"Line {line_no} in {input_path} must be a JSON object with a 'text' field.")
        res = service.submit_document(
            raw_text=item["text"],
            doc_id=item.get("doc_id"),
            idempotency_key=item.get("idempotency_key"),
        )
        results.append(res)
    return results


def main(argv: list | None = None) -> int:
    parser = argparse.ArgumentParser(description="Document Triage Platform CLI")
    parser.add_argument("--config-dir", type=Path, default=Path("config"), help="Path to config directory")
    parser.add_argument("--text", type=str, help="Single document text to classify and route")
    parser.add_argument("--doc-id", type=str, help="Optional document ID")
    parser.add_argument("--idempotency-key", type=str, help="Optional idempotency key")
    parser.add_argument("--input-jsonl", type=Path, help="Path to JSONL file containing documents")
    parser.add_argument("--state-file", type=Path, help="Optional JSON file to persist and reload triage state")

    args = parser.parse_args(argv)

    if not args.text and not args.input_jsonl:
        parser.error("Provide either --text or --input-jsonl.")

    try:
        pii_rules = load_policy_rules(args.config_dir / "pii_policy.json")
        routing_policy = load_routing_policy(args.config_dir / "routing_policy.json")
        store = load_store_from_file(args.state_file) if args.state_file else TriageStore()
        service = DocTriageService(routing_policy=routing_policy, pii_rules=pii_rules, store=store)

        outputs = []
        if args.text:
            outputs.append(
                service.submit_document(
                    raw_text=args.text,
                    doc_id=args.doc_id,
                    idempotency_key=args.idempotency_key,
                )
            )
        if args.input_jsonl:
            outputs.extend(process_jsonl_file(service, args.input_jsonl))

        if args.state_file:
            service.export_state(args.state_file)

        print(
            json.dumps(
                {
                    "processed_count": len(outputs),
                    "results": outputs,
                    "queue_counts": {q: len(items) for q, items in service.store.queues.items()},
                },
                indent=2,
            )
        )
        return 0
    except (PolicyError, RoutingPolicyError, ValueError, FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
