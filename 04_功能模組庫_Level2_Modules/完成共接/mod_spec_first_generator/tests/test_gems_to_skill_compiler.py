"""Unit tests for Gems-to-SKILL.md Compiler, Second-Brain Prober & Cockpit Scaffolder (v2.0.0)."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.engine.gems_to_skill_compiler import (  # noqa: E402
    audit_github_pages_cockpit,
    compile_gem_to_skill_md,
    generate_github_pages_deploy_workflow,
    probe_second_brain_tools,
    scaffold_static_cockpit,
)


class TestGemsToSkillAndCockpitV2(unittest.TestCase):
    def test01_compile_gem_to_valid_skill_md(self) -> None:
        out = compile_gem_to_skill_md(
            slug="Harness Spec Auditor!",
            description="Audit automotive wire harness BOM and pinouts",
            raw_gem_prompt="Inspect every connector pinout against 911976 catalog.",
            triggers=["Audit harness BOM", "Check 911976 pinouts"],
            capabilities=["Run Python DXF parser", "Generate Excel BOM"],
            acceptance_checks=["0 unclassified layers", "ZDR 0.00 MB"],
        )
        self.assertEqual(out["slug"], "harness-spec-auditor")
        self.assertTrue(out["skill_md"].startswith("---\nname: harness-spec-auditor\n"))
        self.assertEqual(len(out["sha256"]), 64)

    def test02_cockpit_audit_blocks_secrets_and_oversized(self) -> None:
        bad = audit_github_pages_cockpit([
            {"path": "index.html", "size_mb": 0.2, "text": "const key = 'gsk_1234567890abcdefghijklmno';"},
            {"path": "media/raw.mp4", "size_mb": 140.0, "text": ""},
        ])
        self.assertFalse(bad["passed"])
        self.assertEqual(bad["oversized_files"], ["media/raw.mp4"])
        self.assertEqual(bad["secret_hits"][0]["secret_type"], "GROQ_KEY")

    def test03_oidc_deploy_workflow_and_cockpit_scaffold(self) -> None:
        yml = generate_github_pages_deploy_workflow("main", ".")
        self.assertIn("pages: write", yml)
        self.assertIn("id-token: write", yml)
        self.assertIn("actions/deploy-pages@v4", yml)

        with tempfile.TemporaryDirectory() as td:
            res = scaffold_static_cockpit(
                "PHANToM Cockpit Demo",
                [{"heading": "Telemetry", "body": "0.00 MB ZDR"}],
                td,
            )
            self.assertTrue(Path(res["index_html"]).exists())
            self.assertTrue(Path(res["deploy_yml"]).exists())
            self.assertTrue(res["preflight_audit"]["passed"])

    def test04_live_second_brain_cli_probe(self) -> None:
        info = probe_second_brain_tools()
        self.assertIn("nlm", info)
        self.assertIn("gh", info)


if __name__ == "__main__":
    unittest.main(verbosity=2)
