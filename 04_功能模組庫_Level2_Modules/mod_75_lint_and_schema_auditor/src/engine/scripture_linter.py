"""
PHANToM Grid - MOD_75_PROVOST_MARSHAL: ScriptureLinter (Upgraded with Zero-Chinese Hard Gate)
嚴格執行《文書天卷》第四章：官方交付物嚴禁出現中文字元與全形標點！
"""
import re
from typing import Dict, Any, List

class ScriptureLinter:
    def __init__(self):
        # 正則表達式：匹配中文字元 (CJK Unified Ideographs) 與全形標點符號
        self.cjk_pattern = re.compile(r'[\u4e00-\u9fff\u3000-\u303f\uff01-\uffee]')

    def lint_whitepaper(self, filename: str, content: str, existing_files: List[str], is_official_submission: bool = True) -> Dict[str, Any]:
        violations = []
        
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

        # 1. 字數門禁（官方英文字數不得低於 150 Words）
        word_count = len(content.split())
        if word_count < 150:
            violations.append(f"[{filename}] 內容過於單薄 ({word_count} words)，低於天卷標準！")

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
                    violations.append(f"[{filename}] 表格破版！行 {idx+1} 管道符數量 ({line.count('|')}) 與標頭 ({header_pipe_count}) 不符")

        # 4. 代碼指針檢查（文字裡提到 `src/xxx.py`，硬碟必須真有）
        referenced_paths = re.findall(r'`(src/[^`]+)`', content)
        for ref in referenced_paths:
            if ref not in existing_files:
                violations.append(f"[{filename}] 存在懸空指針！引用的實體檔案不存在：'{ref}'")

        return {"valid": len(violations) == 0, "violations": violations}


class ScriptureTypographyAuditor:
    # 嚴格字級標準（以 pt 為單位）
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
                font_size = elem.get("font_size_pt", 0.0)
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
