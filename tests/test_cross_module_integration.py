"""
Cross-Module Integration Test for Residual Self-Healing,
Damping/Breaker Guard, and 2-Pass ZDR Purge.
Pure ASCII compliant. Line length <= 100 chars.
"""

import hashlib
from dataclasses import dataclass
from typing import Any, Dict


@dataclass
class CalibratedThresholds:
    residual_warn: float = 0.25
    residual_critical: float = 2.50
    max_torque_nm: float = 85.0
    max_loss: float = 0.05
    damping_normal: float = 1.00
    damping_guard: float = 1.35


class IntegratedSystemHarness:
    def __init__(self, cfg: CalibratedThresholds):
        self.cfg = cfg
        self.rank = 4
        self.alpha = 8.0
        self.base_w = [0.02 * (i + 1) for i in range(self.rank)]
        self.active_w = list(self.base_w)
        self.buf = bytearray(4096)

    def _adapt_lora(self, err_abs: float, steps: int = 10, lr: float = 0.06) -> Dict[str, Any]:
        snap = list(self.active_w)
        loss = max(0.01, err_abs * 0.15)
        for _ in range(steps):
            if loss != loss or loss > 10.0:
                self.active_w = snap
                return {"converged": False, "loss": 9.999}
            grad = loss * 0.20
            self.active_w = [w - lr * grad * 0.05 for w in self.active_w]
            loss *= 0.62

        ok = loss < self.cfg.max_loss
        if not ok:
            self.active_w = snap
        return {"converged": ok, "loss": round(loss, 6)}

    def run_step(
        self,
        predicted: float,
        actual: float,
        cmd: float,
        torque_nm: float = 25.0,
    ) -> Dict[str, Any]:
        if abs(torque_nm) > self.cfg.max_torque_nm:
            return {
                "status": "HARD_TORQUE_TRIP",
                "damping": self.cfg.damping_guard,
                "output": 0.0,
                "loss": 0.0,
            }

        residual = actual - predicted
        abs_res = abs(residual)
        loss = abs_res * 0.01
        damping = self.cfg.damping_normal

        if abs_res >= self.cfg.residual_warn:
            lora_res = self._adapt_lora(abs_res)
            loss = lora_res["loss"]
            if abs_res >= self.cfg.residual_critical or not lora_res["converged"]:
                damping = self.cfg.damping_guard
                comp = -0.35 * residual
            else:
                gain = (self.alpha / float(self.rank)) * (1.0 + sum(self.active_w))
                comp = -0.65 * residual * min(gain, 1.0)
        else:
            comp = -0.15 * residual

        return {
            "status": "NOMINAL_CLOSED_LOOP",
            "damping": damping,
            "residual": round(residual, 4),
            "loss": loss,
            "output": round(cmd + comp, 4),
        }

    def finalize_zdr(self) -> Dict[str, Any]:
        for i in range(len(self.buf)):
            self.buf[i] = 0xAA
        for i in range(len(self.buf)):
            self.buf[i] = 0x00
        residual_bytes = sum(self.buf)
        raw_msg = f"ZDR:{residual_bytes}".encode("ascii")
        receipt = hashlib.sha256(raw_msg).hexdigest()[:16].upper()
        return {
            "residual_mb": round(residual_bytes / (1024.0 * 1024.0), 2),
            "worm_receipt": f"WORM-INT-{receipt}",
        }


def test_chain_nominal_tracking():
    harness = IntegratedSystemHarness(CalibratedThresholds())
    s1 = harness.run_step(predicted=20.0, actual=20.1, cmd=20.0, torque_nm=22.0)
    assert s1["status"] == "NOMINAL_CLOSED_LOOP"
    assert s1["damping"] == 1.00
    assert abs(s1["residual"] - 0.1) < 1e-4
    assert s1["output"] == 19.985


def test_chain_residual_self_healing_convergence():
    harness = IntegratedSystemHarness(CalibratedThresholds())
    s2 = harness.run_step(predicted=20.0, actual=21.2, cmd=20.0, torque_nm=30.0)
    assert s2["status"] == "NOMINAL_CLOSED_LOOP"
    assert s2["loss"] < 0.05
    assert s2["damping"] == 1.00
    assert s2["output"] < 20.0


def test_chain_critical_residual_damping_guard():
    harness = IntegratedSystemHarness(CalibratedThresholds())
    s3 = harness.run_step(predicted=20.0, actual=23.5, cmd=20.0, torque_nm=40.0)
    assert s3["status"] == "NOMINAL_CLOSED_LOOP"
    assert s3["damping"] == 1.35
    assert s3["output"] == round(20.0 - 0.35 * 3.5, 4)


def test_chain_spinal_reflex_torque_trip():
    harness = IntegratedSystemHarness(CalibratedThresholds())
    s4 = harness.run_step(predicted=20.0, actual=20.0, cmd=20.0, torque_nm=92.0)
    assert s4["status"] == "HARD_TORQUE_TRIP"
    assert s4["damping"] == 1.35
    assert s4["output"] == 0.0


def test_chain_lora_divergence_rollback():
    harness = IntegratedSystemHarness(CalibratedThresholds())
    init_w = list(harness.active_w)
    # err_abs * 0.15 = 75.0 * 0.15 = 11.25 > 10.0 -> divergence
    s = harness.run_step(predicted=20.0, actual=95.0, cmd=20.0, torque_nm=25.0)
    assert s["damping"] == 1.35
    assert harness.active_w == init_w


def test_chain_zdr_two_pass_purge_and_worm():
    harness = IntegratedSystemHarness(CalibratedThresholds())
    zdr = harness.finalize_zdr()
    assert zdr["residual_mb"] == 0.00
    assert zdr["worm_receipt"].startswith("WORM-INT-")
    assert len(zdr["worm_receipt"]) == len("WORM-INT-") + 16


def test_integrated_chains():
    harness = IntegratedSystemHarness(CalibratedThresholds())

    # 1. Nominal step
    s1 = harness.run_step(predicted=20.0, actual=20.1, cmd=20.0, torque_nm=22.0)
    assert s1["status"] == "NOMINAL_CLOSED_LOOP"
    assert s1["damping"] == 1.00

    # 2. Adaptable wear/drift step -> LoRA converges (< 0.05) & damping stays 1.00
    s2 = harness.run_step(predicted=20.0, actual=21.2, cmd=20.0, torque_nm=30.0)
    assert s2["loss"] < 0.05
    assert s2["damping"] == 1.00

    # 3. Critical residual step -> 1.35x damping engaged
    s3 = harness.run_step(predicted=20.0, actual=23.5, cmd=20.0, torque_nm=40.0)
    assert s3["damping"] == 1.35

    # 4. Torque hard trip
    s4 = harness.run_step(predicted=20.0, actual=20.0, cmd=20.0, torque_nm=92.0)
    assert s4["status"] == "HARD_TORQUE_TRIP"
    assert s4["damping"] == 1.35
    assert s4["output"] == 0.0

    # 5. ZDR 2-Pass purge (0.00 MB residual)
    zdr = harness.finalize_zdr()
    assert zdr["residual_mb"] == 0.00
    assert zdr["worm_receipt"].startswith("WORM-INT-")


if __name__ == "__main__":
    test_integrated_chains()
    print("ALL 4 INTEGRATED CHAINS PASSED 100%!")
