"""Tests for config-driven SRE triage, SQLite cooldown state, and LLM fallback."""

import json
from pathlib import Path
import tempfile
import time
import unittest
from src.cli import run_triage_payload
from src.llm_adapter import LLMTriageAdapter
from src.state_store import RemediationStateStore


class TestConfigDrivenSREAgent(unittest.TestCase):
    def setUp(self):
        self.project_root = Path(__file__).resolve().parent.parent
        self.payloads_dir = self.project_root / "payloads"

    def test_memory_leak_payload_triage(self):
        payload = json.loads((self.payloads_dir / "memory-leak.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            audit = run_triage_payload(payload, self.project_root, state_db=Path(tmp) / "state.db")
            self.assertEqual(audit["top_hypothesis"], "memory_pressure_or_leak")
            self.assertEqual(audit["policy_decision"], "auto_execute")
            self.assertEqual(audit["status"], "dry_run_ready")
            self.assertIn("rollout restart deployment/order-api", audit["command"])

    def test_bad_deploy_crashloop_requires_approval_and_rollback(self):
        payload = json.loads((self.payloads_dir / "bad-deploy-crashloop.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            audit = run_triage_payload(payload, self.project_root, state_db=Path(tmp) / "state.db")
            self.assertEqual(audit["top_hypothesis"], "bad_rollout_regression")
            self.assertEqual(audit["policy_decision"], "require_approval")
            self.assertEqual(audit["status"], "pending_human_approval")
            self.assertIn("rollout undo deployment/checkout-service", audit["command"])

    def test_sqlite_state_enforces_cooldown(self):
        payload = json.loads((self.payloads_dir / "memory-leak.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            db_path = Path(tmp) / "state.db"
            store = RemediationStateStore(db_path)
            store.record_event("order-api", "production", "rolling_restart", "dry_run_ready", ts=time.time() - 30)
            audit = run_triage_payload(payload, self.project_root, state_db=db_path)
            self.assertEqual(audit["policy_decision"], "block_cooldown")
            self.assertEqual(audit["status"], "block_cooldown")

    def test_ambiguous_spike_escalates_with_diagnostics(self):
        payload = json.loads((self.payloads_dir / "ambiguous-spike.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            audit = run_triage_payload(payload, self.project_root, state_db=Path(tmp) / "state.db")
            self.assertEqual(audit["policy_decision"], "escalate_manual")
            self.assertIsNone(audit["command"])
            self.assertGreaterEqual(len(audit["diagnostic_commands"]), 3)

    def test_llm_adapter_disabled_by_default_without_provider(self):
        adapter = LLMTriageAdapter(provider="none", api_key="")
        self.assertFalse(adapter.is_enabled())
        self.assertIsNone(adapter.analyze_incident({}, []))


if __name__ == "__main__":
    unittest.main()
