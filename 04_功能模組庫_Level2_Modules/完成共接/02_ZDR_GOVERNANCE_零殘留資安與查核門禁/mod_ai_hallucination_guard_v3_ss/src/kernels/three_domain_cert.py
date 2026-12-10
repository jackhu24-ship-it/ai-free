#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM Grid :: PG-MOD-88-HALLUCINATION-GUARD V3-SS
Three-domain certification block (DO-254 DAL-A / ISO 26262 ASIL-D / RTM) plus
the anti-SEU execution-mode switch (SIL_MOCK <-> HIL_PHYSICAL).

This module is the evidence layer: it never judges a hallucination itself, it
only proves that the judging kernel is built to the required integrity level
and that every requirement is traceable in both directions.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from src.kernels.hallucination_guard_kernel import (
    ALIAS,
    EXECUTION_MODES,
    MODULE_ID,
    RTM_REQUIREMENTS,
    VERSION,
    FmedaCalculator,
    TmrVoter,
    verify_rtm,
)

CERT_VERSION = "v3.0-SS"


class ExecutionModeGate:
    """Anti-SEU execution switch. HIL_PHYSICAL demands a hardware ack token
    before any verdict is allowed to leave the module."""

    def __init__(self, mode: str = "SIL_MOCK", hil_ack: bool = False) -> None:
        if mode not in EXECUTION_MODES:
            raise ValueError(f"unknown execution mode: {mode}")
        self.mode = mode
        self.hil_ack = hil_ack

    @property
    def armed(self) -> bool:
        return self.mode == "SIL_MOCK" or self.hil_ack

    def as_dict(self) -> Dict[str, Any]:
        return {
            "mode": self.mode,
            "hil_ack": self.hil_ack,
            "armed": self.armed,
            "modes_supported": list(EXECUTION_MODES),
            "action": "PASS" if self.armed else "HARD_STOP_HIL_REQUIRED",
        }


class ThreeDomainCertifier:
    """Issues the three-domain certificate consumed by the sealing script."""

    def __init__(self) -> None:
        self.fmeda = FmedaCalculator()
        self.tmr = TmrVoter()

    def certify(
        self,
        implemented_operators: List[str],
        executed_tests: List[str],
        tmr_fault_injection: Optional[Dict[str, Any]] = None,
        execution_mode: str = "SIL_MOCK",
        hil_ack: bool = False,
    ) -> Dict[str, Any]:
        fmeda = self.fmeda.compute()
        rtm = verify_rtm(implemented_operators, executed_tests)
        gate = ExecutionModeGate(execution_mode, hil_ack)

        fault = tmr_fault_injection or {"votes": [True, True, False], "expected_result": True}
        vote = self.tmr.vote(list(fault["votes"]))
        tmr_ok = (
            vote["result"] == fault["expected_result"]
            and vote["fault_detected"] is True
            and vote["agreement"] >= round(2.0 / 3.0, 4)  # 2-of-3 = 0.6667
        )

        cert = {
            "module_id": MODULE_ID,
            "alias": ALIAS,
            "version": VERSION,
            "cert_version": CERT_VERSION,
            "issued_utc": datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
            "do254": {
                "level": "DAL-A",
                "technique": "TMR_TRIPLE_REDUNDANT_VOTE",
                "fault_injection": fault,
                "vote": vote,
                "pass": tmr_ok,
            },
            "iso26262": {"asil": "ASIL-D", "fmeda": fmeda, "pass": fmeda["pass"]},
            "traceability": {"direction": "BIDIRECTIONAL", "rtm": rtm, "pass": rtm["pass"]},
            "anti_seu": {"execution_gate": gate.as_dict(), "pass": gate.armed},
        }
        cert["pass"] = all(
            [cert["do254"]["pass"], cert["iso26262"]["pass"],
             cert["traceability"]["pass"], cert["anti_seu"]["pass"]]
        )
        digest = hashlib.sha256(
            json.dumps({k: v for k, v in cert.items() if k != "issued_utc"},
                       sort_keys=True, default=str).encode("utf-8")
        ).hexdigest()
        cert["certificate_sha256"] = digest
        cert["certificate_id"] = f"CERT-PG88V3-{digest[:16].upper()}"
        return cert

    @staticmethod
    def requirement_table() -> List[Dict[str, Any]]:
        return [
            {"req_id": r[0], "requirement": r[1], "operator": r[2], "tests": r[3]}
            for r in RTM_REQUIREMENTS
        ]
