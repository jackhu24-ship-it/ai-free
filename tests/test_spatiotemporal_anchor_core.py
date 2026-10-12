"""
Unit Tests for SpatiotemporalAnchor4D and TerminalSafePayloadInjector
Covers:
- SpatiotemporalAnchor4DCore (SO(3) Gram-Schmidt projection, Geodesic angle, EMA damping)
- TerminalSafePayloadInjector (AST validation, PowerShell escape stripping, Hex/Base64 injection)
"""

import base64
import binascii
import math
import tempfile
from typing import Any, Dict

from scripts.terminal_safe_payload_injector import TerminalSafePayloadInjector
from src.models.spatiotemporal_anchor import SpatiotemporalAnchor4DCore


def test_spatiotemporal_anchor_core_smooth():
    """Task 1: Smooth camera trajectory passes without damping."""
    anchor = SpatiotemporalAnchor4DCore(
        damping_factor=1.35, max_curvature_threshold=0.08, ema_alpha=0.3, max_fallback_frames=5
    )

    points = [[0.0, 0.0, 0.0], [1.0, 1.0, 1.0]]
    # Identity rotation R1 and R2 slightly rotated
    angle = 0.02
    ca, sa = math.cos(angle), math.sin(angle)
    prev_R = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
    curr_R = [[ca, -sa, 0.0], [sa, ca, 0.0], [0.0, 0.0, 1.0]]

    metrics = anchor.process_step(points, curr_R, [0.0, 0.0, 0.0], prev_R=prev_R)
    assert not metrics["is_damped"]
    assert not metrics["is_fallback"]
    assert metrics["damping_applied"] == 1.0
    assert metrics["raw_curvature"] < 0.08
    assert metrics["det_error_max"] < 1e-4


def test_spatiotemporal_anchor_core_ema_damping():
    """Task 2: Turbulent camera jitter triggers 1.35x damping via EMA."""
    anchor = SpatiotemporalAnchor4DCore(
        damping_factor=1.35, max_curvature_threshold=0.08, ema_alpha=0.3, max_fallback_frames=5
    )

    points = [[0.0, 0.0, 0.0]]
    prev_R = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
    # Rotate by 0.15 rad (exceeds 0.08 threshold but <= 0.20)
    angle = 0.15
    ca, sa = math.cos(angle), math.sin(angle)
    turbulent_R = [[ca, -sa, 0.0], [sa, ca, 0.0], [0.0, 0.0, 1.0]]

    # Warm up EMA with repeated 0.15 angles
    for _ in range(5):
        metrics = anchor.process_step(points, turbulent_R, [1.0, 2.0, 3.0], prev_R=prev_R)

    assert metrics["is_damped"] is True
    assert metrics["damping_applied"] == 1.35
    assert metrics["ema_residual"] > 0.08


def test_spatiotemporal_anchor_core_fallback_counter():
    """Task 3: Consecutive extreme divergence triggers needs_reinit flag."""
    anchor = SpatiotemporalAnchor4DCore(
        damping_factor=1.35, max_curvature_threshold=0.08, ema_alpha=0.5, max_fallback_frames=5
    )

    points = [[0.0, 0.0, 0.0]]
    prev_R = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
    # Extreme rotation 0.8 rad (> 0.20 threshold)
    angle = 0.8
    ca, sa = math.cos(angle), math.sin(angle)
    extreme_R = [[ca, -sa, 0.0], [sa, ca, 0.0], [0.0, 0.0, 1.0]]

    # Run for 6 consecutive frames
    last_metrics: Dict[str, Any] = {}
    for _ in range(6):
        last_metrics = anchor.process_step(points, extreme_R, [0.0, 0.0, 0.0], prev_R=prev_R)

    assert last_metrics["is_fallback"] is True
    assert last_metrics["fallback_counter"] >= 5
    assert last_metrics["needs_reinit"] is True


def test_spatiotemporal_anchor_core_so3_projection():
    """Test SO(3) SVD/Gram-Schmidt projection on drifted matrix."""
    anchor = SpatiotemporalAnchor4DCore()
    # Matrix with non-orthogonal drift
    drifted_R = [[1.05, 0.02, 0.01], [-0.03, 0.98, 0.04], [0.02, -0.05, 1.02]]
    R_clean, drift_err = anchor.verify_and_project_so3_matrix(drifted_R)
    assert drift_err < 1e-4
    # Check that determinant is now 1.0
    det = (
        R_clean[0][0] * (R_clean[1][1] * R_clean[2][2] - R_clean[1][2] * R_clean[2][1])
        - R_clean[0][1] * (R_clean[1][0] * R_clean[2][2] - R_clean[1][2] * R_clean[2][0])
        + R_clean[0][2] * (R_clean[1][0] * R_clean[2][1] - R_clean[1][1] * R_clean[2][0])
    )
    assert abs(det - 1.0) < 1e-4


def test_terminal_safe_payload_injector():
    """Tests payload injector AST validation and Base64/Hex writing."""
    with tempfile.TemporaryDirectory() as tmpdir:
        injector = TerminalSafePayloadInjector(target_base_dir=tmpdir)

        # 1. AST Validation Failure on invalid Python code
        bad_code = "def broken_func(: return 42"
        res_bad = injector.write_payload_direct("bad.py", bad_code, validate_ast=True)
        assert res_bad["success"] is False
        assert "AST Validation Failed" in res_bad["reason"]

        # 2. PowerShell escape sanitization and valid writing
        code_with_ps_escapes = 'code = "hello " + "\\x27world\\x27"\nprint(code)\n'
        res_good = injector.write_payload_direct(
            "clean.py", code_with_ps_escapes, validate_ast=True
        )
        assert res_good["success"] is True, res_good.get("reason")
        written_content = open(res_good["path"], "r", encoding="utf-8").read()
        assert "\\x27" not in written_content
        assert "'world'" in written_content

        # 3. Base64 payload injection
        test_script = "print('PHANToM Grid Ready')\n"
        b64_data = base64.b64encode(test_script.encode("utf-8")).decode("ascii")
        res_b64 = injector.write_payload_base64("b64_test.py", b64_data)
        assert res_b64["success"] is True
        assert open(res_b64["path"], "r", encoding="utf-8").read() == test_script

        # 4. Hex stream injection
        hex_data = binascii.hexlify(test_script.encode("utf-8")).decode("ascii")
        res_hex = injector.write_payload_hex("hex_test.py", hex_data)
        assert res_hex["success"] is True
        assert open(res_hex["path"], "r", encoding="utf-8").read() == test_script
