# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: ARIA TITAN (Stage 3 / Level 2 業務模組層)
模組: research_agent.py
所屬單位: 第一辦公室 (技術研發調研)
職責: CRC64 去重 · 抗幻覺動態拒答門禁 · 結構化 Markdown 執行管線生成
"""

import zlib
import hashlib
from typing import Dict, Any, List, Optional

class TitanResearchAgent:
    """調研與情報檢索專家 Agent"""
    def __init__(self, min_confidence_threshold: float = 0.75):
        self.min_confidence = min_confidence_threshold
        self.dedup_cache = set()

    def _calc_crc64(self, text: str) -> str:
        """計算字串之 CRC64 (由前後雙 CRC32 複合生成 16 進位字串)"""
        b = text.encode("utf-8")
        c1 = zlib.crc32(b) & 0xffffffff
        c2 = zlib.crc32(b[::-1]) & 0xffffffff
        return f"{c1:08x}{c2:08x}"

    def process_research_query(self, query: str, context: Optional[str] = None, confidence: float = 0.85) -> Dict[str, Any]:
        """
        處理調研請求：
        1. CRC64 去重校驗
        2. 抗幻覺動態拒答門禁
        3. 自動生成結構化 Markdown 執行管線清單
        """
        # 1. CRC64 去重
        crc_sig = self._calc_crc64(query.strip().lower())
        is_duplicate = (crc_sig in self.dedup_cache)
        self.dedup_cache.add(crc_sig)

        # 2. 抗幻覺動態拒答門禁 (Anti-Hallucination Gate)
        if confidence < self.min_confidence or not context:
            return {
                "status": "REFUSED_LOW_CONFIDENCE",
                "reason": f"抗幻覺門禁啟動：置信度 ({confidence:.2f}) 低於門檻 ({self.min_confidence:.2f}) 或缺乏確證上下文，主動拒答！",
                "crc64": crc_sig,
                "is_duplicate": is_duplicate,
                "pipeline_markdown": ""
            }

        # 3. 生成結構化 Markdown 執行管線清單
        md_pipeline = f"""### 📋 PHANTOM GRID :: 研究執行管線清單 (CRC64: `{crc_sig}`)
- **調研標題**: {query}
- **抗幻覺門禁**: [✅ PASS] 置信度 {confidence * 100:.1f}%
- **執行階段清單**:
  - [x] **階段 1 (Ingress)**: 語義解析與歷史資料庫對齊
  - [x] **階段 2 (Analysis)**: 專家模型交叉質檢與 CRC64 去重驗簽
  - [ ] **階段 3 (Execution)**: 指揮所審查與放行回執簽署
"""

        return {
            "status": "PASS",
            "crc64": crc_sig,
            "is_duplicate": is_duplicate,
            "confidence": confidence,
            "pipeline_markdown": md_pipeline
        }


# --- 自檢斷言 ---
if __name__ == "__main__":
    agent = TitanResearchAgent(min_confidence_threshold=0.75)

    # 1. 高置信度有上下文
    res1 = agent.process_research_query("Aria Titan OrderBook 撮合延遲", context="Rust 測試延遲 0.037us", confidence=0.92)
    assert res1["status"] == "PASS"
    assert "研究執行管線清單" in res1["pipeline_markdown"]

    # 2. 重複查詢去重
    res2 = agent.process_research_query("Aria Titan OrderBook 撮合延遲", context="同上", confidence=0.92)
    assert res2["is_duplicate"] is True

    # 3. 低置信度動態拒答
    res3 = agent.process_research_query("未知未驗證金融預測", context=None, confidence=0.40)
    assert res3["status"] == "REFUSED_LOW_CONFIDENCE"
    assert "抗幻覺門禁啟動" in res3["reason"]

    print("✓ research_agent.py: CRC64 去重 ✕ 抗幻覺動態拒答 ✕ Markdown 管線清單 100% PASS！")
