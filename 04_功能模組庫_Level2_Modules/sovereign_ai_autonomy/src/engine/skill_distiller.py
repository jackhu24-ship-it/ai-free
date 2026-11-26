"""
PHANToM Grid - PG-MOD-40-SOVEREIGN-AI-AUTONOMY
Track B2: Pre-ZDR Sanitized Skill Distiller & Running-Average Evolution Bank.
Pure ASCII Compliant per Section 3.4.24.
"""
import time
from typing import Any, Dict

from ..kernels.sovereign_gate_guard import SENSITIVE_KEYS


class SanitizedSkillDistiller:
    """Extracts PII-free fault signatures and updates optimal damping prior to ZDR wipe."""

    def __init__(self) -> None:
        self.vault: Dict[str, Dict[str, Any]] = {}

    def distill(self, raw_payload: Dict[str, Any]) -> Dict[str, Any]:
        clean = {k: v for k, v in raw_payload.items() if k not in SENSITIVE_KEYS}
        fault_sig = str(clean.get("fault_signature", "NOMINAL"))
        damping = float(clean.get("damping_scalar", 1.35 if fault_sig != "NOMINAL" else 1.0))

        if fault_sig != "NOMINAL":
            entry = self.vault.get(fault_sig)
            if entry is None:
                self.vault[fault_sig] = {
                    "recommended_damping": damping,
                    "occurrences": 1,
                    "updated_at": time.time(),
                }
            else:
                count = int(entry["occurrences"]) + 1
                avg = round(
                    (float(entry["recommended_damping"]) * int(entry["occurrences"]) + damping)
                    / count,
                    4,
                )
                entry["recommended_damping"] = avg
                entry["occurrences"] = count
                entry["updated_at"] = time.time()

        return {
            "fault_signature": fault_sig,
            "sanitized_keys": sorted(clean.keys()),
            "vault_size": len(self.vault),
        }
