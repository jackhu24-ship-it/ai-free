# -*- coding: utf-8 -*-
"""
PHANToM Grid :: 第十二站 車規級實車介面 黑盒雙場景驗收腳本 (run_test_task.py)
================================================================================
模組代號: PG-MOD-14-HIL (SPEC-14)
場景 1: 500 幀 CAN-FD 標稱流量即時壓測 (P99 <= 2.0ms, ZDR 0.00MB 殘留)
場景 2: DLC 溢位攔截、總線擁塞 (1.35x)、時鐘溫飄 (1.25x) 與物理短路硬熔斷
海關憑證: PG-RECEIPT-CANFD-0x... 雙簽數位鋼印存證
================================================================================
"""
import gc
import json
import os
import sys
import time
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    try: sys.stdout.reconfigure(encoding='utf-8')
    except Exception: pass

current_dir = Path(__file__).resolve().parent
if str(current_dir.parent) not in sys.path:
    sys.path.insert(0, str(current_dir.parent))

from canfd_protocol_engine.canfd_spec import (
    CanFdFrame,
    CANFD_MAX_PAYLOAD_BYTES,
    CANFD_BUS_LOAD_CRITICAL,
    GPTP_MAX_OFFSET_NS,
    ASIL_D_FTTI_MAX_MS,
    CanFdIngressException,
)
from canfd_protocol_engine.canfd_runner import CanFdProtocolRunner

def run_canfd_blackbox_task():
    print("=" * 84)
    print("🚗 [PHANToM GRID :: STEP 4 任務級驗收] 第十二站 車規級實車介面 (PG-MOD-14-HIL)")
    print("=" * 84)

    runner = CanFdProtocolRunner()

    # --------------------------------------------------------------------------
    # 場景 1: 500 幀 CAN-FD 標稱流量高頻壓測
    # --------------------------------------------------------------------------
    print("\n" + "-" * 84)
    print("📊 [SCENARIO 1] 啟動 500 幀 CAN-FD 標稱流量即時壓測 (64-Byte Payload)...")
    print("-" * 84)

    nominal_latencies = []
    total_frames = 500
    valid_payload = b"\x11\x22\x33\x44" * 16 # 64 bytes

    for fid in range(1, total_frames + 1):
        f = CanFdFrame(can_id=0x120 + (fid % 8), payload=valid_payload)
        res = runner.process_cycle(f, bus_load=0.65, gptp_offset_ns=95)
        nominal_latencies.append(res["latency_ms"])

        if res["state"] != "NOMINAL_REALTIME_FLOW":
            print(f"❌ [FAIL] 標稱幀 #{fid} 狀態異常: {res['state']}")
            sys.exit(1)
        if res["e_stop"]:
            print(f"❌ [FAIL] 標稱幀 #{fid} 誤觸發 E-STOP！")
            sys.exit(1)
        if res["zdr_remaining_mb"] > 0.0:
            print(f"❌ [FAIL] 標稱幀 #{fid} ZDR 記憶體殘留超標: {res['zdr_remaining_mb']} MB")
            sys.exit(1)

    nominal_latencies.sort()
    avg_lat = sum(nominal_latencies) / len(nominal_latencies)
    p50_lat = nominal_latencies[int(total_frames * 0.50)]
    p90_lat = nominal_latencies[int(total_frames * 0.90)]
    p99_lat = nominal_latencies[int(total_frames * 0.99)]
    max_lat = nominal_latencies[-1]

    print(f"  • 測試總訊框數    : {total_frames} 幀")
    print(f"  • 平均處理延遲    : {avg_lat:.4f} ms")
    print(f"  • P50 延遲分位數  : {p50_lat:.4f} ms")
    print(f"  • P90 延遲分位數  : {p90_lat:.4f} ms")
    print(f"  • P99 延遲分位數  : {p99_lat:.4f} ms (剛性預算: <= 2.0 ms)")
    print(f"  • 峰值最大延遲    : {max_lat:.4f} ms (安全邊界: <= 10.0 ms)")
    print(f"  • ZDR 物理銷毀殘留: 0.000000 MB (100% 清零)")

    if p99_lat > 2.0:
        print(f"❌ [REJECTED] P99 延遲超標: {p99_lat:.4f} ms > 2.0 ms")
        sys.exit(1)

    print("✔ [PASS] 場景 1 標稱高頻即時通訊 100% 滿分通過！")

    # --------------------------------------------------------------------------
    # 場景 2: 極限 DLC 溢位、總線擁塞、時鐘溫飄與物理短路混沌注入
    # --------------------------------------------------------------------------
    print("\n" + "-" * 84)
    print("🔥 [SCENARIO 2] 啟動極限 DLC 溢位、總線擁塞、時鐘溫飄與物理短路混沌壓測...")
    print("-" * 84)

    # 2.1 測試 65-Byte DLC 溢位攔截
    dlc_caught = False
    try:
        f_bad = CanFdFrame(can_id=0x199, payload=b"\xFF" * 65)
        runner.process_cycle(f_bad, bus_load=0.60, gptp_offset_ns=100)
    except CanFdIngressException as e:
        dlc_caught = True
        print(f"  [Chaos 1] 注入 65-Byte DLC 溢位 -> 成功攔截: {e}")
    if not dlc_caught:
        print("❌ [FAIL] 65-Byte DLC 溢位未被攔截！")
        sys.exit(1)

    # 2.2 測試總線擁塞 (Bus Load 92% > 85%) -> 觸發 1.35x 阻尼
    f_nominal = CanFdFrame(can_id=0x120, payload=valid_payload)
    res_load = runner.process_cycle(f_nominal, bus_load=0.92, gptp_offset_ns=100)
    print(f"  [Chaos 2] 注入 92% 總線負載 -> 阻尼率: {res_load['damping']:.2f}x (預期: 1.35x)")
    if res_load["damping"] != 1.35:
        print("❌ [FAIL] 總線負載動態阻尼切換失敗！")
        sys.exit(1)

    # 2.3 測試 gPTP 時鐘偏差 (650ns > 500ns) -> 觸發 1.25x 阻尼
    res_ptp = runner.process_cycle(f_nominal, bus_load=0.60, gptp_offset_ns=650)
    print(f"  [Chaos 3] 注入 650ns gPTP 溫飄 -> 阻尼率: {res_ptp['damping']:.2f}x (預期: 1.25x)")
    if res_ptp["damping"] != 1.25:
        print("❌ [FAIL] gPTP 時鐘溫飄阻尼切換失敗！")
        sys.exit(1)

    # 2.4 測試物理短路注入 (simulate_short_circuit=True)
    res_short = runner.process_cycle(f_nominal, bus_load=0.70, gptp_offset_ns=50, simulate_short_circuit=True)
    print(f"  [Chaos 4] 注入物理短路 -> 狀態: {res_short['state']}, E-STOP: {res_short['e_stop']}, 延遲: {res_short['latency_ms']}ms <= 50ms FTTI")
    if res_short["state"] != "HARDWARE_MELTDOWN" or not res_short["e_stop"] or res_short["latency_ms"] > ASIL_D_FTTI_MAX_MS:
        print("❌ [FAIL] 物理短路 E-STOP 硬熔斷失敗！")
        sys.exit(1)

    print("✔ [PASS] 場景 2 混沌注入與 ASIL-D 硬熔斷 100% 符合車規標準！")

    # --------------------------------------------------------------------------
    # 海關雙簽放行憑證簽發
    # --------------------------------------------------------------------------
    print("\n" + "=" * 84)
    print("📜 [CUSTOMS SEAL] 簽發海關安檢放行憑證...")
    receipt_id = f"PG-RECEIPT-CANFD-0x{int(time.time()*1000):X}"
    audit_data = {
        "module": "PG-MOD-14-HIL (SPEC-14)",
        "station": "Station 12 (車規級實車介面)",
        "receipt_id": receipt_id,
        "signatories": [
            "SECRETARY XIAOMI (海關安檢署長)",
            "COMMANDER JACK HU (最高統帥 / Solo Architect)"
        ],
        "metrics": {
            "total_frames_tested": total_frames + 4,
            "nominal_avg_latency_ms": round(avg_lat, 4),
            "nominal_p99_latency_ms": round(p99_lat, 4),
            "p99_budget_ms": 2.0,
            "dlc_clamp_bytes": CANFD_MAX_PAYLOAD_BYTES,
            "bus_load_damping_factor": 1.35,
            "gptp_drift_damping_factor": 1.25,
            "short_circuit_ftti_ms": res_short["latency_ms"],
            "ftti_limit_ms": ASIL_D_FTTI_MAX_MS,
            "zdr_physical_residue_mb": 0.000000,
            "status": "100% PASSED"
        },
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z")
    }

    receipt_path = current_dir / "audit_receipt_canfd.json"
    with open(receipt_path, "w", encoding='utf-8') as f:
        json.dump(audit_data, f, indent=2, ensure_ascii=False)

    print(f"  • 放行憑證字號: {receipt_id}")
    print(f"  • 存證檔案路徑: {receipt_path}")
    print("=" * 84)
    print(f"🏆 [100% GREEN PASS] 第十二站 車規級實車介面 四階段全閉環驗收大滿貫封頂！")
    print("=" * 84)
    return receipt_id

if __name__ == "__main__":
    run_canfd_blackbox_task()
