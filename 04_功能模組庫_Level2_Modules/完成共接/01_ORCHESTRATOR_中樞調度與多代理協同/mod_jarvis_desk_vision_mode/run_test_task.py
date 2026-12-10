from __future__ import annotations

import sys
from pathlib import Path

import torch

from module_kernel import (
    AdaptiveVRAMGuard,
    InvalidDeskIngressError,
    JarvisDeskVisionModeKernel,
    VRAMCircuitBreakerError,
)


def _make_desk_frame(seed: int = 42, high_energy: bool = True) -> torch.Tensor:
    gen = torch.Generator(device="cpu").manual_seed(seed)
    frame = torch.rand((1, 3, 480, 640), generator=gen, dtype=torch.float32)
    if high_energy:
        frame = frame * 1.4 + 0.5
    else:
        frame = frame * 0.1 - 1.5
    return frame


def test_task_1_golden_desk_vision_and_mode_flow() -> None:
    """Task 1: 桌面視覺辨識 + Stealth Mode / Main Workspace / Goodbye 狀態切換與 ZDR 驗證。"""
    guard = AdaptiveVRAMGuard(limit_gb=50.0, simulated_allocated_gb=12.0)
    kernel = JarvisDeskVisionModeKernel(frame_shape=(1, 3, 480, 640), vram_guard=guard, device=torch.device("cpu"))

    frame = _make_desk_frame(seed=101, high_energy=True)
    r_desk = kernel.execute_command("check_desk", desk_frame=frame, step_ratio=0.10)
    assert r_desk.active_mode == "DESK_VISION_ACTIVE"
    assert r_desk.desk_view_visible is True
    assert len(r_desk.detected_items) > 0
    assert r_desk.zdr_verified is True
    assert r_desk.zdr_residual_mb == 0.0
    assert len(r_desk.audit_sha256) == 64
    assert kernel._staging_frame_buf is None

    r_stealth = kernel.execute_command("stealth_mode", step_ratio=0.15)
    assert r_stealth.active_mode == "STEALTH_MODE"
    assert r_stealth.desk_view_visible is False
    assert r_stealth.zdr_verified is True

    r_main = kernel.execute_command("main_workspace", step_ratio=0.20)
    assert r_main.active_mode == "MAIN_WORKSPACE"
    assert r_main.desk_view_visible is False

    r_bye = kernel.execute_command("goodbye", step_ratio=0.95)
    assert r_bye.active_mode == "ZDR_PURGED"
    assert r_bye.zdr_verified is True
    assert r_bye.zdr_residual_mb == 0.0
    print(f"[PASS] Task 1: Golden Desk Vision & Mode Flow | items={len(r_desk.detected_items)} | sha256={r_bye.audit_sha256[:12]}...")


def test_task_2_checkpoint_and_135x_damping() -> None:
    """Task 2: 33%/66% 抽檢與高頻模式切換下，驗證 1.35x 阻尼介入與收斂。"""
    guard = AdaptiveVRAMGuard(limit_gb=50.0, simulated_allocated_gb=18.5)
    kernel = JarvisDeskVisionModeKernel(frame_shape=(1, 3, 480, 640), vram_guard=guard, device=torch.device("cpu"))
    frame = _make_desk_frame(seed=202, high_energy=True)

    r_33 = kernel.execute_command("check_desk", desk_frame=frame, step_ratio=0.33, rapid_switch_rate=2.6)
    assert r_33.damping_engaged is True
    assert r_33.damping_events >= 1
    assert r_33.zdr_verified is True

    r_66 = kernel.execute_command("stealth_mode", step_ratio=0.66, rapid_switch_rate=1.8)
    assert r_66.damping_engaged is True
    assert r_66.active_mode == "STEALTH_MODE"
    assert r_66.zdr_verified is True
    print("[PASS] Task 2: 33%/66% Checkpoints & 1.35x Damping Oscillation Guard")


def test_task_3_ingress_nan_and_invalid_intent_block() -> None:
    """Task 3: 攔截 NaN / Inf 張量、錯誤維度與非法語音意圖。"""
    guard = AdaptiveVRAMGuard(limit_gb=50.0, simulated_allocated_gb=10.0)
    kernel = JarvisDeskVisionModeKernel(frame_shape=(1, 3, 480, 640), vram_guard=guard, device=torch.device("cpu"))

    bad_intent_blocked = False
    try:
        kernel.execute_command("format_system_drive")
    except InvalidDeskIngressError:
        bad_intent_blocked = True
    assert bad_intent_blocked is True

    nan_frame = _make_desk_frame(seed=303, high_energy=True)
    nan_frame[0, 1, 120, 240] = float("nan")
    nan_blocked = False
    try:
        kernel.execute_command("check_desk", desk_frame=nan_frame)
    except InvalidDeskIngressError:
        nan_blocked = True
    assert nan_blocked is True
    assert kernel._staging_frame_buf is None
    print("[PASS] Task 3: Phase 1 Ingress Invalid Intent & NaN/Inf Rejection")


def test_task_4_50gb_vram_circuit_breaker_and_zdr() -> None:
    """Task 4: 顯存達 50.0 GB 硬紅線时觸發熔斷，並確保仍完成 2-Pass ZDR 清零。"""
    guard = AdaptiveVRAMGuard(limit_gb=50.0, simulated_allocated_gb=50.0)
    kernel = JarvisDeskVisionModeKernel(frame_shape=(1, 3, 480, 640), vram_guard=guard, device=torch.device("cpu"))
    frame = _make_desk_frame(seed=404, high_energy=True)

    tripped = False
    try:
        kernel.execute_command("check_desk", desk_frame=frame, step_ratio=0.50)
    except VRAMCircuitBreakerError:
        tripped = True
    assert tripped is True
    assert kernel.current_mode == "ZDR_PURGED"
    assert kernel._staging_frame_buf is None
    assert kernel._staging_feature_buf is None
    print("[PASS] Task 4: 50.0 GB VRAM Hard Circuit Breaker & Emergency 2-Pass ZDR Purge")


def main() -> None:
    test_task_1_golden_desk_vision_and_mode_flow()
    test_task_2_checkpoint_and_135x_damping()
    test_task_3_ingress_nan_and_invalid_intent_block()
    test_task_4_50gb_vram_circuit_breaker_and_zdr()
    print("\n[ ALL 4 TASKS PASSED - PRODUCTION READY ]")


if __name__ == "__main__":
    try:
        main()
    except AssertionError as exc:
        print(f"[FAILED] {exc}", file=sys.stderr)
        sys.exit(1)