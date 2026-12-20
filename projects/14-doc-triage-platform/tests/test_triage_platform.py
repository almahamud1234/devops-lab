import json
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
CONFIG_DIR = PROJECT_ROOT / "config"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from classifier import RoutingPolicyError, classify_and_route, load_routing_policy
from pii_redactor import PolicyError, load_policy_rules, redact_text
from triage_service import DocTriageService


class TestDocTriagePlatform(unittest.TestCase):
    def setUp(self) -> None:
        self.pii_rules = load_policy_rules(CONFIG_DIR / "pii_policy.json")
        self.routing_policy = load_routing_policy(CONFIG_DIR / "routing_policy.json")

    def test_pii_redaction_masks_sensitive_fields(self) -> None:
        text = "Contact test@example.de or +49 30 5551234, IBAN DE89370400440532013000"
        cleaned, entities = redact_text(text, self.pii_rules)
        self.assertEqual(
            cleaned,
            "Contact [REDACTED_EMAIL] or [REDACTED_PHONE], IBAN [REDACTED_IBAN]",
        )
        self.assertEqual(entities, ["IBAN", "EMAIL", "DE_PHONE"])
        self.assertNotIn("test@example.de", cleaned)
        self.assertNotIn("DE89370400440532013000", cleaned)

    def test_fail_closed_on_invalid_regex_in_pii_policy(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            bad_policy = Path(tmpdir) / "bad_pii.json"
            bad_policy.write_text(
                json.dumps(
                    {
                        "version": "1.0",
                        "rules": [
                            {
                                "name": "BROKEN",
                                "pattern": "[unclosed_group",
                                "replacement": "[X]",
                                "enabled": True,
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaises(PolicyError):
                load_policy_rules(bad_policy)

    def test_fail_closed_on_invalid_routing_threshold(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            raw = json.loads((CONFIG_DIR / "routing_policy.json").read_text(encoding="utf-8"))
            raw["confidence_threshold"] = 1.5
            bad_routing = Path(tmpdir) / "bad_routing.json"
            bad_routing.write_text(json.dumps(raw), encoding="utf-8")
            with self.assertRaises(RoutingPolicyError):
                load_routing_policy(bad_routing)

    def test_ambiguous_or_low_confidence_routes_to_human_triage(self) -> None:
        vague_doc = "General note without clear domain terms."
        res = classify_and_route(vague_doc, self.routing_policy, self.pii_rules)
        self.assertTrue(res["needs_human_review"])
        self.assertEqual(res["category"], "unclassified-review")
        self.assertEqual(res["target_queue"], "human-triage")

    def test_idempotency_prevents_duplicate_queue_entries(self) -> None:
        service = DocTriageService(routing_policy=self.routing_policy, pii_rules=self.pii_rules)
        doc = "Invoice total due 500 EUR with vat"
        first = service.submit_document(doc, doc_id="inv-001")
        second = service.submit_document(doc, doc_id="inv-001")

        self.assertFalse(first["duplicate"])
        self.assertTrue(second["duplicate"])
        self.assertEqual(len(service.store.queues.get("finance-ap", [])), 1)
        self.assertEqual(len(service.store.audit_log), 1)


if __name__ == "__main__":
    unittest.main()
