"""Unit tests for VRAM-Tiered Cinema Engine, 17n+5 Shot Contract & License Geo-Fence."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.engine.vram_tiered_cinema_engine import (  # noqa: E402
    align_h3_frames_17n_plus_5,
    audit_cinema_license_chain,
    build_ffmpeg_loudness_filter,
    select_cinema_compute_tier,
    validate_shot_contract,
)


class TestVramTieredCinemaEngine(unittest.TestCase):
    def test01_h3_17n_plus_5_alignment(self) -> None:
        f = align_h3_frames_17n_plus_5(4.0, fps=24)  # raw 96 -> next 17n+5 is 107 (17*6+5)
        self.assertEqual((f - 5) % 17, 0)
        self.assertGreaterEqual(f, 96)
        with self.assertRaises(ValueError):
            align_h3_frames_17n_plus_5(15.0)

    def test02_vram_tier_routing(self) -> None:
        self.assertEqual(select_cinema_compute_tier(32, 64)["tier"], "LOCAL_32G_FULL")
        self.assertEqual(select_cinema_compute_tier(16, 32)["tier"], "LOCAL_16G_OFFLOAD")
        self.assertEqual(select_cinema_compute_tier(8, 32, has_colab_pro=True)["tier"], "COLAB_G4_HYBRID")
        self.assertEqual(select_cinema_compute_tier(64, 128)["tier"], "VRAM_FUSE_CLAMPED_50GB")

    def test03_shot_contract_catches_contradictions_and_mumbling(self) -> None:
        good = [
            {"shot": "A1", "camera": "CAM_1", "duration_sec": 4.0, "frames": 107, "motion": "static", "delivered": "static", "prompt": "locked tripod medium shot", "has_dialogue": False, "silent_guide_audio": True},
            {"shot": "C3", "camera": "CAM_1", "duration_sec": 3.5, "frames": 90, "motion": "static", "delivered": "static", "prompt": "locked tripod", "has_dialogue": True},
        ]
        res_ok = validate_shot_contract(good)
        self.assertTrue(res_ok["passed"])
        self.assertEqual(res_ok["distinct_camera_setups"], 1)

        bad = [
            {"shot": "B1", "camera": "CAM_2", "duration_sec": 14.0, "frames": 100, "motion": "static", "delivered": "push", "prompt": "slow push in", "has_dialogue": False, "silent_guide_audio": False},
        ]
        res_bad = validate_shot_contract(bad)
        self.assertFalse(res_bad["passed"])
        self.assertEqual(len(res_bad["errors"]), 5)

    def test04_license_geo_fence_and_alimiter(self) -> None:
        bad = audit_cinema_license_chain(["minimax_h3", "qwen_image_2_1"], commercial=True, target_regions=["US"])
        self.assertFalse(bad["approved"])
        self.assertEqual(len(bad["blockers"]), 2)

        ok = audit_cinema_license_chain(["voxcpm2", "breezyvoice"], commercial=True, target_regions=["TW", "US"])
        self.assertTrue(ok["approved"])
        self.assertIn("alimiter=limit=0.89:level=false", build_ffmpeg_loudness_filter(-2.5))


if __name__ == "__main__":
    unittest.main(verbosity=2)
