from __future__ import annotations

import gc
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

PII_REGEX_PATTERNS = [
    (re.compile(r"[A-Z][12]\d{8}"), "[REDACTED]"),
    (re.compile(r"\b(?:\d{4}[ -]?){3}\d{4}\b"), "[REDACTED]"),
    (re.compile(r"(?i)(?:bearer|key|token)[\s:=]+([a-zA-Z0-9_\-]{16,})"), "[REDACTED]"),
]

PASSWORD_FIELD_REGEX = re.compile(r"(?i)password|passwd|密碼")


def sanitize_accessibility_tree(node: Dict[str, Any]) -> Tuple[Dict[str, Any], int]:
    redacted_count = 0
    sanitized = dict(node)

    is_password_box = bool(
        sanitized.get("is_password", False)
        or PASSWORD_FIELD_REGEX.search(str(sanitized.get("role", "")))
        or PASSWORD_FIELD_REGEX.search(str(sanitized.get("name", "")))
    )

    for key in ["value", "text", "description", "name"]:
        if key in sanitized and sanitized[key] is not None:
            val_str = str(sanitized[key])
            if is_password_box and key in ["value", "text"]:
                sanitized[key] = "[REDACTED]"
                redacted_count += 1
                continue

            new_str = val_str
            for pattern, repl in PII_REGEX_PATTERNS:
                matched = pattern.findall(new_str)
                if matched:
                    new_str = pattern.sub(repl, new_str)
                    redacted_count += len(matched)
            sanitized[key] = new_str

    if "children" in sanitized and isinstance(sanitized["children"], list):
        sanitized_children = []
        for child in sanitized["children"]:
            if isinstance(child, dict):
                sc, c_count = sanitize_accessibility_tree(child)
                sanitized_children.append(sc)
                redacted_count += c_count
            else:
                sanitized_children.append(child)
        sanitized["children"] = sanitized_children

    return sanitized, redacted_count


class ZDRAuditor:
    def __init__(self, log_path: str = "zdr_audit_log.jsonl") -> None:
        self.log_path = Path(log_path)

    @staticmethod
    def compute_canonical_sha256(record: Dict[str, Any]) -> str:
        canonical_bytes = json.dumps(
            record, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        ).encode("utf-8")
        return hashlib.sha256(canonical_bytes).hexdigest()

    def record_audit(self, payload: Dict[str, Any]) -> str:
        entry = dict(payload)
        entry["timestamp_utc"] = datetime.now(timezone.utc).isoformat()
        fingerprint = self.compute_canonical_sha256(entry)
        entry["sha256"] = fingerprint
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        with self.log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n")
        return fingerprint

    @staticmethod
    def scrub_memory(containers: Optional[List[Any]] = None) -> None:
        # 遵行 PITFALL-135 黃金五步標準清理順序
        # 1. 傳參擦除
        # 2. 清理外部容器列表
        if containers is not None:
            for c in containers:
                if isinstance(c, (list, dict)):
                    c.clear()
        # 3. 顯式清理
        # 4. gc.collect()
        gc.collect()
        # 5. torch.cuda.empty_cache() 若可用
        try:
            import torch
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        except ImportError:
            pass
