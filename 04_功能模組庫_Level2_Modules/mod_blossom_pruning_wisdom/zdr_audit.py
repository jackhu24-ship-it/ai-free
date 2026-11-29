import gc
import hashlib
import json
import time
from pathlib import Path
from typing import Dict, Any, List
import numpy as np

class ZDRAuditLogger:
    def __init__(self, log_path: str = "zdr_audit_trail.jsonl"):
        self.log_path = Path(log_path)

    @staticmethod
    def purge_intermediate_tensors(tensors: List[np.ndarray]) -> bool:
        ok = True
        for arr in tensors:
            if isinstance(arr, np.ndarray):
                raw = arr.view(np.uint8)
                raw.fill(0xAA)
                raw.fill(0x55)
                raw.fill(0x00)
                if arr.size > 0 and float(np.max(np.abs(arr))) != 0.0:
                    ok = False
        tensors.clear()
        gc.collect()
        return ok

    def record_event(self, module_id: str, step_ratio: float, gov: Dict[str, Any]) -> Dict[str, Any]:
        body = {
            "timestamp_utc": round(time.time(), 3),
            "module_id": module_id,
            "step_ratio": round(float(step_ratio), 4),
            "staging_zeroed": bool(gov.get("staging_zeroed", False)),
            "weakref_cleared": bool(gov.get("weakref_cleared", False)),
            "kernel_sha256": gov.get("sha256", ""),
        }
        env = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
        rec = {**body, "audit_envelope_sha256": env}
        with self.log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, sort_keys=True, separators=(",", ":")) + "\n")
        return rec
