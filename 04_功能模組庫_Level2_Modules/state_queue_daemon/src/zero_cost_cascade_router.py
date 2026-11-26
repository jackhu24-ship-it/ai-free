"""
PHANToM Grid - PG-MOD-39: Zero-Cost-First Cascade Router
Enforces execution priority:
  Tier 1: Free Cloud (SSOT Mother Repo) + Local Rust + Local Ollama ($0)
  Tier 2: Local Self-Healing Retry (Up to 2 attempts, $0)
  Tier 3: Paid Cloud API Escalation (ONLY when Local/Free cannot resolve)
Pure ASCII Compliant per Section 3.4.24.
"""
from dataclasses import dataclass
from typing import Any, Dict, Literal

ExecutionTier = Literal["TIER_1_FREE_LOCAL", "TIER_2_LOCAL_RETRY", "TIER_3_PAID_CLOUD_ESCALATION"]


@dataclass
class CascadeDecision:
    tier: ExecutionTier
    target_brain: str
    evict_local_ollama: bool
    escalation_reason: str


class ZeroCostCascadeRouter:
    def __init__(
        self,
        local_token_cap: int = 4096,
        complexity_ceiling: float = 0.80,
        max_local_retries: int = 2,
        vram_warn_gb: float = 48.0,
        daily_paid_call_cap: int = 20,
    ) -> None:
        self.local_token_cap = local_token_cap
        self.complexity_ceiling = complexity_ceiling
        self.max_local_retries = max_local_retries
        self.vram_warn_gb = vram_warn_gb
        self.daily_paid_call_cap = daily_paid_call_cap
        self.paid_calls_today = 0

    def decide_execution_tier(self, task_ctx: Dict[str, Any]) -> CascadeDecision:
        tokens = int(task_ctx.get("estimated_tokens", 1024))
        complexity = float(task_ctx.get("complexity_score", 0.3))
        local_retries = int(task_ctx.get("local_retry_count", 0))
        vram_gb = float(task_ctx.get("current_vram_gb", 12.0))
        ollama_online = bool(task_ctx.get("ollama_online", True))
        force_blind_audit = bool(task_ctx.get("require_cloud_second_opinion", False))

        # Check if Paid Cloud budget is exhausted
        paid_budget_available = self.paid_calls_today < self.daily_paid_call_cap

        # Escalation Condition A: Local VRAM near 48GB warning -> Evict Ollama, offload to Paid Cloud
        if vram_gb >= self.vram_warn_gb and paid_budget_available:
            self.paid_calls_today += 1
            return CascadeDecision(
                tier="TIER_3_PAID_CLOUD_ESCALATION",
                target_brain="PAID_CLOUD_GEMINI",
                evict_local_ollama=True,
                escalation_reason=f"VRAM_PROTECTION_OFFLOAD:{vram_gb}GB>=48.0GB",
            )

        # Escalation Condition B: Local Ollama offline or retries exhausted (>= 2)
        if (not ollama_online or local_retries >= self.max_local_retries) and paid_budget_available:
            self.paid_calls_today += 1
            return CascadeDecision(
                tier="TIER_3_PAID_CLOUD_ESCALATION",
                target_brain="PAID_CLOUD_GEMINI",
                evict_local_ollama=False,
                escalation_reason=f"LOCAL_EXHAUSTED_OR_OFFLINE(retries={local_retries},online={ollama_online})",
            )

        # Escalation Condition C: Exceeds local context/complexity envelope or explicit blind audit
        if (
            tokens > self.local_token_cap
            or complexity >= self.complexity_ceiling
            or force_blind_audit
        ) and paid_budget_available:
            self.paid_calls_today += 1
            return CascadeDecision(
                tier="TIER_3_PAID_CLOUD_ESCALATION",
                target_brain="PAID_CLOUD_GEMINI",
                evict_local_ollama=False,
                escalation_reason=f"ENVELOPE_EXCEEDED(tokens={tokens},complexity={complexity})",
            )

        # Tier 2: Local Self-Healing Retry (1st failure -> retry locally before spending money)
        if local_retries == 1:
            return CascadeDecision(
                tier="TIER_2_LOCAL_RETRY",
                target_brain="LOCAL_RUST_AND_OLLAMA",
                evict_local_ollama=False,
                escalation_reason="LOCAL_SELF_HEALING_RETRY_1_OF_2",
            )

        # Tier 1 (Default 90%+ Cases): Zero-Cost Free Cloud SSOT + Local Rust + Local Ollama
        return CascadeDecision(
            tier="TIER_1_FREE_LOCAL",
            target_brain="FREE_CLOUD_SSOT_PLUS_LOCAL_RUST_OLLAMA",
            evict_local_ollama=False,
            escalation_reason="ZERO_COST_FIRST_NOMINAL_PATH",
        )
