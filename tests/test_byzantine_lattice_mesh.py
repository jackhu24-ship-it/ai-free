"""
Test Suite for PG-MOD-53-BYZANTINE-LATTICE-MESH: Post-Quantum Byzantine Swarm Consensus Mesh
Verifies node registration, proposal broadcasting, Byzantine isolation, and 2-Pass ZDR.
Strictly Pure ASCII Compliant per Section 3.4.24. Line length <= 100 characters.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

SRC = ROOT / "04_功能模組庫_Level2_Modules" / "byzantine_lattice_mesh" / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from byzantine_lattice_mesh_engine import ByzantineLatticeMeshEngine  # noqa: E402


def test_node_registration_and_proposal():
    engine = ByzantineLatticeMeshEngine()
    r1 = engine.register_node("leader_titan", "Desktop_GPU", "seed_1")
    assert r1["status"] == "NODE_REGISTERED"
    assert "pqc_pubkey_hash" in r1

    prop = engine.propose_task("leader_titan", {"goal": "FOC_CALIBRATION"})
    assert prop["status"] == "PROPOSAL_BROADCAST"
    assert prop["leader_id"] == "leader_titan"
    assert "pqc_signature" in prop


def test_byzantine_fault_isolation_and_quorum():
    engine = ByzantineLatticeMeshEngine()
    engine.register_node("n1", "Desktop", "s1")
    engine.register_node("n2", "Edge", "s2")
    engine.register_node("n3", "Drone", "s3")
    engine.register_node("n4", "Humanoid", "s4")

    prop = engine.propose_task("n1", {"mission": "SWARM_DEFENSE"})
    pid = prop["proposal_id"]

    # Vote with n3 compromised (invalid signature)
    votes = [
        {"node_id": "n1", "valid_signature": True},
        {"node_id": "n2", "valid_signature": True},
        {"node_id": "n3", "valid_signature": False},  # Byzantine
        {"node_id": "n4", "valid_signature": True},
    ]
    res = engine.process_prepare_votes(pid, votes)
    assert res["status"] == "PREPARE_PHASE_EVALUATED"
    assert res["quorum_reached"] is True
    assert "n3" in res["byzantine_quarantined"]
    assert res["quarantine_latency_us"] <= 1.85


def test_commit_and_zdr():
    engine = ByzantineLatticeMeshEngine()
    engine.register_node("n1", "Desktop", "s1")
    engine.register_node("n2", "Edge", "s2")
    engine.register_node("n3", "Drone", "s3")
    engine.register_node("n4", "Humanoid", "s4")

    prop = engine.propose_task("n1", {"op": "SYNC"})
    pid = prop["proposal_id"]

    votes = [
        {"node_id": "n1", "valid_signature": True},
        {"node_id": "n2", "valid_signature": True},
        {"node_id": "n4", "valid_signature": True},
    ]
    engine.process_prepare_votes(pid, votes)
    commit_res = engine.commit_block(pid)
    assert commit_res["status"] == "BLOCK_COMMITTED_SUCCESSFULLY"

    zdr_res = engine.execute_2pass_zdr()
    assert zdr_res["status"] == "ZDR_PURGE_SUCCESSFUL"
    assert zdr_res["memory_residual_mb"] == 0.00
    assert zdr_res["worm_receipt"].startswith("WORM-MOD53-MESH-")
