# -*- coding: utf-8 -*-
"""
PHANToM Grid - Track B1 Engine: Three-Tier Zero-Cost-First Token Cascade Dispatcher
Pure ASCII Compliant.
"""
from __future__ import annotations

from typing import Any, Dict
from src.kernels.token_gate_zdr_kernel import TOKEN_TIER1_CEILING, VRAM_WARN_LIMIT_GB


class ZeroCostCascadeDispatcher:
    def __init__(self) -> None:
        self.distilled_cache: Dict[str, str] = {}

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

        # 4. Unlocked within 30-min TTL -> Controlled Tier 3 Execution + Reverse Skill Distillation
        self.distilled_cache[task_signature] = "TIER1_REVERSE_DISTILLED_FROM_TIER3"
        return {
            "selected_tier": "TIER3_PAID_CLOUD_CONTROLLED",
            "cost_usd": 0.002,
            "action": "EXECUTE_PAID_AND_REVERSE_DISTILL",
            "requires_hitl_hold": False,
        }
