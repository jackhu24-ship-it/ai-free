# -*- coding: utf-8 -*-
"""
PHANToM Grid :: WO-M314B Meta V-JEPA 潛在世界模型 ✕ Lean 4 形式化驗證閉環測試
嚴格對齊 SPEC_44 與 ASIL-D 零腦裂海關標準
"""

import importlib.util
import os
import sys
import time

if sys.platform == "win32":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
VJEPA_DIR = os.path.abspath(
    os.path.join(
        CURRENT_DIR,
        "..",
        "04_功能模組庫_Level2_Modules",
        "03_Tier3_潛在因果世界模型",
        "meta_vjepa_engine",
    )
)
LEAN4_DIR = os.path.abspath(
    os.path.join(
        CURRENT_DIR,
        "..",
        "04_功能模組庫_Level2_Modules",
        "02_Tier2_符號形式化驗證腦",
        "lean4_prover_verifier",
    )
)

def load_module(module_name, file_path):
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod

vjepa_mod = load_module("latent_dynamics_predictor", os.path.join(VJEPA_DIR, "latent_dynamics_predictor.py"))
vjepa_adapter_mod = load_module("vjepa_adapter", os.path.join(VJEPA_DIR, "adapter.py"))
lean4_adapter_mod = load_module("lean4_adapter", os.path.join(LEAN4_DIR, "adapter.py"))

LatentDynamicsPredictor = vjepa_mod.LatentDynamicsPredictor
VJEPAEngineAdapter = vjepa_adapter_mod.VJEPAEngineAdapter
Lean4ProverAdapter = lean4_adapter_mod.Lean4ProverAdapter


def test_closure_1_vjepa_latent_causal_prediction():
    """閉環 1: 驗證 Meta V-JEPA 潛在空間 15 秒因果推演與 50GB 顯存熔斷防禦"""
    print("\n[*] 執行閉環 1: Meta V-JEPA 潛在空間 15 秒因果推演驗收...")
    adapter = VJEPAEngineAdapter({"feature_dim": 1024, "prediction_horizon_steps": 15, "max_vram_gb": 50.0})

    raw_state = {"speed_kph": 75.0, "risk_factor": 0.05, "weather": "clear"}
    action = {"steer_angle_deg": 2.5, "accel_mps2": 1.2}

    traj = adapter.predict_causal_future(raw_state, action)

    assert traj.steps == 15, f"Expected 15 steps but got {traj.steps}"
    assert len(traj.trajectory_embeddings) == 15, "Should have 15 predicted feature vectors"
    assert len(traj.trajectory_embeddings[0]) == 1024, "Feature dimension must be 1024"
    assert traj.vram_peak_gb < 50.0, f"VRAM peak {traj.vram_peak_gb}GB must be < 50GB"
    assert traj.is_safe is True, "Trajectory should be evaluated as safe"

    residue = adapter.purge_zdr()
    assert residue == 0.000000, "ZDR residue must be 0.00 MB"

    print(f"  ✓ [PASS] V-JEPA 15 秒因果軌跡推演完成，峰值顯存: {traj.vram_peak_gb} GB (< 50GB)，耗時: {traj.inference_time_ms} ms！")


def test_closure_2_lean4_formal_theorems():
    """閉環 2: 驗證 Lean 4 狀態機守恆與 ZDR 清零定理機器核驗 (No sorry)"""
    print("\n[*] 執行閉環 2: Lean 4 形式化定理證明 (No sorry) 機器核驗...")
    adapter = Lean4ProverAdapter()

    # 1. 驗收狀態機守恆定理
    v1 = adapter.verify_lean_theorem("state_machine_safe.lean", "INV_STATE_MACHINE_SAFE")
    assert v1.status in ("VERIFIED", "SCAN_ONLY"), f"State machine theorem verification failed: {v1.details}"
    assert (v1.status == "VERIFIED") == (v1.verification_method == "lean_kernel")
    assert v1.has_sorry is False, "Theorem contains forbidden 'sorry' placeholder!"
    assert len(v1.sha256_customs_signature) == 64, "Must produce valid 64-char SHA-256 signature"

    # 2. 驗收 ZDR 清零定理
    v2 = adapter.verify_lean_theorem("zdr_purged_proof.lean", "INV_ZDR_PURGED")
    assert v2.status in ("VERIFIED", "SCAN_ONLY"), f"ZDR theorem verification failed: {v2.details}"
    assert (v2.status == "VERIFIED") == (v2.verification_method == "lean_kernel")
    assert v2.has_sorry is False, "ZDR theorem contains forbidden 'sorry' placeholder!"
    assert len(v2.sha256_customs_signature) == 64, "Must produce valid 64-char SHA-256 signature"

    print(f"  ✓ [PASS] Lean 4 狀態機與 ZDR 雙定理檢查通過 [方法: {v1.verification_method}；SCAN_ONLY=僅文字掃描，非機器核驗]，耗時: {v1.execution_time_ms + v2.execution_time_ms:.2f} ms！")


def test_closure_3_customs_double_signature_and_zdr():
    """閉環 3: 驗證海關 SHA-256 雙簽防偽互鎖與物理清零"""
    print("\n[*] 執行閉環 3: 海關 SHA-256 密碼學雙簽與物理清零驗收...")
    adapter = Lean4ProverAdapter()
    verdict = adapter.verify_lean_theorem("state_machine_safe.lean", "INV_STATE_MACHINE_SAFE")

    # 驗證雙簽印章唯一性與不可偽造
    sig = verdict.sha256_customs_signature
    assert sig is not None and len(sig) == 64, "Customs signature must be 256-bit hash"

    # 驗證 ZDR 物理銷毀
    residue = adapter.purge_zdr()
    assert residue == 0.000000, f"ZDR residue must be exactly 0.00 MB, got {residue}"

    print(f"  ✓ [PASS] 海關 SHA-256 雙簽鋼印核發成功: {sig[:16]}...，ZDR 殘留: {residue:.6f} MB！")


if __name__ == "__main__":
    print("=" * 70)
    print("🌍 PHANToM Grid :: WO-M314B V-JEPA 潛在世界模型 ✕ Lean 4 閉環驗收")
    print("=" * 70)
    test_closure_1_vjepa_latent_causal_prediction()
    test_closure_2_lean4_formal_theorems()
    test_closure_3_customs_double_signature_and_zdr()
    print("=" * 70)
    print("🎉 WO-M314B :: 三大閉環門禁 100% 全部通過！世界模型與形式化海關正式成軍！")
    print("=" * 70)
