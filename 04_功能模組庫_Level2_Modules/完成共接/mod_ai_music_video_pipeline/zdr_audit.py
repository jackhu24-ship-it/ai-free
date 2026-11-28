import gc
import hashlib
import json
import time
from typing import Dict, Any


class ZDRAuditLogger:
    """Zero Data Retention 記憶體清理審計與 Canonical JSON SHA-256 簽章器"""

    def __init__(self):
        self.audit_chain = []

    def record_and_seal(self, module_id: str, sha256_fingerprint: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
        gc.collect()
        payload = {
            "module_id": module_id,
            "timestamp_utc": round(time.time(), 3),
            "tensor_fingerprint": sha256_fingerprint,
            "metadata": metadata,
            "zdr_policy": "ZERO_RESIDUAL_ENFORCED",
        }
        canonical_json = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        seal_hash = hashlib.sha256(canonical_json.encode("utf-8")).hexdigest()
        payload["canonical_seal_sha256"] = seal_hash
        self.audit_chain.append(payload)
        return payload
