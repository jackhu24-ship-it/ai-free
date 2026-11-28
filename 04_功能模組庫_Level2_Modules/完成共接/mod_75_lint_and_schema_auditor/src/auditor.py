"""
PHANToM Grid - MOD_75_LINT_AND_SCHEMA_AUDITOR
靜態結構、文件真實性與排版硬門禁稽核器
"""
import os
import re
from typing import List, Dict, Any

class DeliverableAuditor:
    def __init__(self, project_root: str):
        self.project_root = project_root

    def check_file_exists_and_non_empty(self, file_path: str, min_chars: int = 100) -> bool:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"[AUDIT FAIL] 檔案不存在: {file_path}")
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        if len(content.strip()) < min_chars:
            raise ValueError(f"[AUDIT FAIL] 檔案內容過於單薄 ({len(content.strip())} 字 < {min_chars} 字): {file_path}")
        return True

    def check_markdown_blocks(self, content: str, required_blocks: List[str]) -> bool:
        for block in required_blocks:
            if block not in content:
                raise SyntaxError(f"[AUDIT FAIL] 缺少必要核心語法區塊: '{block}'")
        return True

    def check_markdown_tables(self, content: str) -> bool:
        table_lines = [l for l in content.splitlines() if l.strip().startswith("|")]
        for line in table_lines:
            if line.count("|") < 3:
                raise SyntaxError(f"[AUDIT FAIL] 表格欄位排版不完整: '{line}'")
        return True

    def check_path_references(self, content: str) -> bool:
        referenced_files = re.findall(r'`(src/[^`]+)`', content)
        for ref in referenced_files:
            full_ref_path = os.path.join(self.project_root, ref)
            if not os.path.exists(full_ref_path):
                raise FileNotFoundError(f"[AUDIT FAIL] 引用了不存在的實體路徑: {ref}")
        return True

    def audit_spec_file(self, spec_rel_path: str, min_chars: int = 100, required_blocks: List[str] = None) -> Dict[str, Any]:
        full_path = os.path.join(self.project_root, spec_rel_path)
        self.check_file_exists_and_non_empty(full_path, min_chars=min_chars)
        with open(full_path, "r", encoding="utf-8") as f:
            content = f.read()

        if required_blocks:
            self.check_markdown_blocks(content, required_blocks)
        self.check_markdown_tables(content)
        self.check_path_references(content)

        return {
            "status": "PASS",
            "spec_file": spec_rel_path,
            "char_count": len(content),
            "verified": True
        }
