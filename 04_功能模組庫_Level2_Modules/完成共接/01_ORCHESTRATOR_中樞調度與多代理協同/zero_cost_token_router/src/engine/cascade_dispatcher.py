# -*- coding: utf-8 -*-
"""
PHANToM Grid - Track B1 Engine: Three-Tier Zero-Cost-First Token Cascade Dispatcher
Pure ASCII Compliant.
"""
from __future__ import annotations

from typing import Any, Dict
from src.kernels.token_gate_zdr_kernel import TOKEN_TIER1_CEILING, VRAM_WARN_LIMIT_GB


class ZeroCostCascadeDispatcher:
    def __init__(self, max_consecutive_paid_turns: int = 2) -> None:
        self.distilled_cache: Dict[str, str] = {}
        self.max_consecutive_paid_turns: int = max(1, int(max_consecutive_paid_turns))
        self.consecutive_paid_turns: int = 0

    def reset_paid_brake(self) -> None:
        self.consecutive_paid_turns = 0

    def route_task(
        self,
        task_signature: str,
        prompt_tokens: int,
        complexity_score: float,
        vram_gb: float,
        retry_count: int,
        paid_vault_unlocked: bool,
        paid_ttl_remaining_sec: float = 0.0,
    ) -> Dict[str, Any]:
        # 1. Pre-ZDR Distilled Skill Fast-Path ($0)
        if task_signature in self.distilled_cache:
            self.consecutive_paid_turns = 0
            return {
                "selected_tier": "TIER1_DISTILLED_CACHE_HIT",
                "cost_usd": 0.0,
                "action": "EXECUTE_LOCAL_ZERO_COST",
                "requires_hitl_hold": False,
            }

        # 2. Check if task fits Tier 1 / Tier 2 Zero-Cost Envelope
        needs_escalation = (
            retry_count >= 2
            or (prompt_tokens > TOKEN_TIER1_CEILING and complexity_score >= 0.80)
            or vram_gb >= VRAM_WARN_LIMIT_GB
        )

        if not needs_escalation:
            self.consecutive_paid_turns = 0
            tier = "TIER2_LOCAL_SELF_HEAL" if retry_count == 1 else "TIER1_FREE_LOCAL_RUST_OLLAMA"
            self.distilled_cache[task_signature] = tier
            return {
                "selected_tier": tier,
                "cost_usd": 0.0,
                "action": "EXECUTE_LOCAL_ZERO_COST",
                "requires_hitl_hold": False,
            }

        # 3. Escalation Requested -> Enforce Physical Paid Cloud Vault Lock
        if not paid_vault_unlocked or paid_ttl_remaining_sec <= 0.0:
            return {
                "selected_tier": "TIER3_BLOCKED_BY_PAID_LOCK",
                "cost_usd": 0.0,
                "action": "HOLD_AT_8PCT_SOVEREIGN_HUD_GATE",
                "requires_hitl_hold": True,
            }

        # 4. Rule 277 Auto-Brake: Consecutive Paid-Turn Circuit Breaker (Auto Snap-Back to Free Local Tier)
        if self.consecutive_paid_turns >= self.max_consecutive_paid_turns:
            return {
                "selected_tier": "TIER3_AUTO_BRAKE_SNAPBACK",
                "cost_usd": 0.0,
                "action": "AUTO_SNAPBACK_TO_LOCAL_FREE_TIER",
                "requires_hitl_hold": True,
                "consecutive_paid_turns": self.consecutive_paid_turns,
            }

        # 5. Unlocked within TTL -> Controlled 1-Turn Lease + Reverse Skill Distillation
        self.consecutive_paid_turns += 1
        self.distilled_cache[task_signature] = "TIER1_REVERSE_DISTILLED_FROM_TIER3"
        return {
            "selected_tier": "TIER3_PAID_CLOUD_CONTROLLED",
            "cost_usd": 0.002,
            "action": "EXECUTE_PAID_AND_REVERSE_DISTILL",
            "requires_hitl_hold": False,
            "lease_mode": "SINGLE_TURN_AUTO_SNAPBACK",
            "consecutive_paid_turns": self.consecutive_paid_turns,
        }
