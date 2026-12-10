# -*- coding: utf-8 -*-
"""
PHANToM Grid - MOD_75_PROVOST_MARSHAL: ScriptureLinter (Upgraded with Zero-Chinese Hard Gate)
嚴格執行《文書天卷》第四章：官方交付物嚴禁出現中文字元與全形標點！
"""
import re
from typing import Dict, Any, List


class ScriptureLinter:
    """Track B Engine enforcing Sovereign Scripture of Documentation standards."""

    def __init__(self):
        # 正則表達式：匹配中文字元 (CJK Unified Ideographs) 與全形標點符號
        self.cjk_pattern = re.compile(r'[\u4e00-\u9fff\u3000-\u303f\uff01-\uffee]')
        self.min_chars = 500

    def lint_whitepaper(
        self,
        filename: str,
        content: str,
        existing_files: List[str],
        is_official_submission: bool = True
    ) -> Dict[str, Any]:
        """Lints a whitepaper against the Sovereign Scripture rules and zero-Chinese edict."""
        violations: List[str] = []

        # -------------------------------------------------------------
        # 【至高天條】：官方交付資料不得有中文或全形標點出現！
        # -------------------------------------------------------------
        if is_official_submission:
            for line_no, line in enumerate(content.splitlines(), start=1):
                cjk_matches = self.cjk_pattern.findall(line)
                if cjk_matches:
                    violations.append(
                        f"[{filename}:Line {line_no}] [ZERO-CHINESE VIOLATION] "
                        f"官方交付文件出現非法中文字元或全形標點: {cjk_matches}！內容: '{line.strip()}'"
                    )

        # 1. 字數門禁（官方英文字數不得低於 150 Words，或總字元不得低於 500 字）
        word_count = len(content.split())
        char_count = len(content.strip())
        if word_count < 150 and char_count < self.min_chars:
            violations.append(f"[{filename}] 內容過於單薄 ({word_count} words / {char_count} chars)，低於天卷標準！")

        # 2. 四圖一表必備語法檢查
        required_syntax = ["graph TD", "sequenceDiagram", "stateDiagram-v2", "graph LR", "|"]
        for syn in required_syntax:
            if syn not in content:
                violations.append(f"[{filename}] 遺失四圖一表關鍵區塊語法：'{syn}'")

        # 3. 表格管道符垂直對齊檢查
        table_lines = [line.strip() for line in content.splitlines() if line.strip().startswith("|")]
        if table_lines:
            header_pipe_count = table_lines[0].count("|")
            for idx, line in enumerate(table_lines):
                if line.count("|") != header_pipe_count:
                    violations.append(
                        f"[{filename}] 表格破版！行 {idx+1} 管道符數量 ({line.count('|')}) 與標頭 ({header_pipe_count}) 不符"
                    )

        # 4. 代碼指針檢查（文字裡提到 `src/xxx.py`，硬碟必須真有）
        referenced_paths = re.findall(r'`(src/[^`]+)`', content)
        for ref in referenced_paths:
            if ref not in existing_files:
                violations.append(f"[{filename}] 存在懸空指針！引用的實體檔案不存在：'{ref}'")

        return {
            "valid": len(violations) == 0,
            "violations": violations,
            "char_count": char_count,
            "word_count": word_count,
            "tables_checked": len(table_lines),
        }


class ScriptureTypographyAuditor:
    """Audits slide deck typography against 13-inch split-screen retina standards."""

    MIN_TITLE_PT = 40.0
    MIN_METRIC_PT = 32.0
    MIN_BODY_PT = 20.0
    ABSOLUTE_FLOOR_PT = 18.0

    def audit_slide_typography(self, slide_meta_list: List[Dict[str, Any]]) -> Dict[str, Any]:
        violations = []
        for slide in slide_meta_list:
            slide_no = slide.get("slide_number", 0)
            elements = slide.get("text_elements", [])

            for elem in elements:
                font_size = float(elem.get("font_size_pt", 0.0))
                role = elem.get("role", "body")
                text_content = elem.get("text", "")[:20]

                # 門禁 1: 絕對地板門禁（嚴禁任何低於 18pt 的螞蟻字）
                if font_size < self.ABSOLUTE_FLOOR_PT:
                    violations.append(
                        f"[Slide {slide_no}] [TYPOGRAPHY MELTDOWN] 文字 '{text_content}...' "
                        f"字級僅 {font_size}pt，低於全域死線 18pt（無法通過 7 吋半屏穿透測試）！"
                    )
                # 門禁 2: 標題字級門禁
                elif role == "title" and font_size < self.MIN_TITLE_PT:
                    violations.append(
                        f"[Slide {slide_no}] [TITLE TOO SMALL] 主標題字級 {font_size}pt < {self.MIN_TITLE_PT}pt！"
                    )
                # 門禁 3: 核心數據與正文字級門禁
                elif role == "body" and font_size < self.MIN_BODY_PT:
                    violations.append(
                        f"[Slide {slide_no}] [BODY TOO SMALL] 正文字級 {font_size}pt < {self.MIN_BODY_PT}pt！"
                    )

        return {"valid": len(violations) == 0, "violations": violations}


class RulesAndMetricsAuditor:
    """Audits official competition rule mapping and global numeric SSOT consistency."""

    def audit_official_rules_mapping(self, content: str, mandatory_rules: List[str]) -> Dict[str, Any]:
        """Ensures all mandatory official competition tags, badges, and guidelines are 100% matched."""
        violations = []
        for rule in mandatory_rules:
            pattern = re.compile(re.escape(rule), re.IGNORECASE)
            if not pattern.search(content):
                violations.append(
                    f"[OFFICIAL RULE BREACH] 官方賽規要求之暗樁關鍵字缺失: '{rule}'！"
                )
        return {"valid": len(violations) == 0, "violations": violations}

    def audit_numeric_ssot_consistency(
        self,
        doc_texts: Dict[str, str],
        numeric_ssot: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Ensures all docs match the single source of truth (SSOT) and algebraic formulas are self-consistent."""
        violations = []

        # 1. Algebraic consistency check (e.g. tam * market_share == arr)
        if "tam_billion" in numeric_ssot and "market_share_ratio" in numeric_ssot and "arr_million" in numeric_ssot:
            tam_m = float(numeric_ssot["tam_billion"]) * 1000.0
            expected_arr = tam_m * float(numeric_ssot["market_share_ratio"])
            actual_arr = float(numeric_ssot["arr_million"])
            if abs(expected_arr - actual_arr) > 0.01:
                violations.append(
                    f"[NUMERIC ALGEBRAIC CONTRADICTION] 財務模型計算矛盾！"
                    f"TAM (${numeric_ssot['tam_billion']}B) * Share ({numeric_ssot['market_share_ratio']}) "
                    f"= Expected ARR ${expected_arr}M != Declared ARR ${actual_arr}M"
                )

        # 2. Cross-document conflicting numbers check
        latency_str = str(numeric_ssot.get("latency_us", "1.85"))
        for doc_name, text in doc_texts.items():
            conflicting_latencies = re.findall(
                r'(?:latency|耗時|時延)\s*(?:is|=|:)?\s*([0-9.]+\s*(?:s|ms|sec))',
                text,
                re.IGNORECASE
            )
            for c_lat in conflicting_latencies:
                violations.append(
                    f"[{doc_name}] [NUMERIC SSOT CONFLICT] 文件數值與 SSOT 衝突: "
                    f"宣告數值 '{c_lat}' 與 SSOT 基準延遲 '{latency_str}us' 嚴重不一致！"
                )

        return {"valid": len(violations) == 0, "violations": violations}


