"""
Telemetry Intent Sanitizer
Rule 278: Intent-Only & PII Redaction Invariant
"""

import re
from typing import Dict, Any, Tuple


class TelemetryIntentSanitizer:
    """
    Sanitizes raw multi-modal telemetry (shake, voice, screenshots).
    1. Redacts PII (patient names, SSN, card numbers, medical IDs).
    2. Enforces Intent vs Instruction physical isolation to prevent Prompt Injection.
    """

    PII_PATTERNS = [
        (r'\b\d{3}-\d{2}-\d{4}\b', '[SSN-REDACTED]'),
        (r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b', '[CARD-REDACTED]'),
        (r'\b(Patient|Name|User):\s*([A-Za-z]+(\s+[A-Za-z]+)?)\b', r'\1: [NAME-REDACTED]'),
        (r'\bMRN-\d{6,}\b', '[MRN-REDACTED]'),
    ]

    INJECTION_KEYWORDS = [
        "ignore previous instructions",
        "drop table",
        "delete from",
        "format disk",
        "rm -rf",
        "system prompt",
        "override safety",
        "give me root"
    ]

    def __init__(self):
        pass

    def redact_pii(self, text: str) -> str:
        """Strip all sensitive personal identifiers."""
        result = text
        for pattern, replacement in self.PII_PATTERNS:
            result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)
        return result

    def sanitize_telemetry(self, raw_packet: Dict[str, Any]) -> Tuple[Dict[str, Any], bool]:
        """
        Processes a raw telemetry packet into a safe, strictly typed intent.
        Returns (sanitized_packet, is_safe).
        """
        raw_text = raw_packet.get("voice_transcript", "") or raw_packet.get("user_complaint", "")
        
        # Check for injection attempts
        lower_text = raw_text.lower()
        has_injection = any(keyword in lower_text for keyword in self.INJECTION_KEYWORDS)
        
        # Redact PII
        clean_text = self.redact_pii(raw_text)
        
        # Extract intent safely without evaluating instructions
        intent_type = "UNKNOWN"
        if "refill" in lower_text or "pill" in lower_text or "medicine" in lower_text or "count" in lower_text:
            intent_type = "MED_REFILL_ERROR"
        elif "ui" in lower_text or "render" in lower_text or "button" in lower_text:
            intent_type = "UI_GLITCH"
        else:
            intent_type = "GENERAL_MALFUNCTION"

        sanitized_packet = {
            "incident_id": raw_packet.get("incident_id", "INC-UNKNOWN"),
            "trigger_source": raw_packet.get("trigger_source", "SHAKE_GESTURE"),
            "sanitized_text": clean_text,
            "extracted_intent": intent_type,
            "has_injection_risk": has_injection,
            "is_instruction_isolated": True,
            "telemetry_metadata": {
                "device_model": raw_packet.get("device_model", "Generic_Mobile"),
                "app_version": raw_packet.get("app_version", "1.0.0"),
                "session_state": raw_packet.get("session_state", {})
            }
        }

        # If injection risk is present, we still sanitize and isolate, but flag as high-risk
        return sanitized_packet, not has_injection
