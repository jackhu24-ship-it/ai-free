import os
import sys
import json

base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, base_dir)

from src.runner import VideoPipelineRunner, DAMPING_FACTOR
from src.engine.theme_director import ThemeDirector
from src.engine.overlay_renderer import OverlayRenderer, DualTemplateLayout
from src.engine.storyboard_gen import StoryboardGenerator, SceneSpec

def test_all_gates():
    # 1. Verify ASCII filenames in docs & diagrams
    for folder in ["docs", "diagrams"]:
        folder_path = os.path.join(base_dir, folder)
        for fname in os.listdir(folder_path):
            assert fname.isascii(), f"Non-ASCII filename detected: {fname}"

    # 2. Verify Damping Factor
    assert DAMPING_FACTOR == 1.35, "Damping factor mismatch"

    # 3. Verify All 4 Skeleton Palettes & Hex Integrity
    palette_file = os.path.join(base_dir, "assets", "color_palette.json")
    with open(palette_file, "r", encoding="utf-8") as f:
        palette_cfg = json.load(f)
    director = ThemeDirector(palette_cfg)
    for skin_id in ["SKIN_ALGO_CYAN", "SKIN_SPATIAL_EMERALD", "SKIN_SECURITY_CRIMSON", "SKIN_KEYNOTE_AMBER"]:
        assert director.validate_hex_tokens(skin_id), f"Hex validation failed for {skin_id}"

    # 4. Verify VRAM Meltdown Guard
    runner = VideoPipelineRunner(palette_path=palette_file)
    try:
        runner.run_lifecycle(simulated_vram_gb=51.0)
        assert False, "Failed to trigger 50GB VRAM meltdown guard"
    except MemoryError:
        pass

    # 5. Verify Track Routing & Normal Execution & ZDR Receipt
    receipt = runner.run_lifecycle(contest_track="security_chaos_redblue", simulated_vram_gb=18.2)
    assert receipt["bound_skeleton_palette"] == "SKIN_SECURITY_CRIMSON"
    assert receipt["zdr_wipe_status"] == "VERIFIED_0xAA_TO_0x00"
    assert receipt["zdr_residual_mb"] == 0.0
    receipt_path = os.path.join(base_dir, "assets", "audit_receipts", "latest_zdr_receipt.json")
    assert os.path.exists(receipt_path)

    # 6. Verify STD-VIDEO v4.0 & Visual Rejection Redlines (PITFALL-29, 30, 38)
    try:
        OverlayRenderer(DualTemplateLayout(left_column_ratio=0.65, right_column_ratio=0.35), palette_cfg).verify_visual_invariants()
        assert False, "Failed to enforce 55/45 split"
    except AssertionError:
        pass

    try:
        OverlayRenderer(DualTemplateLayout(inner_inset_px=4), palette_cfg).verify_visual_invariants()
        assert False, "Failed to catch PITFALL-29"
    except AssertionError:
        pass

    try:
        OverlayRenderer(DualTemplateLayout(banner_has_inner_box=True), palette_cfg).verify_visual_invariants()
        assert False, "Failed to catch PITFALL-30"
    except AssertionError:
        pass

    try:
        OverlayRenderer(DualTemplateLayout(active_card_title_px=24, active_card_body_px=26), palette_cfg).verify_visual_invariants()
        assert False, "Failed to catch PITFALL-38"
    except AssertionError:
        pass

    # 7. Verify TEMPLATE-01 Single-Line Subtitle Enforcement
    gen = StoryboardGenerator()
    try:
        gen.validate_scene(SceneSpec("S99", 0, 1000, "TEMPLATE-01-TERMINAL-LOGS", "SKIN_ALGO_CYAN", "TAG", "H1", "TITLE", ["OK"], "Line1\nLine2", "OK"))
        assert False, "Failed to catch multi-line subtitle in TEMPLATE-01"
    except ValueError:
        pass

    # 8. Verify Rule 281 Diorama AI Agent & 3D Accessibility Tree Physics Spec
    from src.engine.diorama_physics_spec import DioramaPhysicsSpec
    import yaml
    with open(os.path.join(base_dir, "assets", "theme_profiles.yaml"), "r", encoding="utf-8") as f:
        profiles = yaml.safe_load(f)
    assert "diorama_accessibility_agent" in profiles["tracks"], "Missing diorama_accessibility_agent track in theme_profiles.yaml"
    diorama_track = profiles["tracks"]["diorama_accessibility_agent"]
    assert diorama_track["physics_profile"]["damping_factor"] == 1.35
    assert diorama_track["physics_profile"]["max_angular_velocity_rad_s"] == 2.8

    # Verify PBR Materials & Kinematic Constraints
    assert DioramaPhysicsSpec.PBR_MATERIALS["cardboard_agent"].roughness == 0.78
    assert DioramaPhysicsSpec.PBR_MATERIALS["accessibility_ui"].transmission == 0.72
    assert DioramaPhysicsSpec.PBR_MATERIALS["trophy_and_stars"].metallic == 0.95
    assert len(DioramaPhysicsSpec.TIMELINE) == 10

    # Verify Kinematic Damping Trigger (> 2.8 rad/s and at 33% / 66%)
    res_normal = DioramaPhysicsSpec.validate_physics_constraints(angular_velocity=2.0, checkpoint_ratio=0.10)
    assert not res_normal["damping_active"]
    assert res_normal["damping_factor"] == 1.0

    res_overspeed = DioramaPhysicsSpec.validate_physics_constraints(angular_velocity=3.2, checkpoint_ratio=0.10)
    assert res_overspeed["damping_active"]
    assert res_overspeed["damping_factor"] == 1.35

    res_checkpoint = DioramaPhysicsSpec.validate_physics_constraints(angular_velocity=1.5, checkpoint_ratio=0.33)
    assert res_checkpoint["damping_active"]
    assert res_checkpoint["damping_factor"] == 1.35

    print("ALL_SKELETON_PALETTE_AND_STD_VIDEO_GATES_PASSED")

if __name__ == "__main__":
    test_all_gates()
