import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "agent"))

from classifier import classify_document

class TestDocumentPipeline(unittest.TestCase):
    def test_sample_batch_accuracy_and_pii(self):
        sample_file = ROOT / "samples" / "documents.jsonl"
        for line in sample_file.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            res = classify_document(row["text"])
            self.assertEqual(res["category"], row["expected"], f"Failed on {row['id']}: {res}")
            if row["id"] == "doc-01":
                self.assertTrue(res["pii_redacted"])
                self.assertIn("IBAN", res["redacted_entities"])
                self.assertIn("EMAIL", res["redacted_entities"])
                self.assertNotIn("DE89370400440532013000", res["sanitized_preview"])

if __name__ == "__main__":
    unittest.main()
