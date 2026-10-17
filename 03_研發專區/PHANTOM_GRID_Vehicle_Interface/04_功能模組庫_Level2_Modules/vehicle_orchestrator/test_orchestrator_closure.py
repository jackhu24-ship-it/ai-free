# -*- coding: utf-8 -*-
"""
PG-MOD-14-ORCH: Step 3 三大閉環驗收測試 (test_orchestrator_closure.py)
嚴審：跨總線穿透 / 溫飄阻尼平滑 / ASIL-D 故障熔斷與 ZDR 銷毀
"""
import sys
if sys.stdout and hasattr(sys.stdout, 'encoding') and sys.stdout.encoding:
    if sys.stdout.encoding.lower() != 'utf-8':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass

import pytest
from vehicle_orchestrator_runner import VehicleOrchestrator
from vehicle_orchestrator_spec import (
    MAX_DISPATCH_LATENCY_MS,
    MAX_TIME_DELTA_NS,
    MAX_FTTI_TIMEOUT_MS
)

def test_closure_1_cross_bus_nominal_dispatch():
    """閉環一：驗收標稱跨總線穿透延遲 <= 0.05ms 與狀態機"""
    orch = VehicleOrchestrator()
    can_dummy = b"\x10\x20\x30\x40"
    eth_dummy = b"\xDE\xAD\xBE\xEF" * 10
    
    # 標稱時間戳偏差 (100ns)
    result = orch.process_cycle(can_dummy, eth_dummy, can_ts_ns=1000000, eth_ts_ns=1000100)
    
    assert result["state"] == "ROUTING_NOMINAL", f"Expected ROUTING_NOMINAL, got {result['state']}"
    assert result["damping"] == 1.0, f"Expected damping 1.0, got {result['damping']}"
    assert result["latency_ms"] <= MAX_DISPATCH_LATENCY_MS, f"Latency {result['latency_ms']:.4f}ms exceeded limit {MAX_DISPATCH_LATENCY_MS}ms"
    assert result["e_stop"] is False
    assert result["zdr_clean"] is True

def test_closure_2_clock_drift_damping_degrade():
    """閉環二：驗收時鐘偏差超標時之 1.25x 阻尼降級介入"""
    orch = VehicleOrchestrator()
    can_dummy = b"\xAA\xBB"
    eth_dummy = b"\xCC\xDD"
    
    # 注入跨總線時差 2500ns (超標 > 2000ns)
    result = orch.process_cycle(can_dummy, eth_dummy, can_ts_ns=1000000, eth_ts_ns=1002500)
    
    assert result["state"] == "DAMPED_DEGRADED", f"Expected DAMPED_DEGRADED, got {result['state']}"
    assert result["damping"] == 1.25, f"Expected damping 1.25, got {result['damping']}"
    assert result["action"] == "FILTERING_DAMPING_APPLIED"
    assert result["e_stop"] is False
    assert result["zdr_clean"] is True

def test_closure_3_ftti_meltdown_and_zdr_purge():
    """閉環三：驗收 ASIL-D FTTI (>50ms) 熔斷、E-STOP 下發與 ZDR 物理銷毀"""
    orch = VehicleOrchestrator()
    can_dummy = b"\xFE\xED"
    eth_dummy = b"\xFA\xCE"
    
    # 注入匯流排中斷 60ms (突破 50ms FTTI 門檻)
    result = orch.process_cycle(can_dummy, eth_dummy, can_ts_ns=1000000, eth_ts_ns=1000050, bus_loss_ms=60.0)
    
    assert result["state"] == "EMERGENCY_TRIPPED", f"Expected EMERGENCY_TRIPPED, got {result['state']}"
    assert result["e_stop"] is True, "E-STOP must be triggered on FTTI meltdown"
    assert result["action"] == "E_STOP_APPLIED"
    assert result["zdr_clean"] is True, "Container must be purged and zeroed out"

if __name__ == "__main__":
    print("=" * 70)
    print("🛡️ PG-MOD-14-ORCH :: Step 3 三大閉環自動化驗證啟動")
    print("=" * 70)
    test_closure_1_cross_bus_nominal_dispatch()
    print("[*] 閉環一 (跨總線穿透與延遲門禁) : PASS [✔]")
    test_closure_2_clock_drift_damping_degrade()
    print("[*] 閉環二 (時鐘溫飄 1.25x 阻尼降級) : PASS [✔]")
    test_closure_3_ftti_meltdown_and_zdr_purge()
    print("[*] 閉環三 (FTTI 熔斷 / E-STOP / ZDR) : PASS [✔]")
    print("=" * 70)
    print("✔ [ ALL 3 CLOSURES 100% PASS ] 三大閉環全部合格，無死角通關！")
    print("=" * 70)