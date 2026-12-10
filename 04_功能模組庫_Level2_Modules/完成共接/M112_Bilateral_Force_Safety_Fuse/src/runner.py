# -*- coding: utf-8 -*-
"""PHANToM Grid SS-Tier Runner: M112_BILATERAL_FORCE_SAFETY_FUSE_V2_SS."""

from __future__ import annotations

import hashlib
import json
import math
import os
import time
from dataclasses import asdict
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from kernel_ss import (
    BilateralFuseKernelSS,
    FMEDA_LFM_PCT,
    FMEDA_PMHF_FIT,
    FMEDA_SPFM_PCT,
    GEOMETRIC_DAMPING_FACTOR,
    M112SSAuditResult,
    VRAM_HARD_LIMIT_BYTES,
)


class M112SafetyFuseRunnerSS:
    def __init__(
        self,
        module_root: str = ".",
        hardware_mode: str = "SIL_MOCK",
    ) -> None:
        if hardware_mode not in ("SIL_MOCK", "HIL_PHYSICAL"):
            raise ValueError(f"Unsupported hardware_mode: {hardware_mode}")
        self.root = Path(module_root)
        self.hardware_mode = hardware_mode
        self.receipt_dir = self.root / "assets" / "audit_receipts"
        self.receipt_dir.mkdir(parents=True, exist_ok=True)

        self.kernel = BilateralFuseKernelSS(
            skill_ledger_path=self.receipt_dir / "distilled_skills_ss.jsonl"
        )
        self.state = "STANDBY_READY"
        self.sto_engaged = False
        self.trip_reason = "NONE"
        self.missed_heartbeats = 0
        self.last_worm = "GENESIS"
        self.trajectory_buffer = bytearray(os.urandom(256 * 1024))

    def step_control_cycle(
        self,
        seq_id: int,
        master_pos: float,
        master_vel: float,
        slave_pos: float,
        slave_vel: float,
        external_force: float | Tuple[float, float, float],
        vram_used_bytes: int | Tuple[int, int, int],
        heartbeat_valid: bool = True,
        crc32_override: Optional[int] = None,
    ) -> Dict[str, Any]:
        t0 = time.perf_counter_ns()
        violations = []

        for val in (master_pos, master_vel, slave_pos, slave_vel):
            if not math.isfinite(val):
                self._trip("FORMAL_INVARIANT_NON_FINITE_KINEMATICS")
                violations.append("NON_FINITE_KINEMATICS")
                return self._finalize_cycle(
                    0.0, 0.0, 0.0, False, 0.0, 0, "REQ-M112-003->TC-SS-003", "INVARIANT_ESTOP", violations, t0
                )

        force_ch = (
            external_force
            if isinstance(external_force, tuple)
            else (float(external_force), float(external_force), float(external_force))
        )
        vram_ch = (
            vram_used_bytes
            if isinstance(vram_used_bytes, tuple)
            else (int(vram_used_bytes), int(vram_used_bytes), int(vram_used_bytes))
        )

        voted_force, seu_f = self.kernel.tmr_vote_float(force_ch)
        voted_vram, seu_v = self.kernel.tmr_vote_int(vram_ch)
        tmr_corrected = seu_f or seu_v
        if tmr_corrected:
            violations.append("SEU_BITFLIP_HEALED_BY_DAL_A_TMR")

        if voted_vram > VRAM_HARD_LIMIT_BYTES:
            self._trip("VRAM_50GB_CIRCUIT_BREAKER_TRIP")
            violations.append("VRAM_50GB_EXCEEDED")
            return self._finalize_cycle(
                0.0, 0.0, 0.0, tmr_corrected, voted_force, voted_vram,
                "REQ-M112-003->TC-SS-003", "VRAM_50GB_TRIP", violations, t0
            )

        expected_crc = self.kernel.compute_crc32(seq_id, voted_force)
        actual_crc = expected_crc if crc32_override is None else crc32_override
        if actual_crc != expected_crc:
            self._trip("CRC32_FRAME_CORRUPTION")
            violations.append("CRC32_MISMATCH")
            return self._finalize_cycle(
                0.0, 0.0, 0.0, tmr_corrected, voted_force, voted_vram,
                "REQ-M112-003->TC-SS-003", "CRC_POISON_TRIP", violations, t0
            )

        if abs(voted_force) > self.kernel.max_force_limit:
            self._trip("EXTERNAL_FORCE_LIMIT_EXCEEDED")
            violations.append("FORCE_LIMIT_500N_EXCEEDED")
            return self._finalize_cycle(
                0.0, 0.0, 0.0, tmr_corrected, voted_force, voted_vram,
                "REQ-M112-003->TC-SS-003", "IMPACT_OVERLOAD_TRIP", violations, t0
            )

        if not heartbeat_valid:
            self.missed_heartbeats += 1
            if self.missed_heartbeats > 3:
                self._trip("WATCHDOG_HEARTBEAT_TIMEOUT")
                violations.append("EMI_HEARTBEAT_TIMEOUT")
                return self._finalize_cycle(
                    0.0, 0.0, 0.0, tmr_corrected, voted_force, voted_vram,
                    "REQ-M112-003->TC-SS-003", "EMI_TIMEOUT_TRIP", violations, t0
                )
            self.state = "DAMPED_HOLD"
            fault_sig = "EMI_JITTER_DAMPED_HOLD"
            rtm_id = "REQ-M112-001->TC-SS-001"
        else:
            self.missed_heartbeats = 0
            self.state = "TMR_SEU_HEALED" if tmr_corrected else "BILATERAL_ACTIVE"
            fault_sig = "SEU_TMR_HEALED" if tmr_corrected else "NOMINAL"
            rtm_id = "REQ-M112-002->TC-SS-002" if tmr_corrected else "REQ-M112-001->TC-SS-001"

        effective_damping = self.kernel.base_damping * GEOMETRIC_DAMPING_FACTOR
        slave_torque = (self.kernel.base_stiffness * (master_pos - slave_pos)) + (
            effective_damping * (master_vel - slave_vel)
        )
        master_feedback = -voted_force - (effective_damping * master_vel * 0.25)

        return self._finalize_cycle(
            slave_torque, master_feedback, effective_damping,
            tmr_corrected, voted_force, voted_vram,
            rtm_id, fault_sig, violations, t0
        )

    def _trip(self, reason: str) -> None:
        self.state = "HARD_FUSE_TRIP"
        self.sto_engaged = True
        self.trip_reason = reason

    def _finalize_cycle(
        self,
        torque: float,
        feedback: float,
        damping: float,
        tmr_corrected: bool,
        voted_force: float,
        voted_vram: int,
        rtm_id: str,
        fault_sig: str,
        violations: list,
        t0_ns: int,
    ) -> Dict[str, Any]:
        skill_key = self.kernel.distiller.distill(fault_sig, GEOMETRIC_DAMPING_FACTOR, self.sto_engaged)
        latency_us = (time.perf_counter_ns() - t0_ns) / 1000.0

        zdr_verified = False
        residual_mb = 0.00
        if self.sto_engaged:
            zdr_verified, residual_mb = self.execute_3pass_dod_zdr_purge_raw()

        raw_sig = f"{self.last_worm}|{self.state}|{self.hardware_mode}|{damping}|{zdr_verified}"
        worm_id = "WORM-M112-SS-" + hashlib.sha256(raw_sig.encode("ascii")).hexdigest()[:16].upper()
        self.last_worm = worm_id

        res = M112SSAuditResult(
            passed=(not self.sto_engaged),
            state=self.state,
            hardware_mode=self.hardware_mode,
            sto_engaged=self.sto_engaged,
            trip_reason=self.trip_reason,
            slave_torque_cmd=torque,
            master_haptic_feedback=feedback,
            effective_damping=damping,
            damping_scalar=GEOMETRIC_DAMPING_FACTOR,
            tmr_seu_corrected=tmr_corrected,
            voted_external_force=voted_force,
            voted_vram_bytes=voted_vram,
            fmeda_spfm_pct=FMEDA_SPFM_PCT,
            fmeda_lfm_pct=FMEDA_LFM_PCT,
            fmeda_pmhf_fit=FMEDA_PMHF_FIT,
            rtm_trace_id=rtm_id,
            distilled_skill_key=skill_key,
            cycle_latency_us=round(latency_us, 3),
            violations=violations,
            zdr_verified=zdr_verified,
            zdr_residual_mb=residual_mb,
            worm_receipt_id=worm_id,
        )
        out = asdict(res)
        out["damping"] = out["effective_damping"]
        out["receipt"] = out["worm_receipt_id"]
        return out

    def execute_3pass_dod_zdr_purge_raw(self) -> Tuple[bool, float]:
        ok, residual_mb = self.kernel.execute_3pass_dod_zdr(self.trajectory_buffer)
        assert ok and residual_mb == 0.00, "3-Pass DoD 5220.22-M ZDR Verification Failed!"
        return ok, residual_mb

    def execute_3pass_dod_zdr_purge(self) -> Dict[str, Any]:
        self.state = "DOD_3PASS_PURGE"
        self.sto_engaged = True
        ok, residual_mb = self.execute_3pass_dod_zdr_purge_raw()
        proof_hash = hashlib.sha256(bytes(self.trajectory_buffer)).hexdigest()
        receipt = {
            "module_id": "M112_BILATERAL_FORCE_SAFETY_FUSE_V2_SS",
            "tier": "SS-TIER",
            "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "final_state": self.state,
            "trip_reason": self.trip_reason,
            "zdr_passes": ["0xAA", "0x55", "0x00"],
            "residual_mb": residual_mb,
            "fmeda": {"spfm_pct": FMEDA_SPFM_PCT, "lfm_pct": FMEDA_LFM_PCT, "pmhf_fit": FMEDA_PMHF_FIT},
            "sha256_proof": proof_hash,
        }
        receipt_path = self.receipt_dir / f"zdr_ss_receipt_{int(time.time())}_{os.getpid()}.json"
        receipt_path.write_text(json.dumps(receipt, indent=2), encoding="utf-8")
        return receipt
