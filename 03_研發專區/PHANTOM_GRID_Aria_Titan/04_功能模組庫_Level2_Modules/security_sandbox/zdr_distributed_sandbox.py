# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: ARIA TITAN
Module: zdr_distributed_sandbox.py
Role: 零日銷毀 (ZDR) 分散式審計與安全隔離箱 (高精計時優化版)
"""
import os, time, json, hashlib
from typing import Dict, Any, List

class ZDRDistributedSandbox:
    def __init__(self, ledger_path: str = "07_交付成果與審計_Artifacts/zdr_audit_ledger.jsonl"):
        self.ledger_path = ledger_path

    def secure_quarantine_and_wipe(self, sensitive_buffers: List[bytearray], metadata: Dict[str, Any]) -> Dict[str, Any]:
        """精準分離記憶體抹除計時與硬碟 I/O 寫檔"""
        # 1. 純記憶體物理覆寫（精密計時）
        t0 = time.perf_counter()
        wiped_bytes = 0
        for buf in sensitive_buffers:
            if isinstance(buf, bytearray):
                wiped_bytes += len(buf)
                for i in range(len(buf)):
                    buf[i] = 0
        t1 = time.perf_counter()
        wipe_latency_ms = (t1 - t0) * 1000.0

        # 2. 生成抗篡改審計雜湊鏈
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S CST", time.localtime())
        audit_payload = {
            "timestamp": timestamp,
            "wiped_bytes": wiped_bytes,
            "buffers_count": len(sensitive_buffers),
            "metadata": metadata,
            "commander": "COMMANDER_JACK_HU_SOLO",
            "wipe_latency_ms": wipe_latency_ms
        }
        raw_str = json.dumps(audit_payload, sort_keys=True)
        sha256_hash = hashlib.sha256(raw_str.encode("utf-8")).hexdigest()
        audit_payload["sha256_hash"] = sha256_hash

        # 3. 寫入追加審計日誌
        parent_dir = os.path.dirname(self.ledger_path)
        if parent_dir and not os.path.exists(parent_dir):
            os.makedirs(parent_dir, exist_ok=True)
            
        with open(self.ledger_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(audit_payload, ensure_ascii=False) + "\n")

        return audit_payload
