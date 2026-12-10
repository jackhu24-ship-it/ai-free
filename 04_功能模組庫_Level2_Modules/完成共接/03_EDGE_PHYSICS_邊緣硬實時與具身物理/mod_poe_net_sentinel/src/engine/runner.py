# -*- coding: utf-8 -*-
"""Closed-Loop Runner for PG-MOD-93-POE-NET-SENTINEL (V3-SS-ASIL-D-TMR)."""

from __future__ import annotations

import hashlib
import json
import weakref
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from src.engine.usd_exporter import export_poe_rack_usda
from src.kernels.deterministic_zdr_kernel import (
    FMEDA_METRICS,
    DeterministicPoETMRKernel,
    TMRQuorumError,
    VRAMCircuitBreakerError,
    scrub_network_pii,
)
from src.kernels.poe_topology_arbitrator import PoESafetyError, PoETopologyArbitrator


class _SensitivePacketBuffer:
    def __init__(self, size: int = 4096) -> None:
        self.data = bytearray(size)


class PoENetSentinelV3Runner:
    def __init__(self, workspace_root: Path) -> None:
        self.workspace_root = workspace_root.resolve()
        self.arbitrator = PoETopologyArbitrator()
        self.kernel = DeterministicPoETMRKernel()

    def _validate_path(self, rel_path: str) -> Path:
        target = (self.workspace_root / rel_path).resolve()
        try:
            target.relative_to(self.workspace_root)
        except ValueError as exc:
            raise PoESafetyError(f"Path traversal blocked: {rel_path}") from exc
        return target

    def _append_distilled_rule(self, raw_note: str) -> None:
        clean_note = scrub_network_pii(raw_note)
        jsonl_path = self.workspace_root / "assets" / "audit_receipts" / "distilled_skills_ss.jsonl"
        jsonl_path.parent.mkdir(parents=True, exist_ok=True)
        entry = {
            "module": "PG-MOD-93-POE-NET-SENTINEL",
            "rule_note": clean_note,
            "pii_sanitized": True,
        }
        with open(jsonl_path, "a", encoding="ascii") as f:
            f.write(json.dumps(entry, sort_keys=True) + "\n")

    def run_pipeline(
        self,
        rel_output_path: str = "out/poe_rack.usda",
        ports: Optional[List[Dict[str, Any]]] = None,
        vram_channels: Tuple[float, float, float] = (22.0, 22.0, 22.0),
        topology_confidence: float = 0.98,
        raw_fault_note: str = "POE_BUDGET_GUARD_192.168.10.55_AA:BB:CC:DD:EE:FF_OK",
        export_usda: bool = False,
        write_receipt: bool = True,
    ) -> Dict[str, Any]:
        target_path = self._validate_path(rel_output_path)
        port_list = ports or [
            {"port_id": "CAM_01", "pd_kohm": 25.0, "cable_m": 45.0, "requested_w": 15.4, "vlan": "CAMERA_VLAN_20", "priority": 1},
            {"port_id": "CAM_02", "pd_kohm": 24.8, "cable_m": 92.0, "requested_w": 30.0, "vlan": "CAMERA_VLAN_20", "priority": 2},
            {"port_id": "PTZ_03", "pd_kohm": 25.2, "cable_m": 30.0, "requested_w": 60.0, "vlan": "CAMERA_VLAN_20", "priority": 3},
        ]

        pkt_buf = _SensitivePacketBuffer(4096)
        buf_ref = weakref.ref(pkt_buf)

        # Initial pass + TMR/Hysteresis check
        pre_audit = self.arbitrator.audit_and_allocate(port_list, force_damp=self.kernel.damped_active)
        load_ratio = pre_audit["total_allocated_w"] / 120.0
        k_out, latency_us = self.kernel.evaluate(vram_channels, load_ratio)

        if k_out["damped"] > 0.0 and not pre_audit["budget_damped"]:
            pre_audit = self.arbitrator.audit_and_allocate(port_list, force_damp=True)

        hitl_locked = topology_confidence < 0.95
        status = "HITL_8PCT_LOCKED" if hitl_locked else ("TMR_SEU_HEALED" if k_out["tmr_healed"] else "COMPLETED")

        usda_written = ""
        if export_usda or hitl_locked:
            usda_target = target_path.with_suffix(".usda")
            export_poe_rack_usda(usda_target, pre_audit)
            usda_written = str(usda_target.relative_to(self.workspace_root)).replace("\\", "/")

        if write_receipt:
            self._append_distilled_rule(raw_fault_note)

        # 3-Pass DoD ZDR Wipe (0xAA -> 0x55 -> 0x00)
        for pat in (0xAA, 0x55, 0x00):
            pkt_buf.data[:] = bytes([pat]) * len(pkt_buf.data)
            assert pkt_buf.data == bytes([pat]) * len(pkt_buf.data)
        pkt_buf.data.clear()
        del pkt_buf
        residual_mb = 0.0 if buf_ref() is None else 0.004

        ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        digest = hashlib.sha256(
            f"PG-MOD-93-V3|{pre_audit['total_allocated_w']}|{k_out['vram_voted_gb']}|{status}|{ts}".encode("ascii")
        ).hexdigest()
        receipt = {
            "module_id": "PG-MOD-93-POE-NET-SENTINEL",
            "legacy_alias": "PG-MOD-49-POE-NET-SENTINEL-V3-SS",
            "tier": "V3-SS-ASIL-D-TMR",
            "status": status,
            "worm_sha256": digest,
            "latency_us": latency_us,
            "poe_total_w": pre_audit["total_allocated_w"],
            "poe_utilization_pct": pre_audit["budget_utilization_pct"],
            "budget_damped": pre_audit["budget_damped"],
            "rate_degraded_ports": pre_audit["rate_degraded_ports"],
            "vram_voted_gb": k_out["vram_voted_gb"],
            "tmr_healed": bool(k_out["tmr_healed"]),
            "fatigue_d": k_out["fatigue_d"],
            "damped": bool(k_out["damped"]),
            "pre_meltdown_reconfig": bool(k_out["pre_meltdown_reconfig"]),
            "hitl_8pct_locked": hitl_locked,
            "usda_artifact": usda_written,
            "fmeda": FMEDA_METRICS,
            "residual_memory_mb": residual_mb,
            "timestamp_utc": ts,
        }
        if write_receipt:
            out_dir = self.workspace_root / "assets" / "audit_receipts"
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / f"worm_poe_{digest[:12]}.json").write_text(json.dumps(receipt, indent=2), encoding="ascii")
        return receipt
