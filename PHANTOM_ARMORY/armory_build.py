#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PHANTOM ARMORY 神兵閣 - 登記簿產生器
用法: python -X utf8 PHANTOM_ARMORY/armory_build.py
讀取 armory_registry.json(人工維護的唯一資料來源) + 掃描 tools/ 實際測試數,
產出 ARMORY_LEDGER.md。新增神兵只需在 JSON 加一筆,重跑本腳本。
等級制(依可驗證證據,非自封):
  S 傳世: 雙階驗證(功能+混沌淬火)通過 且 測試>=20 且有 SVG 視覺化與印章
  A 淬火: 通過 Rule 26 雙階驗證(有 chaos 測試檔)
  B 鍛造: 功能完成,但本目錄尚無自動化測試/未經 Rule 26 淬火 -> 待補淬火
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
TOOLS = REPO / "tools"


def count_tests(dirname: str):
    d = TOOLS / dirname
    n = 0
    chaos = False
    for f in d.glob("test_*.py"):
        txt = f.read_text(encoding="utf-8", errors="ignore")
        found = len(re.findall(r"^\s*def test_", txt, re.M))
        n += found
        if "chaos" in f.name and found:
            chaos = True
    return n, chaos


def grade(tests: int, chaos: bool, has_svg: bool, sealed: bool) -> str:
    if chaos and tests >= 20 and has_svg and sealed:
        return "S 傳世"
    if chaos:
        return "A 淬火"
    return "B 鍛造(待補淬火)"


def main():
    reg = json.loads((ROOT / "armory_registry.json").read_text(encoding="utf-8"))
    rows = []
    for w in reg["weapons"]:
        tests, chaos = count_tests(w["dir"])
        has_svg = any((TOOLS / w["dir"]).glob("*.svg"))
        w["_tests"], w["_chaos"] = tests, chaos
        w["_grade"] = grade(tests, chaos, has_svg, bool(w.get("seal")))
        rows.append(w)
    lines = ["# PHANTOM ARMORY 神兵閣 登記簿", "",
             f"> 自動產生,共 **{len(rows)}** 把。資料來源: `armory_registry.json`;測試數為掃描 `tools/` 實測。",
             "> 製造日期: 有 handoff 里程碑者為精確日期;標「約」者為檔案時間(實際可能更早)。", "",
             "| # | 神兵 | CLI | 製造日期 | 主要功能 | 尅萬物(專剋對象) | 等級 | 測試數 | 印章 |",
             "|---|---|---|---|---|---|---|---|---|"]
    for w in rows:
        lines.append(f"| {w.get('no','-')} | {w['name']} | `{w['cli']}` | {w['date']} | {w['function']} | {w['counters']} | {w['_grade']} | {w['_tests']} | {w.get('seal') or '-'} |")
    lines += ["", "## 等級說明", "- **S 傳世**: 雙階驗證通過、測試>=20、有 SVG 視覺化、已封印。",
              "- **A 淬火**: 通過 Rule 26 混沌淬火。", "- **B 鍛造**: 功能完成但尚無自動化測試/未淬火,依 Rule 26 應補淬火後才算定案。"]
    (ROOT / "ARMORY_LEDGER.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    from collections import Counter
    print("armory:", len(rows), dict(Counter(w["_grade"] for w in rows)))


if __name__ == "__main__":
    main()
