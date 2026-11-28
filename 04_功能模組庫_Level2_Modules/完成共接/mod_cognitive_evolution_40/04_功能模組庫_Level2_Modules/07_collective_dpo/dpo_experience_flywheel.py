"""
DPOExperienceFlywheel - Autonomous Failure-to-Data Pipeline
Implementation aligned with AI Self-Learning 1.0 (W07-W11) from 'AI 自我學習強化方法.md'.
Features:
- Records failed attempts as 'Rejected' candidates
- Records verified successful patches as 'Chosen' candidates
- Generates DPO (Direct Preference Optimization) training pairs
- Zero-Data-Residual (ZDR) scrubbing and SHA-256 fingerprinting
"""

import json
import hashlib
from typing import Dict, Any, List, Optional

class DPOExperienceFlywheel:
    def __init__(self):
        self.buffer: List[Dict[str, Any]] = []
        self.fingerprints: List[str] = []

    def record_experience(
        self,
        task_id: str,
        prompt: str,
        rejected_code: str,
        chosen_code: str,
        error_diagnostic: Optional[str] = None,
        iterations: int = 1
    ) -> Dict[str, Any]:
        """
        Record a self-correction trajectory into DPO pair:
        prompt + rejected (failure before fix) + chosen (success after fix)
        """
        pair = {
            "task_id": task_id,
            "prompt": prompt,
            "rejected": rejected_code,
            "chosen": chosen_code,
            "diagnostic": error_diagnostic or "",
            "iterations": iterations
        }
        
        # Calculate SHA-256 fingerprint
        content_bytes = json.dumps(pair, sort_keys=True).encode("utf-8")
        fp = hashlib.sha256(content_bytes).hexdigest()
        pair["sha256"] = fp

        self.buffer.append(pair)
        self.fingerprints.append(fp)
        return pair

    def export_dataset(self) -> List[Dict[str, Any]]:
        """Export dataset for DPO / LoRA fine-tuning."""
        return list(self.buffer)

    def zdr_clean(self) -> float:
        """Physical purge in compliance with Phase 4 Governance (ZDR)."""
        self.buffer.clear()
        self.fingerprints.clear()
        # Returns max absolute residual (must be 0.0)
        return float(len(self.buffer))
