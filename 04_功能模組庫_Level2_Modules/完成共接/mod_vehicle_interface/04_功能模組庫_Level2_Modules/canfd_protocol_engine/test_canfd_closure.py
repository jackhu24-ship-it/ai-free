# -*- coding: utf-8 -*-
"""
PG-MOD-14-HIL: Step 3 三大閉環整合驗收測試 (test_canfd_closure.py)
1. 數值與 DLC 邊界閉環
2. 負載率與時鐘阻尼狀態閉環
3. ASIL-D 物理短路熔斷與 ZDR 物理銷毀閉環
"""
import sys
if sys.stdout and hasattr(sys.stdout, 'encoding') and sys.stdout.encoding:
    if sys.stdout.encoding.lower() != 'utf-8':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass

from canfd_spec import CanFdFrame, CanFdIngressException
from canfd_runner import CanFdProtocolRunner

def run_closure_tests():
    print("=" * 65)
    print("🚗 PG-MOD-14-HIL :: STEP 3 三大閉環整合驗收測試開始")
    print("=" * 65)
    
    runner = CanFdProtocolRunner()
    
    # [閉環 1: 數值與 DLC 邊界防禦]
    print("\n[*] 執行閉環 1: 數值與 DLC 邊界防禦驗證...")
    valid_payload = b"\xAA" * 64
    f_valid = CanFdFrame(can_id=0x120, payload=valid_payload)
    assert f_valid.validate() == True, "標稱 64-byte 負載校驗失敗"
    
    overflow_caught = False
    try:
        f_invalid = CanFdFrame(can_id=0x120, payload=b"\xAA" * 65)
        f_invalid.validate()
    except CanFdIngressException:
        overflow_caught = True
    assert overflow_caught, "DLC 溢出 (65 bytes) 未被攔截，邊界防禦破口！"
    print("  ✓ [PASS] 64-byte DLC 上限嚴格生效，溢出即時拒絕。")

    # [閉環 2: 負載率與時鐘偏差動態阻尼狀態機]
    print("\n[*] 執行閉環 2: 負載率與時鐘動態阻尼階梯閉環...")
    res_normal = runner.process_cycle(f_valid, bus_load=0.65, gptp_offset_ns=100)
    assert res_normal["damping"] == 1.0, f"標稱狀態阻尼異常: {res_normal['damping']}"
    
    res_high_load = runner.process_cycle(f_valid, bus_load=0.92, gptp_offset_ns=100)
    assert res_high_load["damping"] == 1.35, f"高負載阻尼未正確提升: {res_high_load['damping']}"
    
    res_ptp_drift = runner.process_cycle(f_valid, bus_load=0.60, gptp_offset_ns=650)
    assert res_ptp_drift["damping"] == 1.25, f"gPTP 偏差阻尼未生效: {res_ptp_drift['damping']}"
    print("  ✓ [PASS] 動態阻尼狀態機精準切換 (1.0x -> 1.35x / 1.25x)。")

    # [閉環 3: ASIL-D 物理熔斷與 ZDR 零殘留銷毀]
    print("\n[*] 執行閉環 3: 故障注入熔斷與 ZDR 物理銷毀閉環...")
    res_fault = runner.process_cycle(f_valid, bus_load=0.70, gptp_offset_ns=50, simulate_short_circuit=True)
    assert res_fault["state"] == "HARDWARE_MELTDOWN", "短路未進入安全熔斷態"
    assert res_fault["e_stop"] == True, "物理 E-STOP 繼電器未動作"
    assert res_fault["latency_ms"] <= 50.0, f"FTTI 逾時: {res_fault['latency_ms']}ms > 50ms"
    assert res_fault["zdr_remaining_mb"] == 0.00, "ZDR 物理銷毀殘留未歸零"
    assert res_fault["worm"].startswith("WORM-HIL-"), "WORM 審計指紋簽發失敗"
    print("  ✓ [PASS] 物理短路注入熔斷延遲合格，E-STOP 啟動，ZDR 0.00MB 殘留！")
    
    print("\n" + "=" * 65)
    print("✔ [ STEP 3: THREE CLOSURE TESTS ALL PASSED - 100% GREEN ]")
    print("=" * 65 + "\n")

if __name__ == "__main__":
    run_closure_tests()