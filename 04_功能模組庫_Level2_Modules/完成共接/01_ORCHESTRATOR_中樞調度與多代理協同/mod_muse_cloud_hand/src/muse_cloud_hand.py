from __future__ import annotations

import hashlib
import re
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


class GuardrailViolationError(RuntimeError):
    """Raised when a PHANToM guardrail is violated or a stop token is missing."""


@dataclass
class TaskRequest:
    task_id: str
    task_type: str  # scheduled_monitor | inbox_triage | price_compare | spaces_board
    prompt_body: str
    target_urls: List[str]
    nonce: str
    privacy_opt_out: bool = True
    permission_mode: str = "ALWAYS_ASK"


@dataclass
class ExecutionContext:
    ticket_id: str
    sanitized_prompt: str
    target_urls: List[str]
    quota_ratio: float
    buffer: bytearray = field(default_factory=lambda: bytearray(4096))
    audit_flags: List[str] = field(default_factory=list)


class MuseCloudHandRunner:
    """
    PHANToM Grid PG-MOD-107 four-phase Tier-2 cloud-hand dispatcher.

    Phase 3 honesty boundary: there is no public API for dispatching into the
    Muse personal-agent Secure VM. The executor is therefore either
    SIMULATED (tests/dry-run) or MANUAL_HANDOFF (a human pastes the rendered
    ticket into Muse and returns the structured draft; see manual_handoff.py).
    This class never claims autonomous cloud dispatch.
    """

    FORBIDDEN_PATTERNS = [
        r"[A-Za-z]:\\",            # local drive path egress
        r"BEGIN PRIVATE KEY",
        r"sk-[A-Za-z0-9]{16,}",
        r"一律允許",                 # blanket allow-all
    ]

    MANDATORY_STOP_TOKENS = (
        "不要寄出任何東西",
        "結帳前停下來",
        "沒有變化就不要通知我",
    )

    MAX_PROMPT_BYTES = 8192
    QUOTA_TRIP_RATIO = 0.80  # local heuristic, caller-estimated from the app usage page

    def __init__(
        self,
        weekly_quota_used_ratio: float = 0.04,
        vm_executor: Optional[Any] = None,
        executor_mode: str = "SIMULATED",
    ) -> None:
        self.weekly_quota_used_ratio = weekly_quota_used_ratio
        self.vm_executor = vm_executor or self._default_simulated_vm_executor
        self.executor_mode = executor_mode

    def execute(self, req: TaskRequest) -> Dict[str, Any]:
        ctx = self._phase1_ingress(req)
        ctx = self._phase2_staging(ctx)
        raw_draft = self._phase3_compute(ctx)
        return self._phase4_governance(ctx, raw_draft)

    def _phase1_ingress(self, req: TaskRequest) -> ExecutionContext:
        if not req.privacy_opt_out:
            raise GuardrailViolationError("必須關閉『協助改善 AI 模型』隱私選項才允許派發任務。")
        if req.permission_mode != "ALWAYS_ASK":
            raise GuardrailViolationError("權限控管必須鎖定為 ALWAYS_ASK（一律詢問）。")
        if not req.nonce or len(req.nonce) < 8:
            raise GuardrailViolationError("無效的 Nonce 防重放憑證。")
        if len(req.prompt_body.encode("utf-8")) > self.MAX_PROMPT_BYTES:
            raise GuardrailViolationError(f"指令超過 {self.MAX_PROMPT_BYTES} bytes 上限，已阻斷。")
        for pattern in self.FORBIDDEN_PATTERNS:
            if re.search(pattern, req.prompt_body):
                raise GuardrailViolationError(f"偵測到敏感資訊或高風險授權字詞，已阻斷外送: {pattern}")
        if not any(token in req.prompt_body for token in self.MANDATORY_STOP_TOKENS):
            raise GuardrailViolationError(
                f"任務指令缺少強制停止條件，必須包含其一: {self.MANDATORY_STOP_TOKENS}"
            )
        ticket_id = hashlib.sha256(f"{req.task_id}:{req.nonce}".encode("utf-8")).hexdigest()[:16]
        return ExecutionContext(
            ticket_id=ticket_id,
            sanitized_prompt=req.prompt_body.strip(),
            target_urls=list(req.target_urls),
            quota_ratio=self.weekly_quota_used_ratio,
        )

    def _phase2_staging(self, ctx: ExecutionContext) -> ExecutionContext:
        if ctx.quota_ratio >= self.QUOTA_TRIP_RATIO:
            ctx.audit_flags.append("QUOTA_WARNING_OVER_80_PERCENT")
            if "沒有變化就不要通知我" not in ctx.sanitized_prompt:
                raise GuardrailViolationError(
                    "每週免費額度估計已達 80% 警戒線，非靜默高耗能任務已熔斷暫停。"
                )
        payload_bytes = ctx.sanitized_prompt.encode("utf-8")[: len(ctx.buffer)]
        ctx.buffer[: len(payload_bytes)] = payload_bytes
        return ctx

    def _phase3_compute(self, ctx: ExecutionContext) -> Dict[str, Any]:
        return self.vm_executor(ctx)

    def _phase4_governance(self, ctx: ExecutionContext, raw_draft: Dict[str, Any]) -> Dict[str, Any]:
        base: Dict[str, Any] = {
            "ticket_id": ctx.ticket_id,
            "executor_mode": self.executor_mode,
            "audit_flags": ctx.audit_flags,
        }
        has_delta = bool(raw_draft.get("has_delta", False))
        items: List[Dict[str, Any]] = raw_draft.get("items", [])

        if bool(raw_draft.get("prompt_injection_detected", False)):
            ctx.audit_flags.append("PROMPT_INJECTION_BLOCKED")
            self._zdr_zero_buffer(ctx.buffer)
            return {
                **base,
                "status": "CIRCUIT_OPEN_BLOCKED",
                "notified": False,
                "zdr_cleared": all(b == 0 for b in ctx.buffer),
            }

        if not has_delta and "沒有變化就不要通知我" in ctx.sanitized_prompt:
            self._zdr_zero_buffer(ctx.buffer)
            return {
                **base,
                "status": "SILENT_NO_DELTA",
                "notified": False,
                "zdr_cleared": all(b == 0 for b in ctx.buffer),
            }

        # First filter (Python): drop anomalous items individually.
        # Rust Tier 1A re-verifies fail-closed afterwards (see rust_tier1a/src/lib.rs).
        verified_items = []
        for idx, item in enumerate(items):
            url = str(item.get("source_url", ""))
            price = item.get("price", 0)
            if not url.startswith("https://") or (isinstance(price, (int, float)) and price < 0):
                ctx.audit_flags.append(f"ITEM_{idx}_DATA_ANOMALY_DROPPED")
                continue
            verified_items.append(item)

        self._zdr_zero_buffer(ctx.buffer)
        return {
            **base,
            "status": "VERIFIED_READY_FOR_HUMAN_SIGN_OFF",
            "notified": True,
            "verified_items": verified_items,
            "requires_human_confirmation": True,
            "zdr_cleared": all(b == 0 for b in ctx.buffer),
            "timestamp": int(time.time()),
        }

    @staticmethod
    def _zdr_zero_buffer(buf: bytearray) -> None:
        for i in range(len(buf)):
            buf[i] = 0

    @staticmethod
    def _default_simulated_vm_executor(ctx: ExecutionContext) -> Dict[str, Any]:
        return {
            "has_delta": True,
            "prompt_injection_detected": False,
            "items": [
                {
                    "title": "目標項目比價結果 A",
                    "price": 4500,
                    "refundable": True,
                    "source_url": ctx.target_urls[0] if ctx.target_urls else "https://example.com/item-a",
                }
            ],
        }
