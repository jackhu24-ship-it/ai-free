# -*- coding: utf-8 -*-
"""
PG-MOD-14-ETH-PTP: Step 3 三大閉環整合驗收測試 (test_someip_closure.py)
1. 數值與 Service ID 邊界授權閉環
2. gPTP 相位偏差與網關擁塞動態阻尼狀態機閉環
3. 端到端硬實時延遲與 ZDR 物理銷毀閉環
"""
import sys
if sys.stdout and hasattr(sys.stdout, 'encoding') and sys.stdout.encoding:
    if sys.stdout.encoding.lower() != 'utf-8':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass

from someip_spec import SomeIpPacket, SomeIpProtocolException
from someip_runner import SomeIpProtocolRunner

def run_closure_tests():
    print("=" * 70)
    print("🌐 PG-MOD-14-ETH-PTP :: STEP 3 三大閉環整合驗收測試開始")
    print("=" * 70)

    runner = SomeIpProtocolRunner()
    valid_payload = b"\xAB" * 512
    valid_packet = SomeIpPacket(service_id=0x1001, method_id=0x0001, client_id=0x01, session_id=0x01, payload=valid_payload)

    # [閉環 1: 數值與 Service ID 邊界授權防禦]
    print("\n[*] 執行閉環 1: 數值與 Service ID 授權防禦驗證...")
    assert valid_packet.validate() == True, "合規封包驗證失敗"

    unauthorized_caught = False
    try:
        invalid_packet = SomeIpPacket(service_id=0x9999, method_id=0x0001, client_id=0x01, session_id=0x01, payload=valid_payload)
        invalid_packet.validate()
    except SomeIpProtocolException:
        unauthorized_caught = True
    assert unauthorized_caught, "未授權 Service ID (0x9999) 未被阻斷，安全破口！"
    print("  ✓ [PASS] 未授權 Service ID 即時阻斷，標稱封包校驗通過。")

    # [閉環 2: gPTP 偏差與網關擁塞動態阻尼階梯閉環]
    print("\n[*] 執行閉環 2: 時鐘偏差與網關擁塞動態阻尼狀態機閉環...")
    res_nom = runner.process_frame(valid_packet, ptp_offset_ns=90, drop_ratio=0.0)
    assert res_nom["damping"] == 1.0, f"標稱阻尼異常: {res_nom['damping']}"
    assert res_nom["clock_mode"] == "LOCKED_GRANDMASTER"

    res_drift = runner.process_frame(valid_packet, ptp_offset_ns=800, drop_ratio=0.0)
    assert res_drift["damping"] == 1.25, f"時鐘溫飄阻尼未生效: {res_drift['damping']}"
    assert res_drift["clock_mode"] == "DAMPED_FILTERING"

    res_cong = runner.process_frame(valid_packet, ptp_offset_ns=90, drop_ratio=1e-4)
    assert res_cong["damping"] == 1.35, f"擁塞降級阻尼未生效: {res_cong['damping']}"
    assert res_cong["state"] == "CONGESTION_DEGRADED"
    print("  ✓ [PASS] 動態阻尼狀態機精準切換 (1.0x -> 1.25x 濾波 / 1.35x 稀疏降級)。")

    # [閉環 3: 穿透延遲保證與 ZDR 物理銷毀閉環]
    print("\n[*] 執行閉環 3: 端到端延遲與 ZDR 零殘留物理銷毀閉環...")
    res_gov = runner.process_frame(valid_packet, ptp_offset_ns=90, drop_ratio=0.0)
    assert res_gov["latency_ms"] <= 10.0, f"端到端穿透延遲超標: {res_gov['latency_ms']}ms > 10.0ms"
    assert res_gov["zdr_remaining_mb"] == 0.00, "ZDR 物理銷毀殘留未歸零"
    assert res_gov["worm"].startswith("WORM-ETH-"), "WORM 審計指紋簽發失敗"
    print(f"  ✓ [PASS] 穿透延遲 {res_gov['latency_ms']}ms <= 10.0ms，ZDR 0.00MB 殘留，WORM 收執已簽發！")

    print("\n" + "=" * 70)
    print("✔ [ STEP 3: THREE CLOSURE TESTS ALL PASSED - 100% GREEN ]")
    print("=" * 70 + "\n")

if __name__ == "__main__":
    run_closure_tests()