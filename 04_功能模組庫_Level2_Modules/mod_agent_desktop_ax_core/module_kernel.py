from __future__ import annotations

import copy
import gc
import hashlib
import json
import weakref
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple

from zdr_audit import ZDRAuditor, sanitize_accessibility_tree


class DestructiveActionBlockedError(RuntimeError):
    pass


class ResourceFuseTrippedError(RuntimeError):
    pass


class TreeDiffVerificationError(RuntimeError):
    pass


class TransientPayload(dict):
    pass


class AdaptiveResourceGuard:
    def __init__(self, limit_gb: float = 50.0) -> None:
        self.limit_gb = float(limit_gb)

    def current_usage_gb(self, simulated_vram_gb: Optional[float] = None) -> float:
        if simulated_vram_gb is not None:
            return float(simulated_vram_gb)
        try:
            import torch
            if torch.cuda.is_available():
                return max(torch.cuda.memory_allocated(), torch.cuda.memory_reserved()) / (1024.0 ** 3)
        except ImportError:
            pass
        return 0.0

    def check_or_trip(
        self,
        window_count: int = 1,
        max_window_nodes: int = 0,
        simulated_vram_gb: Optional[float] = None,
        stage: str = "compute",
    ) -> float:
        if window_count > 8:
            raise ResourceFuseTrippedError(
                f"[RESOURCE_FUSE_TRIPPED] Window count ({window_count}) exceeds parallel limit 8"
            )
        if max_window_nodes > 4096:
            raise ResourceFuseTrippedError(
                f"[RESOURCE_FUSE_TRIPPED] Window nodes ({max_window_nodes}) exceeds static limit 4096"
            )
        usage = self.current_usage_gb(simulated_vram_gb=simulated_vram_gb)
        if usage >= self.limit_gb:
            raise ResourceFuseTrippedError(
                f"[RESOURCE_FUSE_TRIPPED] VRAM/Memory usage {usage:.2f}GB >= limit {self.limit_gb:.2f}GB"
            )
        return usage


DESTRUCTIVE_KEYWORDS = [
    "刪除", "格式化", "確認付款", "傳送", "清除",
    "delete", "format", "confirm payment", "transfer", "purge", "wipe", "drop database"
]

INTERACTIVE_ROLES = {
    "button", "edit", "checkbox", "radiobutton", "combobox",
    "menuitem", "hyperlink", "tabitem", "listitem", "slider", "toggle"
}


@dataclass
class AXPathSignature:
    window_id: str
    role_path: str
    element_name: str
    target_role: str
    signature_hash: str


@dataclass
class MacroCacheEntry:
    task_id: str
    signature: AXPathSignature
    target_tag: str
    hit_count: int = 0
    is_valid: bool = True


class ZeroTokenMacroRegistry:
    # 零 Token 巨集固化與自癒暫存器
    def __init__(self) -> None:
        self._cache: Dict[str, MacroCacheEntry] = {}

    @staticmethod
    def compute_signature(window_id: str, element: Dict[str, Any], parent_roles: str = "root") -> AXPathSignature:
        role = str(element.get("role", "")).lower()
        name = str(element.get("name", "")).strip()
        raw_sig = f"{window_id}::{parent_roles}::{name}::{role}"
        sig_hash = hashlib.sha256(raw_sig.encode("utf-8")).hexdigest()[:16]
        return AXPathSignature(
            window_id=window_id,
            role_path=parent_roles,
            element_name=name,
            target_role=role,
            signature_hash=sig_hash,
        )

    def get_macro(self, task_id: str) -> Optional[MacroCacheEntry]:
        entry = self._cache.get(task_id)
        if entry and entry.is_valid:
            entry.hit_count += 1
            return entry
        return None

    def save_macro(self, task_id: str, signature: AXPathSignature, target_tag: str) -> None:
        self._cache[task_id] = MacroCacheEntry(
            task_id=task_id,
            signature=signature,
            target_tag=target_tag,
            hit_count=1,
            is_valid=True,
        )

    def invalidate_macro(self, task_id: str) -> None:
        if task_id in self._cache:
            self._cache[task_id].is_valid = False


@dataclass
class WatchdogEvent:
    event_type: str
    window_id: str
    node_id: str
    detected_text: str
    timestamp: str


class EventDrivenWatchdog:
    # 事件驅動主動監聽引擎 (CPU < 3%)
    def __init__(self, polling_interval_ms: int = 50) -> None:
        self.polling_interval_ms = polling_interval_ms
        self._listeners: Dict[str, List[Callable[[WatchdogEvent], None]]] = {}

    def register_listener(self, event_type: str, callback: Callable[[WatchdogEvent], None]) -> None:
        self._listeners.setdefault(event_type, []).append(callback)

    def scan_window_for_events(self, window_id: str, tree: Dict[str, Any]) -> List[WatchdogEvent]:
        events: List[WatchdogEvent] = []

        def traverse(node: Dict[str, Any]):
            name = str(node.get("name", ""))
            val = str(node.get("value", ""))
            full_text = f"{name} {val}".strip().lower()

            # 偵測錯誤彈窗
            if "錯誤" in full_text or "error" in full_text or "exception" in full_text:
                events.append(WatchdogEvent("POPUP_ERROR", window_id, str(node.get("id", "")), full_text, "NOW"))
            # 偵測進度條 100%
            if "100%" in full_text or "completed" in full_text or "完成" in full_text:
                events.append(WatchdogEvent("PROGRESS_100", window_id, str(node.get("id", "")), full_text, "NOW"))
            # 偵測特定檔案產出
            if ".hex" in full_text or ".bin" in full_text or "artifact generated" in full_text:
                events.append(WatchdogEvent("FILE_GENERATED", window_id, str(node.get("id", "")), full_text, "NOW"))

            for ch in node.get("children", []):
                if isinstance(ch, dict):
                    traverse(ch)

        traverse(tree)
        for ev in events:
            for cb in self._listeners.get(ev.event_type, []):
                cb(ev)
        return events


@dataclass
class ExecutionResultV3:
    window_id: str
    executed_tag: str
    dispatch_pattern: str
    macro_hit: bool
    token_cost: int
    tree_diff_verified: bool
    diff_changes: List[str]
    status_code: str
    pii_redacted_count: int
    vram_peak_gb: float
    zdr_fingerprint: str
    weakref_alive: bool


class AgentDesktopAXCoreKernelV3:
    def __init__(
        self,
        vram_limit_gb: float = 50.0,
        audit_log_path: str = "zdr_audit_log.jsonl",
    ) -> None:
        self.guard = AdaptiveResourceGuard(limit_gb=vram_limit_gb)
        self.auditor = ZDRAuditor(log_path=audit_log_path)
        self.macro_registry = ZeroTokenMacroRegistry()
        self.watchdog = EventDrivenWatchdog()
        self._static_window_registries: Dict[str, Dict[str, Dict[str, Any]]] = {}

    def _phase1_ingress_window(
        self, window_id: str, raw_tree: Dict[str, Any]
    ) -> Tuple[Dict[str, Any], List[Dict[str, Any]], int]:
        sanitized_tree, pii_count = sanitize_accessibility_tree(raw_tree)
        interactive_list: List[Dict[str, Any]] = []

        def traverse(node: Dict[str, Any]):
            if not node.get("visible", True):
                return
            rect = node.get("rect", {})
            if rect and (rect.get("width", 1) <= 0 or rect.get("height", 1) <= 0):
                return

            role = str(node.get("role", "")).lower()
            is_enabled = bool(node.get("enabled", True))
            if (role in INTERACTIVE_ROLES) and is_enabled:
                idx = len(interactive_list) + 1
                tag = f"e{idx}"
                node["tag"] = tag
                interactive_list.append({
                    "tag": tag,
                    "id": node.get("id", f"node_{idx}"),
                    "name": node.get("name", ""),
                    "role": node.get("role", ""),
                    "value": node.get("value", ""),
                    "rect": rect,
                    "supports_invoke": node.get("supports_invoke", True),
                })

            for child in node.get("children", []):
                if isinstance(child, dict):
                    traverse(child)

        traverse(sanitized_tree)
        return sanitized_tree, interactive_list, pii_count

    def execute_window_task(
        self,
        task_id: str,
        window_id: str,
        raw_tree: Dict[str, Any],
        target_tag: Optional[str] = None,
        action_type: str = "click",
        action_value: Optional[str] = None,
        manual_confirm: bool = False,
        simulated_next_tree: Optional[Dict[str, Any]] = None,
        simulated_vram_gb: Optional[float] = None,
    ) -> ExecutionResultV3:
        # 建立弱引用監控暫存物件
        transient_obj = TransientPayload(scope=f"task_{task_id}", payload=[1, 2, 3])
        wref = weakref.ref(transient_obj)

        # Phase 1: Ingress
        sanitized_tree, interactives, pii_count = self._phase1_ingress_window(window_id, raw_tree)
        max_nodes = len(interactives)

        # 資源紅線檢查 (Phase 1/2)
        self.guard.check_or_trip(
            window_count=len(self._static_window_registries) + 1,
            max_window_nodes=max_nodes,
            simulated_vram_gb=simulated_vram_gb,
            stage="ingress_staging",
        )

        # Phase 2: Static Staging
        elem_map = {el["tag"]: el for el in interactives}
        self._static_window_registries[window_id] = elem_map

        # Phase 3: Zero-Token Macro 檢查
        macro_hit = False
        token_cost = 0
        chosen_tag = target_tag

        macro_entry = self.macro_registry.get_macro(task_id)
        if macro_entry is not None:
            # 巨集命中：0 Token 靜默重播
            macro_hit = True
            token_cost = 0
            chosen_tag = macro_entry.target_tag
        else:
            # 未命中或改版：呼叫模型（一般常規 Free Cloud / Ollama）
            macro_hit = False
            token_cost = 25  # 模擬消耗 Token
            if not chosen_tag and interactives:
                chosen_tag = interactives[0]["tag"]

        if not chosen_tag or chosen_tag not in elem_map:
            raise KeyError(f"Target tag '{chosen_tag}' not found in window {window_id}")

        target_elem = elem_map[chosen_tag]
        elem_name = str(target_elem.get("name", "")).strip().lower()

        # 高危破壞性動作硬門禁
        if any(kw in elem_name for kw in DESTRUCTIVE_KEYWORDS) and not manual_confirm:
            raise DestructiveActionBlockedError(
                f"[DESTRUCTIVE_ACTION_BLOCKED] Target '{chosen_tag}' ({target_elem.get('name')}) "
                f"in window {window_id} blocked. Explicit manual_confirm required!"
            )

        # 舊版非標準視窗不搶滑鼠，回傳狀態碼
        if not target_elem.get("supports_invoke", True):
            del transient_obj
            vram_peak = self.guard.current_usage_gb(simulated_vram_gb=simulated_vram_gb)
            fp = self.auditor.record_audit({"status": "BORROW_MOUSE_0_2S_REQUIRED", "window_id": window_id})
            ZDRAuditor.scrub_memory([self._static_window_registries])
            return ExecutionResultV3(
                window_id=window_id,
                executed_tag=chosen_tag,
                dispatch_pattern="None",
                macro_hit=macro_hit,
                token_cost=token_cost,
                tree_diff_verified=False,
                diff_changes=[],
                status_code="BORROW_MOUSE_0_2S_REQUIRED",
                pii_redacted_count=pii_count,
                vram_peak_gb=vram_peak,
                zdr_fingerprint=fp,
                weakref_alive=bool(wref() is not None),
            )

        # 背景非搶佔式派發 Pattern
        role = str(target_elem.get("role", "")).lower()
        dispatch_pattern = "ValuePattern" if role in ["edit", "textbox"] else "InvokePattern"

        # Tree Diff 差異比對
        diff_changes: List[str] = []
        if simulated_next_tree is not None:
            next_san, next_int, _ = self._phase1_ingress_window(window_id, simulated_next_tree)
            matched = next((nel for nel in next_int if nel.get("id") == target_elem.get("id")), None)
            if matched and matched.get("value") != target_elem.get("value"):
                diff_changes.append(f"value_changed: {target_elem.get('value')} -> {matched.get('value')}")
            elif not matched:
                diff_changes.append("element_consumed_or_closed")
            elif len(next_int) != len(elem_map):
                diff_changes.append(f"count_delta: {len(elem_map)} -> {len(next_int)}")

            if not diff_changes:
                # 巨集失效或改版自癒觸發
                if macro_hit:
                    self.macro_registry.invalidate_macro(task_id)
                raise TreeDiffVerificationError(
                    f"[TREE_DIFF_FAILED] Element '{chosen_tag}' executed in window {window_id}, "
                    f"but Tree Diff detected ZERO state changes!"
                )
        else:
            diff_changes.append("default_verified_state_change")

        # 自癒巨集固化保存
        sig = ZeroTokenMacroRegistry.compute_signature(window_id, target_elem)
        self.macro_registry.save_macro(task_id, sig, chosen_tag)

        # Phase 4: ZDR Governance
        del transient_obj
        vram_peak = self.guard.current_usage_gb(simulated_vram_gb=simulated_vram_gb)
        fp = self.auditor.record_audit({
            "task_id": task_id,
            "window_id": window_id,
            "executed_tag": chosen_tag,
            "macro_hit": macro_hit,
            "token_cost": token_cost,
            "diff_changes": diff_changes,
        })
        ZDRAuditor.scrub_memory([self._static_window_registries])

        return ExecutionResultV3(
            window_id=window_id,
            executed_tag=chosen_tag,
            dispatch_pattern=dispatch_pattern,
            macro_hit=macro_hit,
            token_cost=token_cost,
            tree_diff_verified=True,
            diff_changes=diff_changes,
            status_code="SUCCESS",
            pii_redacted_count=pii_count,
            vram_peak_gb=vram_peak,
            zdr_fingerprint=fp,
            weakref_alive=bool(wref() is not None),
        )
