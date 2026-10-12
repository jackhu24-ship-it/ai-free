"""
Unit Tests for Full-Mesh Connectivity (Three Offices & Gemini Brain Chief of Staff)
Covers:
- Node 0: Brain Contract Injection
- Node 1: Office 1 Quaternion Norm & Multisig Verification
- Node 2: Office 2 Infra & Geometry Bias Direct Pipe (No Bypass)
- Node 3: Office 3 Neural Step & 33% Critic Damping Boost (1.35x)
- Node 4: Office 1 ZDR Bitwise Wipe & Git SHA-256 Seal
- Ingress Rejection on Distorted Quaternion
"""

import pytest
from src.engine.pipeline.full_mesh_connectivity_orchestrator import FullMeshConnectivityOrchestrator


def test_full_mesh_connectivity_end_to_end_pass():
    """Validates complete 5-node full-mesh traversal with 100% PASS."""
    orchestrator = FullMeshConnectivityOrchestrator(hardware_vram_gb=80.0)

    res = orchestrator.run_full_mesh_pipeline(
        task_id="CONN_TEST_4D_202610",
        prompt="Spiral Transit in High-Velocity Geometric Corridor",
        quaternion=[1.0, 0.0, 0.0, 0.0],
        total_steps=10
    )

    assert res["status"] == "ALL_PASS_FULL_MESH_CERTIFIED"
    assert res["task_id"] == "CONN_TEST_4D_202610"
    assert res["ingress_norm"] == 1.0
    assert res["vram_ceiling_gb"] == 65.60
    assert len(res["critic_events"]) == 1
    assert res["critic_events"][0]["action"] == "BOOST_1.35X_DAMPING"
    assert res["critic_events"][0]["status"] == "CORRECTED"
    assert len(res["video_sha256"]) == 64
    assert len(res["git_commit_seal"]) == 64
    assert res["zdr_verified"] is True


def test_full_mesh_connectivity_ingress_rejection():
    """Validates Office 1 gate rejection on unnormalized quaternion."""
    orchestrator = FullMeshConnectivityOrchestrator(hardware_vram_gb=80.0)

    # Distorted quaternion with norm != 1.0 (e.g. [2.0, 0.0, 0.0, 0.0])
    with pytest.raises(ValueError) as exc:
        orchestrator.run_full_mesh_pipeline(
            task_id="BAD_QUAT_TEST",
            quaternion=[2.0, 0.0, 0.0, 0.0]
        )
    assert "相機四元數未正規化" in str(exc.value)
