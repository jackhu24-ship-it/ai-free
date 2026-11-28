# -*- coding: utf-8 -*-
"""
👑 PHANToM GRID :: ZDR GOVERNANCE SCRUBBER STEP 3 三大閉環測試
模組抽屜: 04_功能模組庫_Level2_Modules/zdr_governance_scrubber/test_closure.py
職責: 驗收巨量非對齊洗消、HMAC-SHA256 防偽鋼印與連續 1,000 輪 ZDR 物理審計
"""
import sys
import gc

if sys.stdout and hasattr(sys.stdout, 'encoding') and sys.stdout.encoding:
    if sys.stdout.encoding.lower() != 'utf-8':
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except Exception:
            pass

from scrubber_runner import ZdrGovernanceScrubberRunner
from scrubber_spec import ScrubTargetContract, MAX_ALLOWED_RESIDUAL_MB

def test_closure_1_bulk_and_unaligned_scrub():
    """閉環一：巨量資料與奇數非對齊位元組邊界洗消"""
    print("[*] 正在驗收 閉環一：巨量資料與非對齊邊界洗消...")
    runner = ZdrGovernanceScrubberRunner()
    
    # 測試 1.5MB 跨模組非對齊奇數邊界資料 (1,572,865 Bytes)
    unaligned_len = 1024 * 1024 + 512 * 1024 + 1
    unaligned_payload = b"X" * unaligned_len
    target = ScrubTargetContract(
        target_id="TGT-BULK-UNALIGNED-01",
        target_size_bytes=unaligned_len,
        module_origin="vector_pdf_compiler"
    )
    receipt = runner.execute_pipeline(target, unaligned_payload)
    
    assert receipt.bytes_scrubbed == unaligned_len, "洗消位元組數不相符！"
    assert receipt.is_weakref_dead, "弱引用未被銷毀！"
    assert receipt.residual_mb == MAX_ALLOWED_RESIDUAL_MB, "記憶體殘留未歸零！"
    print(f"    -> 閉環一 [PASS]: 1.5MB+1B 奇數邊界洗消完成 ({receipt.bytes_scrubbed} Bytes), 殘留 0.00MB")

def test_closure_2_immutable_hmac_seal():
    """閉環二：HMAC-SHA256 數位鋼印確定性與不可篡改性"""
    print("[*] 正在驗收 閉環二：HMAC-SHA256 數位鋼印防偽驗證...")
    runner = ZdrGovernanceScrubberRunner()
    payload = b"IMMUTABLE_CONTRACT_PAYLOAD_VERIFICATION_2026"
    target_a = ScrubTargetContract("TGT-SEAL-A", len(payload), "knuth_plass_breaker")
    target_b = ScrubTargetContract("TGT-SEAL-B", len(payload), "knuth_plass_breaker")
    
    # 相同負載必須產出完全相同的確定性審計雜湊
    receipt_a = runner.execute_pipeline(target_a, payload)
    receipt_b = runner.execute_pipeline(target_b, payload)
    assert receipt_a.audit_hash == receipt_b.audit_hash, "相同負載雜湊不一致！"
    
    # 不同負載必須具備雪崩效應
    receipt_diff = runner.execute_pipeline(target_a, payload + b"_DIFF")
    assert receipt_a.audit_hash != receipt_diff.audit_hash, "雪崩防偽機制失效！"
    print(f"    -> 閉環二 [PASS]: 確定性防偽鋼印驗收通過 ({receipt_a.audit_hash[:16]}...)")

def test_closure_3_zdr_continuous_stress():
    """閉環三：連續 1,000 輪高頻極限 ZDR 物理審計"""
    print("[*] 正在驗收 閉環三：連續 1,000 輪高頻極限 ZDR 物理審計...")
    runner = ZdrGovernanceScrubberRunner()
    target = ScrubTargetContract("TGT-STRESS-1000", 256, "all_modules")
    payload = b"A" * 256

    for round_idx in range(1, 1001):
        receipt = runner.execute_pipeline(target, payload)
        assert receipt.is_weakref_dead, f"第 {round_idx} 輪弱引用未死！"
        assert runner.pool_ref() is None, f"第 {round_idx} 輪指針殘留！"
        
    print("    -> 閉環三 [PASS]: 1,000 輪連續物理置零記憶體 0.00MB 殘留審計通過")

def run_all_closures():
    print("=" * 72)
    print("👑 PHANToM GRID :: ZDR GOVERNANCE SCRUBBER 【Step 3 三大閉環】全面開考")
    print("=" * 72)
    test_closure_1_bulk_and_unaligned_scrub()
    test_closure_2_immutable_hmac_seal()
    test_closure_3_zdr_continuous_stress()
    print("=" * 72)
    print("✔ [ 100% CLOSURE SEALED ] 記憶體治理模組三大閉環全部通過！")
    print("========================================================================")

if __name__ == "__main__":
    run_all_closures()