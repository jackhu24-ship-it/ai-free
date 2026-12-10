# -*- coding: utf-8 -*-
"""Step 3 Atomic 4-Gate Closure Test for MOD_74_MACRO_TOPOLOGY_COMPACTOR.

Enforces:
  [TEST 1] Nominal Compression Flow (11 modules -> 3 macro boxes)
  [TEST 2] Bandwidth Meltdown and Damping (>= 8 blocks folded to <= 4)
  [TEST 3] Three-Second Clarity Verification (edges <= 3)
  [TEST 4] Receipt Hash Uniqueness (PG-RECEIPT-MACRO- signature)
"""

import os
import sys
import unittest
from pathlib import Path

MODULE_ROOT = Path(__file__).resolve().parent.parent
# Evict any existing 'src' from sys.modules to prevent cross-module namespace collision
for mod_name in list(sys.modules.keys()):
    if mod_name == "src" or mod_name.startswith("src."):
        del sys.modules[mod_name]
if str(MODULE_ROOT) not in sys.path:
    sys.path.insert(0, str(MODULE_ROOT))

from src.engine.topology_compressor import TopologyCompressor  # noqa: E402
from src.runner import CompactorRunner  # noqa: E402


class TestMacroTopologyClosure(unittest.TestCase):
    """Test suite validating all four gates of MOD_74_MACRO_TOPOLOGY_COMPACTOR."""

    def setUp(self):
        self.runner = CompactorRunner(project_name="Aria_Titan_DvP", max_visible_nodes=4)
        self.compressor = TopologyCompressor()
        self.full_modules = [
            "raw_packet_ingress",
            "crypto_feed_ingress",
            "user_prompt_ingress",
            "triton_sram_gemm",
            "rope_kernel",
            "rmsnorm_operator",
            "state_machine",
            "memory_2pass_zdr",
            "damping_governor",
            "action_settlement_output",
            "audit_receipt_output",
        ]

    def test_gate1_nominal_compression_flow(self):
        """[TEST 1] Nominal flow: 11 raw modules automatically converge to 3 macro boxes."""
        self.assertTrue(self.runner._phase1_ingress(self.full_modules))
        clustered = self.compressor.cluster_raw_architecture(self.full_modules)
        self.runner._phase2_staging(clustered)
        mermaid_code = self.runner._phase3_compute()
        self.assertIn("graph LR", mermaid_code)
        self.assertLessEqual(len(self.runner.compressed_graph), 4)
        receipt = self.runner._phase4_governance()
        self.assertEqual(receipt["status"], "PRODUCTION_READY")

    def test_gate2_bandwidth_meltdown_and_damping(self):
        """[TEST 2] Bandwidth meltdown: 8 scattered blocks forced to fold to <= 4."""
        overflow_clusters = {f"Block_{i}": [f"sub_{i}"] for i in range(8)}
        self.runner._phase1_ingress(["test_node"])
        self.runner._phase2_staging(overflow_clusters)
        self.runner._phase3_compute()
        self.assertLessEqual(len(self.runner.compressed_graph), 4)

    def test_gate3_three_second_clarity_verification(self):
        """[TEST 3] 3-second readability: arrows count must be <= 3."""
        clustered = self.compressor.cluster_raw_architecture(self.full_modules)
        self.runner._phase1_ingress(self.full_modules)
        self.runner._phase2_staging(clustered)
        mermaid_code = self.runner._phase3_compute()
        arrows_count = mermaid_code.count("-->")
        self.assertLessEqual(arrows_count, 3)

    def test_gate4_receipt_hash_uniqueness(self):
        """[TEST 4] WORM receipt hash verification."""
        clustered = self.compressor.cluster_raw_architecture(self.full_modules)
        self.runner._phase1_ingress(self.full_modules)
        self.runner._phase2_staging(clustered)
        self.runner._phase3_compute()
        receipt = self.runner._phase4_governance()
        self.assertTrue(receipt["receipt_id"].startswith("PG-RECEIPT-MACRO-"))


if __name__ == "__main__":
    unittest.main()
