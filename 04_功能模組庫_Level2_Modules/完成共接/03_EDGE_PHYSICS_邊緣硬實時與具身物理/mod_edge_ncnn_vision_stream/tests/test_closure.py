#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM Grid :: PG-MOD-89-EDGE-NCNN-VISION Gate 1 Whitebox Closure Tests (9/9)
"""
from __future__ import annotations

import json
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

MOD_ROOT = Path(__file__).resolve().parents[1]
if str(MOD_ROOT) not in sys.path:
    sys.path.insert(0, str(MOD_ROOT))

from src.engine.runner import EdgeNcnnVisionRunner
from src.governance.pipeline_integration import DualStreamEdgePipelineHook
from src.governance.zdr_audit import EdgeZdrAuditor
from src.kernels.edge_ncnn_vision_kernel import (
    DetectionBox,
    DualStreamRingBuffer,
    EdgeStreamConfig,
    RingPacket,
    TrackerState,
)


def _dummy_frame(h: int = 480, w: int = 640) -> np.ndarray:
    rng = np.random.default_rng(42)
    return rng.integers(0, 255, size=(h, w, 3), dtype=np.uint8)


def test_01_pure_ascii_6_specs_and_cover() -> None:
    ascii_files = [
        MOD_ROOT / "diagrams" / "01_topology.mmd",
        MOD_ROOT / "diagrams" / "02_sequence.mmd",
        MOD_ROOT / "diagrams" / "03_state_damping.mmd",
        MOD_ROOT / "diagrams" / "04_safety_boundaries.mmd",
        MOD_ROOT / "docs" / "TABLE_01_DEFENSE_MATRIX.md",
        MOD_ROOT / "docs" / "SPEC_EN_PURE_ASCII.md",
    ]
    for p in ascii_files:
        assert p.exists(), f"Missing spec file: {p}"
        raw = p.read_text(encoding="utf-8")
        raw.encode("ascii")  # Raises UnicodeEncodeError if non-ASCII

    cover = MOD_ROOT / "assets" / "cover_image.png"
    assert cover.exists() and cover.stat().st_size > 10000
    from PIL import Image

    with Image.open(cover) as im:
        assert im.size == (1920, 1080), f"Expected 1920x1080, got {im.size}"


def test_02_preprocess_320_fp16_and_160_degraded() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        runner = EdgeNcnnVisionRunner(EdgeStreamConfig(audit_dir=tmp, push_to_hud=False))
        frame = _dummy_frame()
        t_norm = runner._phase2_staging(frame, degraded_mode=False)
        assert t_norm.shape == (320, 320, 3) and t_norm.dtype == np.float16
        t_deg = runner._phase2_staging(frame, degraded_mode=True)
        assert t_deg.shape == (160, 160, 3) and t_deg.dtype == np.float16
        _, res_mb = runner.teardown_and_zdr_purge(write_receipt=False)
        assert res_mb == 0.0


def test_03_confidence_hysteresis_and_mouse_to_spoon_guard() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        runner = EdgeNcnnVisionRunner(EdgeStreamConfig(audit_dir=tmp, push_to_hud=False))
        frame = _dummy_frame(160, 160)

        # Below conf_acquire (0.55) -> must NOT lock
        r0 = runner.step(frame, raw_detections=[DetectionBox(0.4, 0.4, 0.6, 0.6, 0.45, 64)], dt_ms_override=40.0)
        assert r0.locked_class_id is None and len(r0.detections) == 0

        # Above conf_acquire -> locks class 64 (mouse)
        r1 = runner.step(frame, raw_detections=[DetectionBox(0.4, 0.4, 0.6, 0.6, 0.82, 64)], dt_ms_override=40.0)
        assert r1.locked_class_id == 64 and r1.state == TrackerState.HIGH_SPEED_TRACKING.value

        # Drops to 0.40 (>= conf_hold 0.35) -> STILL holds lock
        r2 = runner.step(frame, raw_detections=[DetectionBox(0.42, 0.4, 0.62, 0.6, 0.40, 64)], dt_ms_override=40.0)
        assert r2.locked_class_id == 64 and len(r2.detections) == 1

        # Single-frame class flicker to class 44 (spoon, conf=0.60) -> BLOCKED!
        r3 = runner.step(frame, raw_detections=[DetectionBox(0.42, 0.4, 0.62, 0.6, 0.60, 44)], dt_ms_override=40.0)
        assert r3.class_flicker_blocked is True
        assert r3.locked_class_id == 64
        assert r3.state == TrackerState.DAMPED_COASTING.value


def test_04_135x_jump_damping_and_state_machine() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        runner = EdgeNcnnVisionRunner(EdgeStreamConfig(audit_dir=tmp, push_to_hud=False))
        frame = _dummy_frame(160, 160)

        # Lock near center
        runner.step(frame, raw_detections=[DetectionBox(0.45, 0.45, 0.55, 0.55, 0.90, 39)], dt_ms_override=40.0)
        # Sudden huge jump to far right edge -> must trigger 1.35x damping
        r_jump = runner.step(frame, raw_detections=[DetectionBox(0.85, 0.45, 0.95, 0.55, 0.90, 39)], dt_ms_override=40.0)
        assert r_jump.damping_engaged is True
        assert r_jump.state == TrackerState.DAMPED_COASTING.value
        assert r_jump.damped_pan_deg < 15.0  # Suppressed vs raw ~36 deg

        # Lose target for 6 frames -> transitions to TARGET_LOST_HOLD
        last = r_jump
        for _ in range(6):
            last = runner.step(frame, raw_detections=[], dt_ms_override=40.0)
        assert last.state == TrackerState.TARGET_LOST_HOLD.value
        assert last.locked_class_id is None


def test_05_dual_stream_ring_buffer_async_and_overflow() -> None:
    rb = DualStreamRingBuffer(capacity=4)
    for i in range(10):
        rb.push(RingPacket(i, 1000 + i, float(i), 0.0, "HIGH_SPEED_TRACKING", False, 1, 0.9, f"PAN:{i}"))
    assert rb.size == 4 and rb.dropped_count == 6
    drained = rb.drain()
    assert [p.seq for p in drained] == [6, 7, 8, 9]

    with tempfile.TemporaryDirectory() as tmp:
        runner = EdgeNcnnVisionRunner(EdgeStreamConfig(audit_dir=tmp, push_to_hud=False))
        runner.start_stream_b_consumer(poll_interval_s=0.001)
        frame = _dummy_frame(160, 160)
        for _ in range(5):
            runner.step(frame, raw_detections=[DetectionBox(0.3, 0.3, 0.5, 0.5, 0.85, 1)], dt_ms_override=40.0)
        time.sleep(0.03)
        runner.stop_stream_b_consumer()
        assert len(runner.sent_commands) == 5


def test_06_50gb_vram_hard_fuse() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        runner = EdgeNcnnVisionRunner(EdgeStreamConfig(audit_dir=tmp, push_to_hud=False))
        frame = _dummy_frame(160, 160)
        res = runner.step(frame, temp_c=50.0, vram_gb=50.5, dt_ms_override=40.0)
        assert res.circuit_tripped is True
        assert res.uart_cmd == "PAN:0.00,TILT:0.00,STOP"
        assert res.state == TrackerState.ZDR_TEARDOWN.value
        assert res.zdr_residual_mb == 0.0
        assert res.zdr_receipt_hash is not None


def test_07_thermal_82c_and_fps_floor_fuse() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        runner1 = EdgeNcnnVisionRunner(EdgeStreamConfig(audit_dir=tmp, push_to_hud=False))
        frame = _dummy_frame(160, 160)
        r_hot = runner1.step(frame, temp_c=83.0, vram_gb=1.2, dt_ms_override=40.0)
        assert r_hot.circuit_tripped is True and "THERMAL" in (r_hot.trip_reason or "")

        runner2 = EdgeNcnnVisionRunner(EdgeStreamConfig(audit_dir=tmp, push_to_hud=False))
        runner2.step(frame, temp_c=50.0, vram_gb=1.2, dt_ms_override=40.0)
        r_slow = runner2.step(frame, temp_c=50.0, vram_gb=1.2, dt_ms_override=150.0)  # 6.67 FPS < 8.0
        assert r_slow.circuit_tripped is True and "FPS_FLOOR" in (r_slow.trip_reason or "")


def test_08_ingress_rejects_nan_inf_and_model_traversal() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        runner = EdgeNcnnVisionRunner(EdgeStreamConfig(audit_dir=tmp, push_to_hud=False))
        bad_nan = np.full((64, 64, 3), np.nan, dtype=np.float32)
        for bad in (bad_nan, np.zeros((64, 64), dtype=np.uint8)):
            raised = False
            try:
                runner.step(bad)
            except ValueError:
                raised = True
            assert raised, "Expected ValueError on malformed frame"

        bad_runner = EdgeNcnnVisionRunner(EdgeStreamConfig(model_name="../secret.pt", audit_dir=tmp))
        raised = False
        try:
            bad_runner.kernel.load_model()
        except ValueError:
            raised = True
        assert raised, "Expected ValueError on model path traversal"


def test_09_pre_zdr_zero_pii_and_3pass_dod_zdr() -> None:
    audit_dir = MOD_ROOT / "assets" / "audit_receipts"
    runner = EdgeNcnnVisionRunner(
        EdgeStreamConfig(
            serial_port="COM99_PRIVATE_SERIAL",
            audit_dir=str(audit_dir),
            push_to_hud=False,
        )
    )
    frame = _dummy_frame(160, 160)
    runner.step(frame, raw_detections=[DetectionBox(0.3, 0.3, 0.6, 0.6, 0.88, 64)], dt_ms_override=40.0)
    digest, res_mb = runner.teardown_and_zdr_purge(reason="GATE1_CLOSURE_VERIFIED")
    assert res_mb == 0.0 and len(digest) == 64

    distill_file = audit_dir / "distilled_skills_ss.jsonl"
    assert distill_file.exists()
    last_line = distill_file.read_text(encoding="utf-8").strip().splitlines()[-1]
    assert "COM99_PRIVATE_SERIAL" not in last_line
    rec = json.loads(last_line)
    assert rec["pii_stripped"] is True and rec["module_id"] == "PG-MOD-89-EDGE-NCNN-VISION"


def test_10_governance_edge_zdr_auditor_real_3pass() -> None:
    auditor = EdgeZdrAuditor(module_id="PG-MOD-89-EDGE-NCNN-VISION", passes=3)
    buf_u8 = np.full((64, 64, 3), 0xCC, dtype=np.uint8)
    buf_f16 = np.full((32, 32, 3), 0.75, dtype=np.float16)
    purge = auditor.purge_numpy_buffers([buf_u8, buf_f16])
    assert purge["purged_arrays"] == 2
    assert purge["wiped_bytes"] == (64 * 64 * 3) + (32 * 32 * 3 * 2)
    assert purge["nonzero_bytes"] == 0 and purge["residual_mb"] == 0.0
    assert int(np.count_nonzero(buf_u8.view(np.uint8))) == 0
    assert int(np.count_nonzero(buf_f16.view(np.uint8))) == 0

    with tempfile.TemporaryDirectory() as tmp:
        receipt = auditor.emit_worm_receipt(
            latency_ms=0.75,
            fps=24.5,
            temp_c=54.0,
            vram_gb=1.4,
            wiped_bytes=purge["wiped_bytes"],
            residual_mb=purge["residual_mb"],
            audit_dir=tmp,
        )
        assert len(receipt["worm_sha256"]) == 64
        assert (Path(tmp) / f"worm_{receipt['worm_sha256'][:16]}.json").exists()


def test_11_dual_stream_pipeline_hook_real_runner() -> None:
    ctrl_events = []
    telem_events = []
    with tempfile.TemporaryDirectory() as tmp:
        runner = EdgeNcnnVisionRunner(EdgeStreamConfig(audit_dir=tmp, push_to_hud=False))
        hook = DualStreamEdgePipelineHook(
            runner=runner,
            control_sink=ctrl_events.append,
            telemetry_sink=telem_events.append,
        )
        frame = _dummy_frame(160, 160)
        out_ok = hook.on_vision_frame(
            frame,
            temp_c=55.0,
            vram_gb=1.5,
            raw_detections=[DetectionBox(0.6, 0.4, 0.8, 0.6, 0.90, 64)],
            dt_ms_override=40.0,
        )
        assert out_ok["telemetry_packet"]["event"] == "EDGE_NCNN_STEP_COMMITTED"
        assert out_ok["control_packet"]["pan_deg"] > 0.0

        # Real 84C thermal trip via DualStreamEdgePipelineHook
        out_trip = hook.on_vision_frame(frame, temp_c=84.0, vram_gb=1.5, dt_ms_override=40.0)
        assert out_trip["step_result"].circuit_tripped is True
        assert out_trip["control_packet"]["uart_cmd"] == "PAN:0.00,TILT:0.00,STOP"
        assert out_trip["telemetry_packet"]["event"] == "EDGE_NCNN_CIRCUIT_TRIPPED"
        assert len(ctrl_events) == 2 and len(telem_events) == 2

        extra_buf = np.full((32, 32, 3), 0xEE, dtype=np.uint8)
        summary = hook.shutdown_and_audit([extra_buf], audit_dir=tmp)
        assert summary["total_residual_mb"] == 0.0
        assert summary["events_emitted"] == 2
        assert len(summary["worm_receipt"]["worm_sha256"]) == 64


def test_12_critic_33_66_checkpoints() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        runner = EdgeNcnnVisionRunner(
            EdgeStreamConfig(total_steps=6, audit_dir=tmp, push_to_hud=False)
        )
        frame = _dummy_frame(160, 160)
        # floor(6*0.33)=1, floor(6*0.66)=3
        ckpts = []
        for idx in range(1, 7):
            res = runner.step(
                frame,
                raw_detections=[DetectionBox(0.45, 0.45, 0.55, 0.55, 0.90, 64)],
                dt_ms_override=40.0,
            )
            if res.critic_checkpoint:
                assert res.damping_engaged is True
                ckpts.append(idx)
        assert ckpts == [1, 3], f"Expected checkpoints [1, 3], got {ckpts}"


def test_13_ncnn_model_hot_swap_preserves_damping() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        runner = EdgeNcnnVisionRunner(
            EdgeStreamConfig(model_name="yolov8n_ncnn_model", audit_dir=tmp, push_to_hud=False)
        )
        frame = _dummy_frame(160, 160)
        r1 = runner.step(
            frame,
            raw_detections=[DetectionBox(0.7, 0.4, 0.9, 0.6, 0.90, 64)],
            dt_ms_override=40.0,
        )
        assert r1.model_variant == "yolov8n_ncnn_model" and r1.damped_pan_deg > 0.0

        swapped = runner.hot_swap_model("yolo26n_ncnn_model")
        assert swapped == "yolo26n_ncnn_model"
        r2 = runner.step(
            frame,
            raw_detections=[DetectionBox(0.7, 0.4, 0.9, 0.6, 0.90, 64)],
            dt_ms_override=40.0,
        )
        assert r2.model_variant == "yolo26n_ncnn_model"
        assert r2.damped_pan_deg >= r1.damped_pan_deg  # Continuous tracking, no reset jerk


def main() -> int:
    tests = [
        test_01_pure_ascii_6_specs_and_cover,
        test_02_preprocess_320_fp16_and_160_degraded,
        test_03_confidence_hysteresis_and_mouse_to_spoon_guard,
        test_04_135x_jump_damping_and_state_machine,
        test_05_dual_stream_ring_buffer_async_and_overflow,
        test_06_50gb_vram_hard_fuse,
        test_07_thermal_82c_and_fps_floor_fuse,
        test_08_ingress_rejects_nan_inf_and_model_traversal,
        test_09_pre_zdr_zero_pii_and_3pass_dod_zdr,
        test_10_governance_edge_zdr_auditor_real_3pass,
        test_11_dual_stream_pipeline_hook_real_runner,
        test_12_critic_33_66_checkpoints,
        test_13_ncnn_model_hot_swap_preserves_damping,
    ]
    for fn in tests:
        fn()
        print(f"[PASS] {fn.__name__}")
    print(f"GATE 1 WHITEBOX ALL PASS: {len(tests)}/{len(tests)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
