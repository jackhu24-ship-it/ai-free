from typing import Any, Dict, List


class ContextRegisterFreezer:
    """Track B1: Single-Track Register Freeze, On-Demand Module Mount & 0-Token Silent Routing."""

    MAX_ACTIVE_MODULES = 2

    def __init__(self) -> None:
        self.frozen_registers: Dict[str, Any] = {}
        self.active_modules: List[str] = []

    def freeze_and_mount(self, prior_context: Dict[str, Any], requested_modules: List[str], is_deterministic_macro: bool) -> dict:
        if len(requested_modules) > self.MAX_ACTIVE_MODULES:
            raise ValueError(f"Context Overload Prevented: {len(requested_modules)} modules > max {self.MAX_ACTIVE_MODULES}")

        if prior_context:
            self.frozen_registers.update(prior_context)

        self.active_modules = list(requested_modules)
        route = "SILENT_RUST_0_TOKEN" if is_deterministic_macro else "ON_DEMAND_BOUNDED_LLM"
        return {
            "route": route,
            "mounted_modules": self.active_modules,
            "frozen_keys_count": len(self.frozen_registers),
        }

    def purge_registers(self) -> None:
        self.frozen_registers.clear()
        self.active_modules.clear()
