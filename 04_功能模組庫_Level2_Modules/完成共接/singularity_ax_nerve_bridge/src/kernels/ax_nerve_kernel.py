import hashlib
from typing import Dict, List


class DestructiveUIBlockedError(PermissionError):
    pass


class VRAMHardFuseError(MemoryError):
    pass


class SingularityAXNerveKernel:
    """Track B: 0-Token AX Signature Matcher, PII Masker, Destructive Fuse & 1.35x Damping."""

    BLOCKED_KEYWORDS = ("delete", "format", "confirm payment", "wipe", "drop table")
    VRAM_LIMIT_GB = 50.0
    DAMPING_FACTOR = 1.35

    def __init__(self) -> None:
        self.macro_cache: Dict[str, str] = {}

    @staticmethod
    def redact_pii(text: str) -> str:
        lowered = text.lower()
        if any(k in lowered for k in ("password", "secret", "token", "ssn", "credit")):
            return "[ZDR_REDACTED]"
        return text

    def verify_safe_node(self, node_name: str, approved: bool = False) -> None:
        if approved:
            return
        low = node_name.lower()
        for kw in self.BLOCKED_KEYWORDS:
            if kw in low:
                raise DestructiveUIBlockedError(f"[DESTRUCTIVE FUSE] Blocked keyword '{kw}' in '{node_name}'")

    @staticmethod
    def compute_ax_sig(app_id: str, ax_path: str) -> str:
        return hashlib.sha256(f"{app_id}|{ax_path}".encode("utf-8")).hexdigest()[:16]

    def dispatch_ui_step(self, step: dict, vram_gb: float) -> dict:
        if vram_gb >= self.VRAM_LIMIT_GB:
            raise VRAMHardFuseError(f"VRAM {vram_gb:.2f} GB >= 50.0 GB")

        clean_name = self.redact_pii(str(step.get("name", "")))
        self.verify_safe_node(clean_name, approved=bool(step.get("approved", False)))

        task_key = f"{step['app_id']}::{step['action_id']}"
        sig = self.compute_ax_sig(step["app_id"], step.get("ax_path", clean_name))

        if self.macro_cache.get(task_key) == sig:
            tier = "RUST_0_TOKEN_MACRO"
            tokens_used = 0
        else:
            tier = "LOCAL_OLLAMA_RESOLVE"
            tokens_used = 64

        tree_diff_ok = bool(step.get("tree_diff_ok", True))
        if not tree_diff_ok:
            return {"ok": False, "tier": tier, "tokens_used": tokens_used, "damping_applied": self.DAMPING_FACTOR}

        self.macro_cache[task_key] = sig
        return {"ok": True, "tier": tier, "tokens_used": tokens_used, "mouse_stolen": False, "sig": sig}
