"""
telemetry_digest.py — Anomaly Cluster Synthesizer.

Ingests a batch of raw telemetry samples, derives a set of mitigation rules
from the observed anomalies, and produces a deterministic SHA-256 digest of
those rules.  The digest serves as a compact, tamper-evident fingerprint of
the learned safeguard configuration.

No external dependencies — uses only ``hashlib`` and ``json`` from the
standard library.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

# ---------------------------------------------------------------------------
# Mitigation rule catalogue
# Each rule is keyed by the anomaly field that triggers it.
# ---------------------------------------------------------------------------
_MITIGATION_RULES: dict[str, str] = {
    "voltage_drop": "RULE-V01: Engage backup power rail within 50 ms",
    "accel_spike": "RULE-A01: Throttle CAN bus to 10 Hz and log IMU burst",
    "temp_overrun": "RULE-T01: Activate cooling fan and rate-limit telemetry to 1 Hz",
    "packet_loss": "RULE-P01: Switch to redundant RF channel and resend last 5 frames",
    "speed_anomaly": "RULE-S01: Engage regenerative braking and alert fleet manager",
}

# Anomaly field names that map into the rule catalogue.
_ANOMALY_KEYS: frozenset[str] = frozenset(_MITIGATION_RULES.keys())


class TelemetryDigestSynthesizer:
    """Processes batches of telemetry samples and synthesises mitigation digests."""

    # ------------------------------------------------------------------
    # Core processing
    # ------------------------------------------------------------------

    def process_samples(self, samples: list[dict[str, Any]]) -> dict[str, Any]:
        """Analyse *samples* and return a digest report.

        The method:
        1. Counts all samples.
        2. Identifies which anomaly fields are present in *any* sample.
        3. Collects the corresponding mitigation rules.
        4. Computes a deterministic SHA-256 hash of the sorted rule set
           (serialised as a canonical JSON array).

        Parameters
        ----------
        samples:
            List of telemetry frame dicts.  Each dict may contain boolean or
            numeric anomaly fields from the catalogue.  A field is considered
            *active* when its value is truthy.

        Returns
        -------
        dict
            ``{
               "sample_count": int,
               "mitigation_rules": list[str],   # sorted
               "digest": str                    # 64-char hex SHA-256
            }``
        """
        sample_count = len(samples)

        # Collect all active anomaly types across the batch.
        active_anomalies: set[str] = set()
        for sample in samples:
            for key in _ANOMALY_KEYS:
                if sample.get(key):
                    active_anomalies.add(key)

        # Build the sorted mitigation rule list (deterministic order).
        mitigation_rules: list[str] = sorted(
            _MITIGATION_RULES[anomaly] for anomaly in active_anomalies
        )

        # Produce a canonical digest: SHA-256 of the JSON-encoded sorted list.
        canonical = json.dumps(mitigation_rules, sort_keys=True, separators=(",", ":"))
        digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()

        return {
            "sample_count": sample_count,
            "mitigation_rules": mitigation_rules,
            "digest": digest,
        }
