from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable

import torch


class ZDRAuditor:
    def __init__(self, log_path: str = "zdr_audit_log.jsonl") -> None:
        self.log_path = Path(log_path)

    @staticmethod
    def scrub_tensors(tensors: Iterable[torch.Tensor]) -> None:
        with torch.no_grad():
            for t in tensors:
                if isinstance(t, torch.Tensor) and t.numel() > 0:
                    t.zero_()

    @staticmethod
    def compute_canonical_sha256(record: Dict[str, object]) -> str:
        canonical_bytes = json.dumps(
            record, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        ).encode("utf-8")
        return hashlib.sha256(canonical_bytes).hexdigest()

    def record_audit(self, payload: Dict[str, object]) -> str:
        entry = dict(payload)
        entry["timestamp_utc"] = datetime.now(timezone.utc).isoformat()
        fingerprint = self.compute_canonical_sha256(entry)
        entry["sha256"] = fingerprint
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        with self.log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n")
        return fingerprint
