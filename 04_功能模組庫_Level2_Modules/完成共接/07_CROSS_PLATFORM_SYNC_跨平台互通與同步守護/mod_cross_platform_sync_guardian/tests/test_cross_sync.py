# -*- coding: utf-8 -*-
"""PG-MOD-105 closure tests (stdlib unittest, tempdirs only)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KERNEL = Path(__file__).resolve().parents[1] / "src" / "cross_platform_sync.py"
SEAL = ["AGENTS.md", "handoff.md", "config/comprehensive_module_matrix.yaml",
        "config/global_module_activation.yaml", "config/intent_alias_router.yaml"]


def run(mother, work, mode, platform):
    cmd = [sys.executable, str(KERNEL), mode, "--platform", platform,
           "--mother", str(mother), "--worktree", str(work)]
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")


def build(base: Path):
    mother, work = base / "mother", base / "worktree"
    for root in (mother, work):
        (root / "config").mkdir(parents=True)
        (root / "scripts").mkdir(parents=True)
        for rel in SEAL:
            p = root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(f"# {rel}\n", encoding="utf-8")
        (root / "config" / "pawn_sync_whitelist.json").write_text(json.dumps(
            {"allow": ["AGENTS.md", "handoff.md", "scripts/"],
             "deny_dirs": [], "deny_suffixes": [".pyc"]}), encoding="utf-8")
    (mother / "handoff.md").write_text(
        "# H\n\n## X (Ground Truth State)\n\n### [OLD] baseline\nbody\n", encoding="utf-8")
    (work / "handoff.md").write_text(
        "# H\n\n## X (Ground Truth State)\n\n### [NEW] from antigravity\nbody2\n", encoding="utf-8")
    (work / "AGENTS.md").write_text("# diverged\n", encoding="utf-8")
    return mother, work


class TestCrossSync(unittest.TestCase):
    def test_full_handshake(self):
        with tempfile.TemporaryDirectory() as td:
            mother, work = build(Path(td))
            self.assertEqual(run(mother, work, "init", "opencode").returncode, 0)
            r = run(mother, work, "wakeup", "opencode")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("counterpart=antigravity", r.stdout)
            self.assertEqual(run(mother, work, "checkout", "antigravity").returncode, 0)
            denied = run(mother, work, "checkout", "opencode")
            self.assertEqual(denied.returncode, 2)
            r = run(mother, work, "checkin", "antigravity")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("merged_handoff_sections=1", r.stdout)
            mother_handoff = (mother / "handoff.md").read_text(encoding="utf-8")
            self.assertIn("[NEW] from antigravity", mother_handoff)
            self.assertIn("[OLD] baseline", mother_handoff)  # union, never overwrite
            r = run(mother, work, "verify", "opencode")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            rep = json.loads((mother / "config" / "cross_sync" / "last_verify.json")
                             .read_text(encoding="utf-8"))
            # union semantics: mother is a superset, so handoff still differs
            # from the worktree pawn until the pawn pulls the mother version.
            self.assertIn("handoff.md", rep["differ_sample"])
            self.assertIn("AGENTS.md", rep["differ_sample"])      # still diverged

    def test_failsafe_unreadable_mother(self):
        with tempfile.TemporaryDirectory() as td:
            mother, work = build(Path(td))
            (mother / "AGENTS.md").unlink()
            r = run(mother, work, "wakeup", "opencode")
            self.assertEqual(r.returncode, 3)
            self.assertIn("FAILSAFE", r.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
