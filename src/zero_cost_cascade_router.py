"""
PHANToM Grid - PG-MOD-39: Zero-Cost-First Cascade Router (v2.0-SOVEREIGN-LOCKED)
Enforces execution priority per Rule 174 & Rule 214 & Rule 217:
  Tier 1: Free Cloud SSOT + Local Rust + Local Ollama ($0.00)
  Tier 2: Local Self-Healing Retry (Up to 2 attempts, $0.00)
  Tier 3: Paid Cloud API Escalation (STRICTLY LOCKED unless Supreme Sovereign explicitly authorizes)

Pure ASCII Compliant per Section 3.4.24.
"""
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Literal

ExecutionTier = Literal[
    "TIER_1_FREE_LOCAL",
    "TIER_2_LOCAL_RETRY",
    "TIER_3_PAID_CLOUD_ESCALATION",
    "TIER_BLOCK_AWAITING_COMMANDER_AUTH",
    "TIER_HALT_ALL_AWAITING_COMMANDER_RECOVERY",
]


@dataclass
class CascadeDecision:
    tier: ExecutionTier
    target_brain: str
    evict_local_ollama: bool
    escalation_reason: str
    requires_commercial_token: bool = False
    halt_all_workflows: bool = False


class ZeroCostCascadeRouter:
    """
    Sovereign Zero-Cost-First Cascade Router.
    Default state: Paid Cloud is HARD-LOCKED ($0 spent).
    Micro-Quota Breakpoint: Even when authorized, Paid Cloud calls must be strictly < 200 tokens.
    Any Paid Cloud request >= 200 tokens IMMEDIATELY HALTS ALL WORKFLOWS until Commander recovery.
    """

    def __init__(
        self,
        local_token_cap: int = 4096,
        complexity_ceiling: float = 0.80,
        max_local_retries: int = 2,
        vram_warn_gb: float = 48.0,
        daily_paid_call_cap: int = 20,
        paid_cloud_enabled: bool = False,  # Default HARD-LOCKED per Rule 174 & Rule 274
        token_hard_breakpoint: int = 200,
        fuse_path: str | None = None,
    ) -> None:
        self.local_token_cap = local_token_cap
        self.complexity_ceiling = complexity_ceiling
        self.max_local_retries = max_local_retries
        self.vram_warn_gb = vram_warn_gb
        self.daily_paid_call_cap = daily_paid_call_cap
        self.token_hard_breakpoint = token_hard_breakpoint
        self.max_tokens_per_paid_call = token_hard_breakpoint - 1  # Strictly < 200
        self.daily_paid_token_cap = 2000
        self.paid_tokens_today = 0
        self.paid_calls_today = 0
        self.paid_cloud_enabled = paid_cloud_enabled
        self.workflow_halted = False
        self.fuse_path = (
            Path(fuse_path)
            if fuse_path
            else Path(__file__).resolve().parent.parent / "config" / "paid_cloud_api_fuse.json"
        )
        self.brain_state_path = self.fuse_path.parent / "active_brain_state.json"

    def _is_paid_cloud_brain_active(self, task_ctx: Dict[str, Any] | None = None) -> bool:
        """Token limit is fully lifted ONLY when Commander switches active brain to Brain 5 (Paid Cloud)."""
        if task_ctx and "active_brain" in task_ctx:
            try:
                return int(task_ctx["active_brain"]) == 5
            except Exception:
                return False
        if not self.brain_state_path.exists():
            return False
        try:
            st = json.loads(self.brain_state_path.read_text(encoding="utf-8"))
            return int(st.get("active_brain", 0)) == 5
        except Exception:
            return False

    def _load_fuse_state(self) -> Dict[str, Any]:
        if not self.fuse_path.exists():
            return {}
        try:
            return json.loads(self.fuse_path.read_text(encoding="utf-8"))
        except Exception:
            return {"status": "TRIPPED", "paid_cloud_api_allowed": False}

    def _trip_halt_all_breakpoint(self, tokens: int, persist: bool = False) -> CascadeDecision:
        self.workflow_halted = True
        if persist and self.fuse_path.exists():
            try:
                data = self._load_fuse_state()
                data["breakpoint_tripped"] = True
                data["status"] = "TRIPPED"
                data["paid_cloud_api_fuse"] = "TRIPPED"
                data["paid_cloud_api_allowed"] = False
                data["reason"] = f"TOKEN_BREAKPOINT_BREACH_{tokens}_HALT_ALL"
                self.fuse_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            except Exception:
                pass
        return CascadeDecision(
            tier="TIER_HALT_ALL_AWAITING_COMMANDER_RECOVERY",
            target_brain="HUMAN_COMMANDER_STOP_ALL",
            evict_local_ollama=True,
            escalation_reason=(
                f"PAID_CLOUD_TOKEN_BREAKPOINT_BREACH:{tokens}>={self.token_hard_breakpoint}"
                "_HALT_ALL_WORKFLOWS_WAIT_COMMANDER"
            ),
            requires_commercial_token=True,
            halt_all_workflows=True,
        )

    def recover_from_breakpoint(self, commander_verified: bool = False) -> bool:
        """Manual recovery gate: ONLY Supreme Sovereign Jack Hu can clear a Halt-All latch."""
        if not commander_verified:
            return False
        self.workflow_halted = False
        if self.fuse_path.exists():
            try:
                data = self._load_fuse_state()
                data["breakpoint_tripped"] = False
                self.fuse_path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            except Exception:
                pass
        return True

    def authorize_commercial_token(self, authorized: bool = True) -> None:
        """Explicit authorization gate per Supreme Sovereign Order (Rule 174)."""
        self.paid_cloud_enabled = authorized

    def decide_execution_tier(self, task_ctx: Dict[str, Any]) -> CascadeDecision:
        fuse_state = self._load_fuse_state()
        breakpoint_limit = int(fuse_state.get("token_hard_breakpoint", self.token_hard_breakpoint))
        self.token_hard_breakpoint = breakpoint_limit
        self.max_tokens_per_paid_call = breakpoint_limit - 1

        # Latch Check FIRST: If Halt-All breakpoint was tripped, stop ALL workflows until Commander recovers
        if self.workflow_halted or bool(fuse_state.get("breakpoint_tripped", False)):
            self.workflow_halted = True
            return CascadeDecision(
                tier="TIER_HALT_ALL_AWAITING_COMMANDER_RECOVERY",
                target_brain="HUMAN_COMMANDER_STOP_ALL",
                evict_local_ollama=True,
                escalation_reason="HALT_ALL_LATCH_ACTIVE_AWAITING_COMMANDER_RECOVERY",
                requires_commercial_token=True,
                halt_all_workflows=True,
            )

        tokens = int(task_ctx.get("estimated_tokens", 1024))
        complexity = float(task_ctx.get("complexity_score", 0.3))
        local_retries = int(task_ctx.get("local_retry_count", 0))
        vram_gb = float(task_ctx.get("current_vram_gb", 12.0))
        ollama_online = bool(task_ctx.get("ollama_online", True))
        force_blind_audit = bool(task_ctx.get("require_cloud_second_opinion", False))
        persist_breach = bool(task_ctx.get("persist_breach_latch", False))

        # Check explicit Sovereign order in context
        sovereign_auth = bool(
            task_ctx.get("commercial_token_authorized", False)
            or self.paid_cloud_enabled
        )

        # Rule 228 & Rule 274: Physical hard-lock + fuse file check
        # Unrestricted token limit ONLY when Commander explicitly switches to Brain 5 (Paid Cloud)
        paid_brain_5_active = self._is_paid_cloud_brain_active(task_ctx)
        phantom_lock = os.environ.get("PHANTOM_LOCK_PAID_CLOUD") == "1"
        has_api_key = bool(os.environ.get("GEMINI_API_KEY"))
        fuse_locked = (
            (str(fuse_state.get("status", "TRIPPED")).upper() == "TRIPPED"
             or not bool(fuse_state.get("paid_cloud_api_allowed", False)))
            and not paid_brain_5_active
        )
        physical_locked = phantom_lock or not has_api_key or fuse_locked

        # Check if Paid Cloud budget is available:
        # - Brain 5 (Paid Cloud): token limit fully lifted
        # - Non-Brain-5: strictly < 200 tokens micro-quota only
        token_within_limit = paid_brain_5_active or (tokens < self.token_hard_breakpoint)
        daily_within_limit = paid_brain_5_active or (
            self.paid_calls_today < self.daily_paid_call_cap
            and (self.paid_tokens_today + tokens) <= self.daily_paid_token_cap
        )
        paid_budget_available = (
            daily_within_limit
            and token_within_limit
            and (sovereign_auth or paid_brain_5_active)
            and not physical_locked
        )

        def _handle_paid_escalation(reason: str, evict_ollama: bool) -> CascadeDecision:
            # Hard Breakpoint (Non-Brain-5): Any Paid Cloud attempt >= 200 tokens HALTS ALL WORKFLOWS immediately
            if not paid_brain_5_active and sovereign_auth and tokens >= self.token_hard_breakpoint:
                return self._trip_halt_all_breakpoint(tokens, persist=persist_breach)
            if paid_budget_available:
                self.paid_calls_today += 1
                self.paid_tokens_today += tokens
                mode_tag = (
                    "BRAIN5_UNRESTRICTED_OK"
                    if paid_brain_5_active
                    else f"MICRO_QUOTA_OK:{tokens}<{self.token_hard_breakpoint}"
                )
                return CascadeDecision(
                    tier="TIER_3_PAID_CLOUD_ESCALATION",
                    target_brain="PAID_CLOUD_GEMINI",
                    evict_local_ollama=evict_ollama,
                    escalation_reason=f"{reason}|{mode_tag}",
                    requires_commercial_token=True,
                )
            return CascadeDecision(
                tier="TIER_BLOCK_AWAITING_COMMANDER_AUTH",
                target_brain="HUMAN_COMMANDER",
                evict_local_ollama=evict_ollama,
                escalation_reason=f"{reason}_BLOCKED_PAID_LOCKED_OR_BUDGET",
                requires_commercial_token=True,
            )

        # Escalation Condition A: Local VRAM near 48GB warning
        if vram_gb >= self.vram_warn_gb:
            return _handle_paid_escalation(f"VRAM_PROTECTION_OFFLOAD:{vram_gb}GB>=48.0GB", True)

        # Escalation Condition B: Local Ollama offline or retries exhausted (>= 2)
        if not ollama_online or local_retries >= self.max_local_retries:
            return _handle_paid_escalation(
                f"LOCAL_EXHAUSTED_OR_OFFLINE(retries={local_retries},online={ollama_online})",
                False,
            )

        # Escalation Condition C: Exceeds local context/complexity envelope or explicit blind audit
        if (
            tokens > self.local_token_cap
            or complexity >= self.complexity_ceiling
            or force_blind_audit
        ):
            return _handle_paid_escalation(
                f"ENVELOPE_EXCEEDED(tokens={tokens},complexity={complexity})",
                False,
            )

        # Tier 2: Local Self-Healing Retry (1st failure -> retry locally before spending money)
        if local_retries == 1:
            return CascadeDecision(
                tier="TIER_2_LOCAL_RETRY",
                target_brain="LOCAL_RUST_AND_OLLAMA",
                evict_local_ollama=False,
                escalation_reason="LOCAL_SELF_HEALING_RETRY_1_OF_2",
                requires_commercial_token=False,
            )

        # Tier 1 (Default 90%+ Cases): Zero-Cost Free Cloud SSOT + Local Rust + Local Ollama
        return CascadeDecision(
            tier="TIER_1_FREE_LOCAL",
            target_brain="FREE_CLOUD_SSOT_PLUS_LOCAL_RUST_OLLAMA",
            evict_local_ollama=False,
            escalation_reason="ZERO_COST_FIRST_NOMINAL_PATH",
            requires_commercial_token=False,
        )
