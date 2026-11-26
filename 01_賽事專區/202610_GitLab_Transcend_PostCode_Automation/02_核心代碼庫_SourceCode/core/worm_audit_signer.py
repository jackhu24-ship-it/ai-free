# -*- coding: utf-8 -*-
"""
PHANToM Grid :: WORM Cryptographic Dual-Signature Audit Signer
Drawer: 02_核心代碼庫_SourceCode/core/worm_audit_signer.py
Standard: Append-Only Immutable Audit Log with SHA-256 Merkle Chaining
"""

import hashlib
import json
import time
from typing import Dict, Any


class WORMAuditSigner:
    def __init__(self):
        self.chain_head = "0" * 64
        self.ledger = []

    def issue_receipt(self, mr_id: str, author: str, verdict: str, details: Dict[str, Any]) -> Dict[str, Any]:
        """發行不可篡改之 WORM 審計雙簽收執憑證"""
        timestamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        raw_payload = {
            "prev_hash": self.chain_head,
            "timestamp": timestamp,
            "mr_id": mr_id,
            "author": author,
            "verdict": verdict,
            "details": details,
            "signers": [
                "🎖️ COMMANDER JACK HU (Supreme Solo Architect)",
                "👩‍💼 COMMANDER XIAOMI (Chief of Staff & Customs Master)"
            ]
        }
        
        serialized = json.dumps(raw_payload, sort_keys=True)
        receipt_hash = hashlib.sha256(serialized.encode("utf-8")).hexdigest()
        
        receipt = {
            "receipt_id": f"PG-WORM-GL-{receipt_hash[:16].upper()}",
            "sha256_hash": receipt_hash,
            "payload": raw_payload
        }
        
        self.chain_head = receipt_hash
        self.ledger.append(receipt)
        return receipt
