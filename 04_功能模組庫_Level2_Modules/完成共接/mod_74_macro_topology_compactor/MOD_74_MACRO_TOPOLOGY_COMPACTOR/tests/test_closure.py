# -*- coding: utf-8 -*-
"""Test closure for MOD_74_MACRO_TOPOLOGY_COMPACTOR."""

import os
import sys

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(base_dir, "src"))

from macro_topology_compactor import MacroTopologyCompactor, run_compactor  # noqa: E402


def test_cognitive_bandwidth_limit():
    compactor = MacroTopologyCompactor(max_allowed_nodes=4)
    mmd_valid = """
    graph LR
        subgraph Phase_1 [Phase 1: Ingress]
        end
        subgraph Phase_2 [Phase 2: Core]
        end
        subgraph Phase_3 [Phase 3: Egress]
        end
    """
    res = compactor.load_topology_graph(mmd_valid)
    assert res["status"] == "PASS"
    assert res["visible_macro_nodes"] == 3
    assert res["visible_macro_nodes"] <= 4


def test_bandwidth_violation_raises():
    compactor = MacroTopologyCompactor(max_allowed_nodes=4)
    mmd_invalid = """
    graph LR
        subgraph P1 [P1]
        end
        subgraph P2 [P2]
        end
        subgraph P3 [P3]
        end
        subgraph P4 [P4]
        end
        subgraph P5 [P5]
        end
    """
    try:
        compactor.load_topology_graph(mmd_invalid)
        assert False, "Should have raised ValueError"
    except ValueError as e:
        assert "Cognitive bandwidth violated" in str(e)


def test_full_closure_and_zdr():
    d_path = os.path.join(base_dir, "diagrams", "01_topology.mmd")
    r_path = os.path.join(base_dir, "assets", "audit_receipts", "mod_74_receipt.json")
    out = run_compactor(d_path, r_path)

    assert out["status"] == "PASS"
    assert out["visible_macro_nodes"] == 3
    assert out["zdr_residual_mb"] == 0.00
    assert os.path.exists(r_path)
