# -*- coding: utf-8 -*-
"""
🔱 PHANToM Grid :: 全軍 101 部主權神兵 (27 原生 + 14 新收官 U01~U14 + 59 庫主權模組) 共接閉環測試
驗證：
  1. phantom_global_config.yaml 全域法典合法性與 U01~U14 / typography_bridge 全域設定區段
  2. 101 部神兵全部 100% 成功共接且物理檔案真實存在 (本地 Repo + G 槽金庫雙軌互鎖)
  3. U01~U14 全部 14 把新收官神兵 AST 算子與 SHA-256 封印 100% PASS
  4. 50GB 顯存熔斷門禁探針正常 & ZDR 物理置零 0.00MB 殘留驗證
"""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src" / "engine"))

from phantom_arsenal_docking_hub import get_arsenal_hub  # noqa: E402
from vault14_unfinished_arsenal_forger import verify_and_execute_u14  # noqa: E402


def test_global_docking():
    print("=" * 80, flush=True)
    print(
        ">>> 正在執行全軍 101 部神兵全域共接閉環驗收...",
        flush=True,
    )
    print("=" * 80, flush=True)

    hub = get_arsenal_hub()
    report = hub.verify_all_arsenals()

    print(f"  [1/5] 中央共接總庫狀態: {report['system_health']}", flush=True)
    assert report["all_passed"] is True, f"神兵未完全健康: {report['system_health']}"

    total = report["total_arsenals"]
    print(f"  [2/5] 全軍神兵總數驗證: {total} 部主權神兵 100% DOCKED", flush=True)
    assert total >= 101, f"共接神兵總數不足 101: {total}"

    u14_rep = verify_and_execute_u14()
    op = u14_rep["operational"]
    tot = u14_rep["total_forged"]
    print(f"  [3/5] 第十四庫 U01~U14 專項共接驗收: {op}/{tot} DOCKED & AST VERIFIED", flush=True)
    assert op == 14 and u14_rep["global_config_synced"] is True

    vram_ok = hub.check_vram_limit()
    print(f"  [4/5] 50GB 顯存安全看門狗: {'PASSED (<50GB)' if vram_ok else 'FAILED'}", flush=True)
    assert vram_ok is True, "顯存超出 50GB 警戒"

    zdr_leak = hub.purge_zdr()
    print(f"  [5/5] ZDR 物理置零實測殘留: {zdr_leak:.2f} MB", flush=True)
    assert zdr_leak == 0.00, "ZDR 物理置零未清零"

    print("=" * 80, flush=True)
    print(f"🎉 [100% ALL PASS] 全軍 {total} 部主權神兵全域共接與設定驗收全綠通過！", flush=True)
    print("=" * 80, flush=True)


if __name__ == "__main__":
    test_global_docking()
