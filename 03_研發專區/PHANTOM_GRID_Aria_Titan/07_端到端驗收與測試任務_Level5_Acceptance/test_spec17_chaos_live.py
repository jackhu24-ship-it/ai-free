"""
PHANToM GRID - SPEC_17 Acceptance Suite: PTP Synchronization & Chaos Injection Test
"""
import sys
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
base_dir = os.path.abspath(os.path.join(current_dir, ".."))
sys.path.insert(0, os.path.join(base_dir, "03_數據合流與過濾_Level1_Filters"))
sys.path.insert(0, os.path.join(base_dir, "04_幾何約束與錨定_Level2_Constraints"))

from dual_stream_ptp_aligner import DualStreamPTPAligner
from chaos_fault_injector import ChaosFaultInjector

def test_spec17_pipeline():
    print("==================================================================")
    print(">>> [SPEC_17] DUAL-STREAM PTP & CHAOS INJECTION ACCEPTANCE")
    print("==================================================================")
    aligner = DualStreamPTPAligner(max_skew_ms=5.0)
    injector = ChaosFaultInjector()

    # Case 1: 正常同步流驗證
    ptp_res1 = aligner.align_streams(can_ts_ms=1000.2, eth_ts_ms=1002.5)
    fence1 = injector.verify_and_fence({"crc16": 0xB8A2, "steer_cmd": 12.0}, {}, ptp_res1)
    print(f"CASE 1 (Nominal): Skew={ptp_res1['skew_ms']}ms | Action={fence1['action']}")
    assert fence1["action"] == "FORWARD_NOMINAL", "Case 1 Failed"

    # Case 2: 注入時鐘漂移故障 (PTP Desync)
    ptp_res2 = aligner.align_streams(can_ts_ms=1000.0, eth_ts_ms=1010.5)
    fence2 = injector.verify_and_fence({"crc16": 0xB8A2, "steer_cmd": 12.0}, {}, ptp_res2)
    print(f"CASE 2 (PTP Clock Skew Fault): Skew={ptp_res2['skew_ms']}ms | Action={fence2['action']} | Reason={fence2['reason']}")
    assert fence2["action"] == "TRIP_BRAKE" and fence2["reason"] == "PTP_DESYNC", "Case 2 Failed"

    # Case 3: 注入 CAN-FD CRC 翻轉故障
    ptp_res3 = aligner.align_streams(can_ts_ms=2000.0, eth_ts_ms=2001.0)
    fence3 = injector.verify_and_fence({"crc16": 0xDEAD, "steer_cmd": 12.0}, {}, ptp_res3)
    print(f"CASE 3 (CAN CRC Corruption): Action={fence3['action']} | Reason={fence3['reason']}")
    assert fence3["action"] == "TRIP_BRAKE" and fence3["reason"] == "CAN_CRC_CORRUPTED", "Case 3 Failed"

    # Case 4: 注入轉角超極限故障
    fence4 = injector.verify_and_fence({"crc16": 0xB8A2, "steer_cmd": 95.0}, {}, ptp_res3)
    print(f"CASE 4 (Steer Angle Extreme): Action={fence4['action']} | Reason={fence4['reason']}")
    assert fence4["action"] == "TRIP_BRAKE" and fence4["reason"] == "STEER_LIMIT_EXCEEDED", "Case 4 Failed"

    print("==================================================================")
    print("🏆 [ALL PASS] SPEC_17 PTP SYNCHRONIZATION & CHAOS FENCE VERIFIED!")
    print("==================================================================")

if __name__ == "__main__":
    test_spec17_pipeline()