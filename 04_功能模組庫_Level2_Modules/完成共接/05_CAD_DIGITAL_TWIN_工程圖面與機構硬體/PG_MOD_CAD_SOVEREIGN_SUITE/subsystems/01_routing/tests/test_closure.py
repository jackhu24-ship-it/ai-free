"""
Unit Closure & ASIL-D Defense Verification for MOD_AUTOCAD_ROUTING
"""
import pytest
import numpy as np
from pydantic import ValidationError

from ..src.ingress.validator import LayerConfig, GeometryNode, RoutingCommand
from ..src.scheduler.spatial_guard import SpatialStagingArena, TensorArenaBuffer
from ..src.core.routing_engine import AutoCADRoutingEngine
from ..src.egress.audit_export import EgressGovernanceManager
from ..src.engine.mod_autocad_routing import RoutingPipelineOrchestrator


def test_phase1_validation_success():
    payload = {
        "command_id": "CMD_001",
        "layer": {
            "name": "ELEC_POWER_BUS",
            "color_index": 1,
            "linetype": "Continuous",
            "lineweight": 0.70
        },
        "nodes": [
            {"x": 0.0, "y": 0.0, "z": 0.0},
            {"x": 100.0, "y": 0.0, "z": 0.0},
            {"x": 100.0, "y": 50.0, "z": 0.0}
        ],
        "fillet_radius": 5.0,
        "is_closed": False
    }
    cmd = RoutingCommand(**payload)
    assert cmd.command_id == "CMD_001"
    assert len(cmd.nodes) == 3


def test_phase1_duplicate_consecutive_nodes_blocked():
    payload = {
        "command_id": "CMD_DUPLICATE_ERR",
        "layer": {
            "name": "ELEC_SIGNAL",
            "color_index": 3,
            "linetype": "CENTER",
            "lineweight": 0.25
        },
        "nodes": [
            {"x": 0.0, "y": 0.0, "z": 0.0},
            {"x": 0.0, "y": 0.0, "z": 0.0},
            {"x": 50.0, "y": 0.0, "z": 0.0}
        ]
    }
    with pytest.raises(ValidationError) as exc:
        RoutingCommand(**payload)
    assert "Duplicate consecutive nodes" in str(exc.value)


def test_phase2_staging_arena():
    arena = SpatialStagingArena(max_vertices=10)
    nodes = [
        GeometryNode(x=10.0, y=20.0, z=0.0),
        GeometryNode(x=30.0, y=40.0, z=0.0)
    ]
    staged = arena.stage_nodes(nodes)
    assert staged.shape == (2, 3)
    assert staged[0, 0] == 10.0
    assert staged[1, 1] == 40.0


def test_phase3_core_engine_compute():
    engine = AutoCADRoutingEngine(tolerance=1e-4)
    nodes_arr = np.array([
        [0.0, 0.0, 0.0],
        [100.0, 0.0, 0.0],
        [100.0, 100.0, 0.0]
    ], dtype=np.float32)
    buf = TensorArenaBuffer(nodes_arr)
    res = engine.compute_polyline_mesh(buf, fillet_radius=2.0, is_closed=True)
    assert res["status"] == "COMPUTED_SUCCESS"
    assert res["segment_count"] == 3
    assert len(res["dxf_entities"]) >= 3


def test_phase4_zdr_and_audit():
    staged = TensorArenaBuffer(np.ones((3, 3), dtype=np.float32) * 42.0)
    res = {"status": "TEST_OK", "val": 123}
    egress = EgressGovernanceManager.package_and_purge(res, staged)
    assert egress["governance_status"] == "ZDR_CLEARED_AND_AUDITED"
    assert len(egress["audit_sha256"]) == 64
    assert np.all(staged.raw == 0.0)


def test_full_pipeline_orchestrator():
    orchestrator = RoutingPipelineOrchestrator()
    payload = {
        "command_id": "CMD_E2E_001",
        "layer": {
            "name": "MECH_CONTOUR",
            "color_index": 7,
            "linetype": "Continuous",
            "lineweight": 0.50
        },
        "nodes": [
            {"x": 0.0, "y": 0.0, "z": 0.0},
            {"x": 200.0, "y": 0.0, "z": 0.0},
            {"x": 200.0, "y": 150.0, "z": 0.0},
            {"x": 0.0, "y": 150.0, "z": 0.0}
        ],
        "fillet_radius": 10.0,
        "is_closed": True
    }
    output = orchestrator.execute(payload)
    assert output["governance_status"] == "ZDR_CLEARED_AND_AUDITED"
    assert "audit_sha256" in output
    assert output["payload"]["segment_count"] == 4
    print("ALL TESTS PASSED SUCCESSFULLY!")


if __name__ == "__main__":
    test_phase1_validation_success()
    test_phase1_duplicate_consecutive_nodes_blocked()
    test_phase2_staging_arena()
    test_phase3_core_engine_compute()
    test_phase4_zdr_and_audit()
    test_full_pipeline_orchestrator()
