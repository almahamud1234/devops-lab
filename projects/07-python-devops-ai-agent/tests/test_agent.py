from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from agent.core import run_devops_audit_agent
from agent.tools import run_allowlisted_check


class DevOpsAgentTests(unittest.TestCase):
    def test_repo_root_detection_and_audits(self) -> None:
        repo_root = Path(__file__).resolve().parents[3]
        report = run_devops_audit_agent(repo_root=repo_root, goal="Unit test audit")
        self.assertTrue(report.requires_human_approval)
        self.assertIsInstance(report.tool_results, dict)
        repo_audit = report.tool_results["repo_audit"]
        self.assertTrue(repo_audit["ok"])
        self.assertGreaterEqual(repo_audit["project_count"], 8)

    def test_blocked_command_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            res = run_allowlisted_check(Path(tmp), "rm_rf_dangerous")
            self.assertFalse(res["ok"])
            self.assertIn("not allowlisted", str(res["error"]))


if __name__ == "__main__":
    unittest.main()
