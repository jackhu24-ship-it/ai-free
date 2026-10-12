"""
Unit Tests for BasePhantomModule (Four-Phase Lifecycle, VRAM Breach, ZDR Purge)
Path: tests/test_base_phantom_module_closure.py
"""

import pytest
from src.engine.modules.base import (
    BasePhantomModule,
    GeometryContractError,
    VRAMGuardBreachError
)


class MockPhantomOperator(BasePhantomModule):
    """Concrete subclass for testing four-phase lifecycle."""

    def _phase1_ingress(self, payload):
        q = payload.get("quaternion")
        if q is not None:
            norm_sq = sum(x * x for x in q)
            if abs(norm_sq - 1.0) > 1e-3:
                raise GeometryContractError(f"四元數未正規化: ||q||^2 = {norm_sq:.4f}")
        return payload

    def _phase3_compute(self, scratchpad):
        val = scratchpad.get("val", 10.0)
        intermediate = [val * 2.5, val * 3.5]
        out = val * 5.0
        return out, [intermediate]


def test_base_phantom_module_normal_lifecycle():
    """Validates nominal lifecycle execution and ZDR audit receipt."""
    op = MockPhantomOperator(name="NominalOp")
    payload = {
        "quaternion": [1.0, 0.0, 0.0, 0.0],
        "val": 20.0
    }
    res = op(payload)

    assert res["status"] == "SUCCESS"
    assert res["result"] == 100.0
    assert res["audit_receipt"]["module"] == "NominalOp"
    assert res["audit_receipt"]["zdr_verified"] is True
    assert res["audit_receipt"]["memory_reclaimed"] is True


def test_base_phantom_module_geometry_contract_error():
    """Validates Phase 1 interception of distorted quaternion."""
    op = MockPhantomOperator(name="StrictGeometryOp")
    bad_payload = {
        "quaternion": [2.0, 0.0, 0.0, 0.0], # norm = 2.0 != 1.0
        "val": 10.0
    }
    with pytest.raises(GeometryContractError) as exc:
        op(bad_payload)
    assert "四元數未正規化" in str(exc.value)


def test_base_phantom_module_vram_breach_error():
    """Validates Phase 2 circuit breaker when memory exceeds limit bytes."""
    op = MockPhantomOperator(name="VRAMProtectedOp", vram_limit_bytes=1000)
    over_payload = {
        "estimated_bytes": 5000, # Exceeds 1000 limit
        "val": 5.0
    }
    with pytest.raises(VRAMGuardBreachError) as exc:
        op(over_payload)
    assert "顯存突破硬上限" in str(exc.value)
