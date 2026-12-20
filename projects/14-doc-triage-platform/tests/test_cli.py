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

from cli import load_store_from_file, main as cli_main, process_jsonl_file
from triage_service import DocTriageService


class TestCliAndPersistence(unittest.TestCase):
    def test_persistent_state_prevents_duplicate_across_runs(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            state_file = Path(tmpdir) / "state.json"
            doc_text = "Invoice total due 750 EUR with vat, mail ap@example.de"

            rc1 = cli_main(
                [
                    "--config-dir",
                    str(CONFIG_DIR),
                    "--text",
                    doc_text,
                    "--doc-id",
                    "p-1",
                    "--state-file",
                    str(state_file),
                ]
            )
            self.assertEqual(rc1, 0)
            self.assertTrue(state_file.exists())

            rc2 = cli_main(
                [
                    "--config-dir",
                    str(CONFIG_DIR),
                    "--text",
                    doc_text,
                    "--doc-id",
                    "p-1",
                    "--state-file",
                    str(state_file),
                ]
            )
            self.assertEqual(rc2, 0)

            reloaded = load_store_from_file(state_file)
            self.assertEqual(len(reloaded.queues.get("finance-ap", [])), 1)
            self.assertEqual(len(reloaded.audit_log), 1)

    def test_process_jsonl_batch(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            jsonl_path = Path(tmpdir) / "batch.jsonl"
            jsonl_path.write_text(
                "\n".join(
                    [
                        json.dumps({"doc_id": "b-1", "text": "Outage SEV1 502 error rollback"}),
                        json.dumps({"doc_id": "b-2", "text": "NDA agreement confidentiality clause"}),
                    ]
                )
                + "\n",
                encoding="utf-8",
            )

            service = DocTriageService.from_config_dir(CONFIG_DIR)
            results = process_jsonl_file(service, jsonl_path)
            self.assertEqual(len(results), 2)
            self.assertEqual(len(service.store.queues.get("sre-oncall", [])), 1)
            self.assertEqual(len(service.store.queues.get("legal-ops", [])), 1)


if __name__ == "__main__":
    unittest.main()
