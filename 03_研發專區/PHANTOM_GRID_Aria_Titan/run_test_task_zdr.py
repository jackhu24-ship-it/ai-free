import os
import sys
import time
import yaml
from modules.zdr.hardware_shredder import PhantomZDRHardwareShredder

def run_acceptance():
    print("\n\033[96m======================================================================")
    print("  ▲ PHANToM GRID :: MODULE 2 (ZDR SHREDDER) ACCEPTANCE TASK")
    print("======================================================================\033[0m")

    # 讀取任務規格檔 (task_spec_zdr.yaml) 進行動態規格校準
    spec_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "task_spec_zdr.yaml")
    spec = {}
    if os.path.exists(spec_path):
        try:
            with open(spec_path, "r", encoding="utf-8") as f:
                spec = yaml.safe_load(f) or {}
        except Exception:
            pass

    max_sla_ms = spec.get("max_purge_latency_ms", 85.0)
    shredder = PhantomZDRHardwareShredder(enable_mlock=True, max_purge_latency_ms=max_sla_ms)

    # Scenario A: SRAM Buffer Purge (512 KB)
    print("[Task 1/2] 執行 Scenario A: SRAM Buffer Purge (512 KB)...")
    size_a = 524288
    buf_a = bytearray(os.urandom(size_a))
    res_a = shredder.execute_shred(buf_a)
    assert res_a["status"] == "PURGED_AND_VERIFIED", "Scenario A 狀態異常！"
    assert res_a["zero_integrity_passed"] is True, "Scenario A 未能歸零！"
    assert res_a["sla_compliant"] is True, "Scenario A 超出 SLA 門檻！"
    print(f"  ✓ 銷毀通過，耗時: {res_a['purge_latency_ms']:.4f} ms | 純零校驗: PASS | 雜湊: {res_a['audit_sha256'][:16]}...")

    # Scenario B: Emergency Chaos Overload (16 MB)
    print("[Task 2/2] 執行 Scenario B: Emergency Chaos Overload (16 MB 混沌壓測)...")
    size_b = 16777216
    buf_b = bytearray(os.urandom(size_b))
    res_b = shredder.execute_shred(buf_b)
    assert res_b["status"] == "PURGED_AND_VERIFIED", "Scenario B 狀態異常！"
    assert res_b["zero_integrity_passed"] is True, "Scenario B 未能歸零！"
    assert res_b["sla_compliant"] is True, "Scenario B 超出 85.0ms 門檻！"
    print(f"  ✓ 極限銷毀通過，耗時: {res_b['purge_latency_ms']:.4f} ms (上限 85.0ms) | 純零校驗: PASS | 雜湊: {res_b['audit_sha256'][:16]}...")

    print("\n\033[92m======================================================================")
    print("  [ ALL ZDR TASKS PASSED - ZERO RESIDUAL VERIFIED - PRODUCTION READY ]")
    print("======================================================================\033[0m\n")

if __name__ == "__main__":
    run_acceptance()
