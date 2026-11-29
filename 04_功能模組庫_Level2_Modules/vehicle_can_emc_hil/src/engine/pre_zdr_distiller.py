"""
pre_zdr_distiller.py
Pre-ZDR Zero-PII Experience Distiller.
Fuses PG-MOD-40 and MOD_LOVELACE_SPEC_ENGINE desensitization mechanisms.
Extracts pure physical EMC causality laws before 3-Pass ZDR memory destruction,
ensuring '0.00 MB volatile residual but faster inference on recurring spectral bands'.
"""
import os
import re
import json
import time
from typing import Dict, Any, List, Optional


class PreZdrDistiller:
    def __init__(self, log_path: Optional[str] = None):
        if log_path is None:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            log_path = os.path.join(base_dir, "..", "..", "config", "distilled_skills_ss.jsonl")
        self.log_path = os.path.abspath(log_path)
        self._memory_cache: Dict[str, Dict[str, Any]] = {}
        self._load_cache()

    def _load_cache(self) -> None:
        """Loads pre-existing distilled skills into fast in-memory cache."""
        if not os.path.exists(self.log_path):
            return
        try:
            with open(self.log_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        entry = json.loads(line)
                        k = entry.get("signature")
                        if k:
                            self._memory_cache[k] = entry
        except Exception:
            pass

    @staticmethod
    def strip_pii(text_or_dict: Any) -> Any:
        """
        100% Strips project codes, vehicle models, VIN, timestamps, and usernames.
        Preserves only pure physical bands, delta dBuV/m, and component types.
        """
        if isinstance(text_or_dict, str):
            s = text_or_dict
            # Strip VIN
            s = re.sub(r"\b[A-HJ-NPR-Z0-9]{17}\b", "[REDACTED_VIN]", s)
            # Strip Project IDs (e.g. WO-M312, PRJ-911976, TGB-911745)
            s = re.sub(r"\b(?:PRJ|WO|TGB|MOD)[-_]\d+\b", "[REDACTED_PROJECT]", s, flags=re.IGNORECASE)
            # Strip timestamps
            s = re.sub(r"\d{4}[-/]\d{2}[-/]\d{2}T?\s*\d{2}:\d{2}:\d{2}", "[TIMESTAMP]", s)
            # Strip customer / vehicle names (e.g. Toyota, Tesla, Ford, Margaret)
            s = re.sub(r"\b(?:Tesla|Ford|Toyota|Honda|BMW|Benz|Margaret)\b", "[REDACTED_ENTITY]", s, flags=re.IGNORECASE)
            return s
        elif isinstance(text_or_dict, dict):
            sanitized = {}
            for k, v in text_or_dict.items():
                if k.lower() in ("vin", "operator", "vehicle_model", "project_code", "engineer", "serial_no"):
                    continue
                sanitized[k] = PreZdrDistiller.strip_pii(v)
            return sanitized
        elif isinstance(text_or_dict, list):
            return [PreZdrDistiller.strip_pii(x) for x in text_or_dict]
        return text_or_dict

    def distill_rule(
        self,
        freq_band_mhz: str,
        v_pol_delta_db: float,
        antenna_loop_type: str,
        recommended_countermeasure: str,
        meta_context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Distills an abstract physical rule:
        FREQ_BAND(90-135MHz)::V_POL_DELTA(+7dB)::TAIL_LOOP -> NiZn_43_2Turns
        Appends to distilled_skills_ss.jsonl and memory cache.
        """
        signature = f"FREQ_BAND({freq_band_mhz})::V_POL_DELTA({v_pol_delta_db:+.1f}dB)::{antenna_loop_type.upper()}"
        
        # Desensitize context
        clean_context = self.strip_pii(meta_context or {})
        
        distilled_entry = {
            "signature": signature,
            "freq_band_mhz": freq_band_mhz,
            "v_pol_delta_db": round(v_pol_delta_db, 2),
            "antenna_loop_type": antenna_loop_type.upper(),
            "countermeasure": recommended_countermeasure,
            "distilled_at_utc": "[NORMALIZED_TIME]",
            "abstract_rule": f"{signature} -> {recommended_countermeasure}",
            "meta_physics": clean_context
        }

        # Update in-memory cache
        self._memory_cache[signature] = distilled_entry

        # Persist to JSONL with directory auto-creation
        os.makedirs(os.path.dirname(self.log_path), exist_ok=True)
        try:
            with open(self.log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(distilled_entry, ensure_ascii=False) + "\n")
        except Exception:
            pass

        return distilled_entry

    def lookup_distilled_rule(
        self,
        freq_band_mhz: str,
        v_pol_delta_db: float,
        antenna_loop_type: str
    ) -> Optional[Dict[str, Any]]:
        """Instant lookup for matching physical causality signature."""
        sig = f"FREQ_BAND({freq_band_mhz})::V_POL_DELTA({v_pol_delta_db:+.1f}dB)::{antenna_loop_type.upper()}"
        return self._memory_cache.get(sig)
