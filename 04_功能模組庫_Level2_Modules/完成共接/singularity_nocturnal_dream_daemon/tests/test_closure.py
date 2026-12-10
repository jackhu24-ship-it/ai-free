import json
import tempfile
import unittest
from pathlib import Path
from src.runner import NocturnalDreamDaemonRunner
from src.kernels.dream_sparring_kernel import DreamVRAMAbortError


class TestGate1Closure(unittest.TestCase):
    def test_dream_distill_and_pii_strip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            skills_file = p / "distilled_skills.jsonl"
            daemon = NocturnalDreamDaemonRunner(p / "scratch", skills_file)
            scenarios = [
                {"fault_signature": "REGISTER_DRIFT_SPIKE", "perturbation_magnitude": 0.95, "client_name": "SECRET_CORP", "api_key": "sk-123"}
            ]
            out = daemon.run_dream_cycle("DREAM-01", current_vram_gb=8.2, user_idle_sec=600.0, scenarios=scenarios, audit_dir=p / "audit")
            self.assertEqual(out["status"], "DREAM_SEALED")
            self.assertEqual(out["distilled_count"], 1)
            self.assertEqual(out["zdr_residual_mb"], 0.00)

            saved = json.loads(skills_file.read_text(encoding="utf-8").strip())
            self.assertEqual(saved["fault_signature"], "REGISTER_DRIFT_SPIKE")
            self.assertNotIn("client_name", saved)
            self.assertNotIn("api_key", saved)

    def test_busy_yield_and_50gb_trip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            daemon = NocturnalDreamDaemonRunner(p / "scratch", p / "skills.jsonl")
            deferred = daemon.run_dream_cycle("DREAM-BUSY", current_vram_gb=24.0, user_idle_sec=900.0, scenarios=[], audit_dir=p / "audit")
            self.assertEqual(deferred["status"], "DEFERRED_VRAM_BUSY")
            with self.assertRaises(DreamVRAMAbortError):
                daemon.run_dream_cycle("DREAM-TRIP", current_vram_gb=50.5, user_idle_sec=900.0, scenarios=[], audit_dir=p / "audit")


if __name__ == "__main__":
    unittest.main(verbosity=2)
