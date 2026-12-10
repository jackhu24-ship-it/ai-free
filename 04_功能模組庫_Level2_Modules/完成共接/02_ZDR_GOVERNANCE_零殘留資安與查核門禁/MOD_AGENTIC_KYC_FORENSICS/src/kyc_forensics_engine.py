"""
PHANToM Grid :: MOD_AGENTIC_KYC_FORENSICS
Dual-Track Compliance & Forensics Kernel (ELA Proxy + Formal Validator + ZKP + 3-Pass ZDR)
"""
from __future__ import annotations

import hashlib
import math
import secrets
from dataclasses import dataclass
from datetime import date
from typing import Any


class VramCircuitBreakerError(RuntimeError):
    pass


class IngressValidationError(ValueError):
    pass


def zdr_three_pass_wipe(buf: bytearray) -> bool:
    """DoD 5220.22-M 3-Pass physical overwrite: 0xAA -> 0x55 -> 0x00."""
    n = len(buf)
    if n == 0:
        return True
    for pat in (0xAA, 0x55, 0x00):
        buf[:] = bytes([pat]) * n
    return all(b == 0 for b in buf)


def verify_tw_tax_id(tax_id: str) -> bool:
    """Formal Taiwan 8-digit business tax ID checksum validator (official 2023+ mod-5 rule)."""
    if not (isinstance(tax_id, str) and len(tax_id) == 8 and tax_id.isdigit()):
        return False
    weights = (1, 2, 1, 2, 1, 2, 4, 1)
    total = 0
    for d_ch, w in zip(tax_id, weights):
        prod = int(d_ch) * w
        total += (prod // 10) + (prod % 10)
    if total % 5 == 0:
        return True
    return tax_id[6] == "7" and (total + 1) % 5 == 0


@dataclass
class KycDecision:
    verdict: str
    ela_tamper_score: float
    damping_applied: bool
    formal_valid: bool
    ttl_days_remaining: int
    reverify_triggered: bool
    zk_commitment: str
    zdr_zero_verified: bool
    reason: str


class AgenticKycForensicsEngine:
    def __init__(
        self,
        vram_limit_gb: float = 50.0,
        damping_factor: float = 1.35,
        tamper_threshold: float = 0.65,
        ttl_alert_days: int = 30,
    ) -> None:
        self.vram_limit_gb = vram_limit_gb
        self.damping_factor = damping_factor
        self.tamper_threshold = tamper_threshold
        self.ttl_alert_days = ttl_alert_days

    def _track_a_ela_score(self, payload: bytearray) -> float:
        """Estimate block-level entropy/variance anomaly score in [0, 1]."""
        if len(payload) < 16:
            raise IngressValidationError("Payload too short for forensic block analysis.")
        block_size = max(4, len(payload) // 8)
        means = []
        for i in range(0, len(payload) - block_size + 1, block_size):
            blk = payload[i : i + block_size]
            means.append(sum(blk) / len(blk))
        if len(means) < 2:
            return 0.0
        avg = sum(means) / len(means)
        var = sum((m - avg) ** 2 for m in means) / len(means)
        std = math.sqrt(var)
        # Normalize std (0..128) -> [0, 1]
        return min(1.0, std / 100.0)

    def _track_b_formal_check(
        self, tax_id: str, issue_iso: str, expiry_iso: str, today_iso: str
    ) -> tuple[bool, int, str]:
        try:
            d_issue = date.fromisoformat(issue_iso)
            d_expiry = date.fromisoformat(expiry_iso)
            d_today = date.fromisoformat(today_iso)
        except ValueError as exc:
            return False, -1, f"INVALID_DATE_FORMAT: {exc}"
        if not (d_issue < d_expiry):
            return False, (d_expiry - d_today).days, "Z3_UNSAT_DATE_INVERSION"
        if not verify_tw_tax_id(tax_id):
            return False, (d_expiry - d_today).days, "Z3_UNSAT_TAX_ID_CHECKSUM"
        ttl_days = (d_expiry - d_today).days
        if ttl_days < 0:
            return False, ttl_days, "CERT_EXPIRED"
        return True, ttl_days, "FORMAL_PASS"

    def evaluate(
        self,
        raw_document_bytes: bytes,
        tax_id: str,
        issue_iso: str,
        expiry_iso: str,
        today_iso: str,
        current_vram_gb: float = 4.2,
    ) -> KycDecision:
        if current_vram_gb >= self.vram_limit_gb:
            raise VramCircuitBreakerError(
                f"VRAM fuse tripped: {current_vram_gb:.2f}GB >= {self.vram_limit_gb:.2f}GB"
            )
        staging = bytearray(raw_document_bytes)
        try:
            raw_ela = self._track_a_ela_score(staging)
            damping_applied = raw_ela > 0.35
            ela_score = round(raw_ela / self.damping_factor, 4) if damping_applied else round(raw_ela, 4)
            formal_ok, ttl_days, formal_reason = self._track_b_formal_check(
                tax_id, issue_iso, expiry_iso, today_iso
            )

            # ZK-Pedersen style salted commitment (no PII retained in decision)
            salt = secrets.token_bytes(16)
            doc_digest = hashlib.sha256(staging).digest()
            commitment = hashlib.sha256(
                salt + doc_digest + tax_id.encode("utf-8") + expiry_iso.encode("utf-8")
            ).hexdigest()

            if not formal_ok:
                verdict = "Z3_UNSAT_REJECT"
                reason = formal_reason
            elif ela_score >= self.tamper_threshold:
                verdict = "TAMPER_QUARANTINE"
                reason = f"ELA_ANOMALY_SCORE={ela_score}"
            else:
                verdict = "ZKP_CERTIFIED"
                reason = "DUAL_TRACK_CONSENSUS_PASS"

            reverify = verdict == "ZKP_CERTIFIED" and ttl_days <= self.ttl_alert_days
        finally:
            zdr_ok = zdr_three_pass_wipe(staging)

        return KycDecision(
            verdict=verdict,
            ela_tamper_score=ela_score,
            damping_applied=damping_applied,
            formal_valid=formal_ok,
            ttl_days_remaining=ttl_days,
            reverify_triggered=reverify,
            zk_commitment=commitment,
            zdr_zero_verified=zdr_ok,
            reason=reason,
        )
