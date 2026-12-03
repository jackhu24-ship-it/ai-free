from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional
from module_kernel import (
    AgentDesktopAXCoreKernelV3,
    ExecutionResultV3,
    TreeDiffVerificationError,
)


class TieredSchedulerV3:
    # V3 三階算力分流排程器：
    # Tier 1 (0 Token Macro 巨集) -> Tier 2 (Free Cloud / Ollama 意圖或視覺) -> Tier 3 (Paid Cloud 排錯升級)
    def __init__(self, max_diff_retries: int = 2) -> None:
        self.max_diff_retries = max_diff_retries
        self.diff_failure_streak = 0
        self.current_tier = "RUST_ZERO_TOKEN_MACRO"

    def select_tier(self, macro_available: bool, is_unlabeled_canvas: bool = False) -> str:
        if self.diff_failure_streak >= self.max_diff_retries:
            self.current_tier = "PAID_CLOUD"
            return "PAID_CLOUD"

        if macro_available and self.diff_failure_streak == 0:
            self.current_tier = "RUST_ZERO_TOKEN_MACRO"
            return "RUST_ZERO_TOKEN_MACRO"

        if is_unlabeled_canvas or not macro_available:
            self.current_tier = "FREE_CLOUD_OR_OLLAMA"
            return "FREE_CLOUD_OR_OLLAMA"

        self.current_tier = "RUST_ZERO_TOKEN_MACRO"
        return "RUST_ZERO_TOKEN_MACRO"

    def record_diff_result(self, success: bool) -> None:
        if success:
            self.diff_failure_streak = 0
            self.current_tier = "RUST_ZERO_TOKEN_MACRO"
        else:
            self.diff_failure_streak += 1


def register_to_orchestrator(
    registry: Dict[str, Callable[..., Any]],
    kernel_kwargs: Optional[Dict[str, Any]] = None,
) -> AgentDesktopAXCoreKernelV3:
    kw = dict(kernel_kwargs or {})
    kernel = AgentDesktopAXCoreKernelV3(**kw)
    scheduler = TieredSchedulerV3()

    def step_hook(payload: Dict[str, Any], **kwargs: Any) -> Dict[str, Any]:
        task_id = payload.get("task_id", "default_task")
        window_id = payload.get("window_id", "HWND_001")
        raw_tree = payload.get("accessibility_tree", {})
        target_tag = payload.get("target_tag", None)
        action_type = payload.get("action_type", "click")
        action_value = payload.get("action_value", None)
        manual_confirm = payload.get("manual_confirm", False)
        simulated_next_tree = payload.get("simulated_next_tree", None)
        simulated_vram_gb = kwargs.get("simulated_vram_gb", None)

        # 查詢排程層級
        has_macro = bool(kernel.macro_registry.get_macro(task_id))
        tier = scheduler.select_tier(
            macro_available=has_macro,
            is_unlabeled_canvas=payload.get("is_unlabeled_canvas", False),
        )

        try:
            res: ExecutionResultV3 = kernel.execute_window_task(
                task_id=task_id,
                window_id=window_id,
                raw_tree=raw_tree,
                target_tag=target_tag,
                action_type=action_type,
                action_value=action_value,
                manual_confirm=manual_confirm,
                simulated_next_tree=simulated_next_tree,
                simulated_vram_gb=simulated_vram_gb,
            )
            scheduler.record_diff_result(success=True)
            return {
                "window_id": res.window_id,
                "executed_tag": res.executed_tag,
                "dispatch_pattern": res.dispatch_pattern,
                "macro_hit": res.macro_hit,
                "token_cost": res.token_cost,
                "tree_diff_verified": res.tree_diff_verified,
                "diff_changes": res.diff_changes,
                "status_code": res.status_code,
                "active_tier": tier,
                "pii_redacted_count": res.pii_redacted_count,
                "vram_peak_gb": res.vram_peak_gb,
                "zdr_fingerprint": res.zdr_fingerprint,
                "weakref_alive": res.weakref_alive,
            }
        except TreeDiffVerificationError:
            scheduler.record_diff_result(success=False)
            raise

    registry["mod_agent_desktop_ax_core"] = step_hook
    return kernel
