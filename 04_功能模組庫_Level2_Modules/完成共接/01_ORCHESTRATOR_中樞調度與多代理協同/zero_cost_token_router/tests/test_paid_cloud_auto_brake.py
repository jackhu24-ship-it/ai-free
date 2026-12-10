"""Rule 277 tests: Commander-Only Paid Cloud Ignition/Halt, 1-Turn Lease & Auto-Brake."""
from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

ZCR_ROOT = Path(__file__).resolve().parent.parent
if str(ZCR_ROOT) not in sys.path:
    sys.path.insert(0, str(ZCR_ROOT))

from src.engine.cascade_dispatcher import ZeroCostCascadeDispatcher  # noqa: E402

_tbr_path = ZCR_ROOT.parent / "agent_fullstack_nexus" / "src" / "orchestrator" / "token_brain_router.py"
_spec = importlib.util.spec_from_file_location("token_brain_router_mod", str(_tbr_path))
_mod = importlib.util.module_from_spec(_spec)
sys.modules["token_brain_router_mod"] = _mod
assert _spec and _spec.loader
_spec.loader.exec_module(_mod)
TokenBrainRouter = _mod.TokenBrainRouter


class TestRule277CommanderPaidCloudControl(unittest.TestCase):
    def test01_default_locked_until_commander_unlocks_and_instant_halt(self) -> None:
        r = TokenBrainRouter(max_consecutive_cloud_turns=2)
        # Default OFF: even heavy non-confidential task MUST stay local until Commander orders!
        d0 = r.route_task(8000, 0.95, 12.0, contains_confidential_data=False, lock_session=False)
        self.assertEqual(d0.target_brain, "LOCAL_OLLAMA")
        self.assertEqual(d0.reason, "PAID_CLOUD_LOCKED_AWAITING_COMMANDER_ORDER")

        # Commander unlocks -> 1-Turn Lease granted (never sticky-locked!)
        r.enable_paid_cloud_by_commander()
        d1 = r.route_task(8000, 0.95, 12.0, contains_confidential_data=False, lock_session=True)
        self.assertEqual(d1.target_brain, "CLOUD_SYSTEM2")
        self.assertFalse(d1.session_locked)

        # Commander halts -> immediately stops Paid Cloud!
        r.halt_paid_cloud_by_commander()
        d2 = r.route_task(8000, 0.95, 12.0, contains_confidential_data=False, lock_session=False)
        self.assertEqual(d2.target_brain, "LOCAL_OLLAMA")

    def test02_auto_brake_snaps_back_after_2_consecutive_cloud_turns(self) -> None:
        r = TokenBrainRouter(max_consecutive_cloud_turns=2)
        r.enable_paid_cloud_by_commander()
        d1 = r.route_task(8000, 0.90, 12.0, contains_confidential_data=False)
        d2 = r.route_task(8000, 0.90, 12.0, contains_confidential_data=False)
        d3 = r.route_task(8000, 0.90, 12.0, contains_confidential_data=False)
        self.assertEqual(d1.target_brain, "CLOUD_SYSTEM2")
        self.assertEqual(d2.target_brain, "CLOUD_SYSTEM2")
        self.assertEqual(d3.target_brain, "LOCAL_OLLAMA")
        self.assertIn("PAID_CLOUD_AUTO_BRAKE_SNAPBACK", d3.reason)

    def test03_cascade_dispatcher_auto_brake_and_zero_cost_reset(self) -> None:
        d = ZeroCostCascadeDispatcher(max_consecutive_paid_turns=2)
        r1 = d.route_task("sig_a", 6000, 0.95, 10.0, 2, paid_vault_unlocked=True, paid_ttl_remaining_sec=1800)
        r2 = d.route_task("sig_b", 6000, 0.95, 10.0, 2, paid_vault_unlocked=True, paid_ttl_remaining_sec=1800)
        r3 = d.route_task("sig_c", 6000, 0.95, 10.0, 2, paid_vault_unlocked=True, paid_ttl_remaining_sec=1800)
        self.assertEqual(r1["selected_tier"], "TIER3_PAID_CLOUD_CONTROLLED")
        self.assertEqual(r2["selected_tier"], "TIER3_PAID_CLOUD_CONTROLLED")
        self.assertEqual(r3["selected_tier"], "TIER3_AUTO_BRAKE_SNAPBACK")
        self.assertEqual(r3["cost_usd"], 0.0)
        self.assertTrue(r3["requires_hitl_hold"])

    def test04_commander_rest_autopilot_trigger_and_revoke(self) -> None:
        r = TokenBrainRouter(max_consecutive_cloud_turns=2)
        # Before saying "Commander Resting": Paid Cloud stays locked
        self.assertEqual(r.route_task(9000, 0.95, 10.0, contains_confidential_data=False).target_brain, "LOCAL_OLLAMA")

        # Trigger "Commander Resting" -> guarded autopilot ON
        st = r.enter_commander_rest_autopilot()
        self.assertEqual(st["mode"], "COMMANDER_RESTING_AUTO")
        d1 = r.route_task(9000, 0.95, 10.0, contains_confidential_data=False)
        self.assertEqual(d1.target_brain, "CLOUD_SYSTEM2")
        self.assertFalse(d1.session_locked)

        # Trigger "Commander Back" -> immediately revokes autopilot & re-locks Paid Cloud
        st2 = r.exit_commander_rest_autopilot()
        self.assertEqual(st2["mode"], "COMMANDER_ACTIVE_MANUAL_CONTROL")
        d2 = r.route_task(9000, 0.95, 10.0, contains_confidential_data=False)
        self.assertEqual(d2.target_brain, "LOCAL_OLLAMA")


if __name__ == "__main__":
    unittest.main(verbosity=2)
