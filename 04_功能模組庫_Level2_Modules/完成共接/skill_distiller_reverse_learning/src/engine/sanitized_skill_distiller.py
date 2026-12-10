"""
PHANToM Grid - PG-MOD-65-SKILL-DISTILLER-REVERSE-LEARNING
Sanitized Skill Distiller Engine.
Extracts failure patterns, state signatures, and correction paths before 2-Pass ZDR.
Pure ASCII Compliant per Section 3.4.24.
"""
import re
import json
import time
from typing import Dict, Any, List

class SanitizedSkillDistiller:
    def __init__(self, sanitize_passes: int = 2):
        self.sanitize_passes = sanitize_passes
        # Regex patterns to scrub private paths, usernames, credentials, and IP addresses
        self.scrub_patterns = [
            (re.compile(r"[a-zA-Z]:\\[^\s,]+"), "<PATH_REDACTED>"),
            (re.compile(r"/(?:Users|home|root)/[^\s,]+"), "<PATH_REDACTED>"),
            (re.compile(r"(?:\d{1,3}\.){3}\d{1,3}"), "<IP_REDACTED>"),
            (re.compile(r"(?i)(?:password|secret|token|api_key|credential)\s*[:=]\s*[^\s,;]+"), "<CREDENTIAL_MASKED>")
        ]

    def sanitize_raw_text(self, text: str) -> str:
        res = text
        for _ in range(self.sanitize_passes):
            for pattern, repl in self.scrub_patterns:
                res = pattern.sub(repl, res)
        # Verify Pure ASCII
        return res.encode("ascii", "ignore").decode("ascii")

    def distill_experience(self, execution_trace: Dict[str, Any]) -> Dict[str, Any]:
        start_t = time.perf_counter()
        
        # 1. Extract raw elements
        raw_error = execution_trace.get("error_signature", "NO_ERROR")
        state_vector = execution_trace.get("state_vector", {})
        correction = execution_trace.get("correction_action", {})
        damping = float(execution_trace.get("damping_applied", 1.35))
        success = bool(execution_trace.get("success", True))

        # 2. Sanitize error signature
        clean_error = self.sanitize_raw_text(str(raw_error))
        
        # 3. Sanitize state vector keys and values
        clean_state = {}
        for k, v in state_vector.items():
            clean_k = self.sanitize_raw_text(str(k))
            if isinstance(v, (int, float, bool)):
                clean_state[clean_k] = v
            else:
                clean_state[clean_k] = self.sanitize_raw_text(str(v))

        # 4. Synthesize structural skill cartridge
        cartridge = {
            "cartridge_id": f"SKILL-CART-{int(time.time()*1000)}",
            "error_archetype": clean_error,
            "abstract_state": clean_state,
            "remediation_strategy": correction.get("strategy", "APPLY_RIGID_DAMPING"),
            "optimal_damping": damping,
            "verified_success": success,
            "timestamp_utc": time.strftime("%Y-%m-%d %H:%M:%SZ", time.gmtime()),
            "distillation_latency_us": round((time.perf_counter() - start_t) * 1e6, 2)
        }
        return cartridge
