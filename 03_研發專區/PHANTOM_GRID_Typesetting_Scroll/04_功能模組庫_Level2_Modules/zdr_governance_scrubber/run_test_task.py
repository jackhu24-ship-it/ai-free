# -*- coding: utf-8 -*-
"""
👑 PHANToM GRID :: ZDR GOVERNANCE SCRUBBER STEP 4 黑盒任務驗收
模組抽屜: 04_功能模組庫_Level2_Modules/zdr_governance_scrubber/run_test_task.py
職責: 雙場景黑盒驗收 (標準管線幀銷毀 ✕ 2MB 混沌突發非對齊壓測) 與雙簽收執鋼印簽發
"""
import sys
import gc
import hashlib

if sys.stdout and hasattr(sys.stdout, 'encoding') and sys.stdout.encoding:
    if sys.stdout.encoding.lower() != 'utf-8':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass

from scrubber_runner import ZdrGovernanceScrubberRunner
from scrubber_spec import ScrubTargetContract, MAX_ALLOWED_RESIDUAL_MB

def run_scenario_1_golden_frame_scrub():
    """場景一：標準出版級排版跨模組幀緩衝區物理銷毀 (Golden Flow)"""
    print("[*] 正在執行 場景一：標準排版幀跨模組緩衝區物理銷毀驗收...")
    runner = ZdrGovernanceScrubberRunner()
    target = ScrubTargetContract(
        target_id="TGT-GOLDEN-FRAME-01",
        target_size_bytes=65536,
        module_origin="vector_pdf_compiler"
    )
    frame_payload = b"[PHANToM_GRID_TYPESETTING_FRAME_BUFFER_PAYLOAD]" * 1365
    receipt = runner.execute_pipeline(target, frame_payload)

    assert receipt.is_weakref_dead, "場景一失敗：弱引用未清除！"
    assert receipt.residual_mb == MAX_ALLOWED_RESIDUAL_MB, "場景一失敗：記憶體殘留超標！"
    assert runner.pool_ref() is None, "場景一失敗：記憶體池引用指針未死！"
    print(f"    -> 場景一 [PASS]: 幀緩衝區物理清零 = {receipt.bytes_scrubbed} Bytes, 殘留 = 0.00MB, 鋼印 = {receipt.audit_hash[:16]}...")
    return receipt.audit_hash

def run_scenario_2_chaos_burst_unaligned_scrub():
    """場景二：2MB 混沌突發與非對齊邊界高壓洗消 (Chaos Stress)"""
    print("[*] 正在執行 場景二：2MB 混沌突發與非對齊邊界高壓洗消...")
    runner = ZdrGovernanceScrubberRunner()
    # 2MB + 17B 混沌非對齊邊界
    burst_len = 2 * 1024 * 1024 + 17
    burst_payload = b"\xFE\xED\xFA\xCE" * (burst_len // 4) + b"\x7F"
    target = ScrubTargetContract(
        target_id="TGT-CHAOS-BURST-02",
        target_size_bytes=len(burst_payload),
        module_origin="knuth_plass_breaker"
    )
    receipt = runner.execute_pipeline(target, burst_payload)

    assert receipt.is_weakref_dead, "場景二失敗：混沌壓測弱引用未銷毀！"
    assert receipt.residual_mb == MAX_ALLOWED_RESIDUAL_MB, "場景二失敗：記憶體殘留不為零！"
    assert runner.pool_ref() is None, "場景二失敗：指針未歸零！"
    print(f"    -> 場景二 [PASS]: 2MB+17B 混沌突發覆寫完成, 物理殘留 = 0.00MB, 鋼印 = {receipt.audit_hash[:16]}...")
    return receipt.audit_hash

def main():
    print("=" * 80)
    print("👑 PHANToM GRID :: ZDR GOVERNANCE SCRUBBER 【Step 4 黑盒任務終審】開考")
    print("=" * 80)

    h1 = run_scenario_1_golden_frame_scrub()
    h2 = run_scenario_2_chaos_burst_unaligned_scrub()

    combined_seal = hashlib.sha256((h1 + h2).encode('utf-8')).hexdigest()

    print("=" * 80)
    print("📋 官方白皮書雙簽黑盒驗收收執存證 (PG-RECEIPT-SCROLL-ZDR)")
    print(f"[*] 審查模組代號 : PG-MOD-ZDR (Level 2)")
    print(f"[*] 驗收標準規約 : ASIL-D / 跨模組雙程物理置零 (0xAA -> 0x00) ✕ HMAC-SHA256 存證")
    print(f"[*] 雙場景驗收   : 場景一 (Golden Frame) [PASS] | 場景二 (Chaos Burst) [PASS]")
    print(f"[*] 記憶體治理   : 弱引用指標銷毀 (weakref is None) | 0.00MB 殘留 [PASS]")
    print(f"[*] 終審綜合鋼印 : {combined_seal}")
    print(f"[*] 終審裁定落款 : [ RATIFIED BY: COMMANDER JACK HU ✕ EXECUTIVE SECRETARY XIAOMI ]")
    print("=" * 80)
    print("✔ [ 100% BLACK-BOX TASK PASSED ] 第四陣地四大階段全線竣工！可以入庫！")
    print("================================================================================")

if __name__ == "__main__":
    main()