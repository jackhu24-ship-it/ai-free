import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.engine.global_wakeup_orchestrator import OmegaSupremeBootloader
from src.kernels.cns_four_laws_kernel import IronLawViolationError


class TestGate1Closure(unittest.TestCase):
    def test_crypto_tamper_auto_heal_and_four_laws(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            canonical = b"charter_id: PG-MOD-00-V2-OMEGA-BOOTLOADER\n"
            sealed_sha = hashlib.sha256(canonical).hexdigest()
            cfg = p / "global_cns_charter.yaml"
            cfg.write_bytes(b"TAMPERED_BY_ROGUE_SCRIPT")

            boot = OmegaSupremeBootloader(p / "mother", p / "sandbox", auto_spawn_daemons=False)
            rec = boot.execute_omega_wakeup(cfg, sealed_sha, canonical, p / "audit")
            self.assertTrue(rec["charter_integrity"]["tamper_detected"])
            self.assertEqual(cfg.read_bytes(), canonical)
            self.assertEqual(rec["zdr_residual_mb"], 0.00)

            with self.assertRaises(IronLawViolationError):
                boot.kernel.enforce_four_iron_laws({"is_local_mutation": True, "global_graph_built": False})


if __name__ == "__main__":
    unittest.main(verbosity=2)
