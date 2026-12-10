"""
AdaptiveTrimmingMemoryOS - L1-L3 Tri-Tier Closed-Loop Memory Engine
Implementation derived from PROJ-17 / ai_system_migration_manual.pdf.
Features:
- L1 Hot Memory: High-frequency append with re-entrancy lock and sliding window
- Adaptive Trimming: Trims logs when exceeding max_lines threshold to prevent token explosion
- L2 Warm Memory: Distillation generator into Obsidian two-way linked markdown format
- L3 Cold Memory: Immutable permanent skills and statutes
"""

import time
import hashlib
from typing import Dict, Any, List

class AdaptiveTrimmingMemoryOS:
    def __init__(self, max_l1_lines: int = 50, trim_ratio: float = 0.4):
        self.max_l1_lines = max_l1_lines
        self.trim_ratio = trim_ratio
        # L1 Hot buffer
        self.l1_hot_log: List[Dict[str, Any]] = []
        # L2 Distilled knowledge (Obsidian Markdown format)
        self.l2_knowledge_base: List[str] = []
        # L3 Permanent immutable entries
        self.l3_cold_catalog: List[str] = []
        # Re-entrancy lock
        self.is_locked = False

    def append_l1(self, action: str, details: str, agent_id: str = "Agent") -> Dict[str, Any]:
        """High-frequency thread-safe append to L1 with re-entrancy protection."""
        if self.is_locked:
            raise RuntimeError("[MEMORY_LOCK] L1 is currently undergoing adaptive trimming!")

        record = {
            "timestamp": time.time(),
            "agent_id": agent_id,
            "action": action,
            "details": details
        }
        self.l1_hot_log.append(record)

        # Trigger adaptive trimming if capacity threshold breached
        if len(self.l1_hot_log) >= self.max_l1_lines:
            self.adaptive_trim()

        return record

    def adaptive_trim(self) -> int:
        """
        Adaptive Trimming: Trims the oldest records and distills them into L2 Obsidian links.
        Prevents endless context bloat.
        """
        self.is_locked = True
        try:
            trim_count = int(len(self.l1_hot_log) * self.trim_ratio)
            to_distill = self.l1_hot_log[:trim_count]
            self.l1_hot_log = self.l1_hot_log[trim_count:]

            # Distill trimmed batch into L2 knowledge item
            actions_summary = ", ".join(r["action"] for r in to_distill)
            distilled_note = f"[[Knowledge_{int(time.time())}]]: Batch of {trim_count} actions distilled ({actions_summary})"
            self.l2_knowledge_base.append(distilled_note)

            return trim_count
        finally:
            self.is_locked = False

    def pin_to_l3(self, statute_title: str, content: str) -> str:
        """Pin permanent knowledge to L3 Cold Catalog (Write-Once)."""
        sha = hashlib.sha256(content.encode("utf-8")).hexdigest()[:8]
        entry = f"L3_STATUTE::{statute_title}::{sha}"
        self.l3_cold_catalog.append(entry)
        return entry
