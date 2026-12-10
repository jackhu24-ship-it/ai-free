# -*- coding: utf-8 -*-
"""
Test Suite: test_agent_feature_dispatcher.py
Validates Acting Commander Xiaomi's supreme delegation authority to mount
1 to all 5 cognitive learning features onto any shipboard agent.
"""

import os
import sys
import tempfile
import pytest

# Ensure Level3 Orchestrator is in sys.path
orchestrator_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "05_中樞大腦與路由_Level3_Orchestrator"))
if orchestrator_dir not in sys.path:
    sys.path.insert(0, orchestrator_dir)

try:
    from agent_feature_dispatcher import AgentFeatureDispatcher, ALL_5_FEATURE_KEYS, COGNITIVE_FEATURES
except ImportError:
    import importlib.util
    target_file = os.path.join(orchestrator_dir, "agent_feature_dispatcher.py")
    spec = importlib.util.spec_from_file_location("agent_feature_dispatcher", target_file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    AgentFeatureDispatcher = mod.AgentFeatureDispatcher
    ALL_5_FEATURE_KEYS = mod.ALL_5_FEATURE_KEYS
    COGNITIVE_FEATURES = mod.COGNITIVE_FEATURES


def test_feature_catalog_completeness():
    assert len(ALL_5_FEATURE_KEYS) == 5
    assert "F1_SEARCH_ENGINE" in ALL_5_FEATURE_KEYS
    assert "F2_WORLD_MODEL" in ALL_5_FEATURE_KEYS
    assert "F3_REWARD_GUARD" in ALL_5_FEATURE_KEYS
    assert "F4_SKILL_MANAGER" in ALL_5_FEATURE_KEYS
    assert "F5_SLEEP_CONSOLIDATION" in ALL_5_FEATURE_KEYS


def test_dispatch_single_feature():
    dispatcher = AgentFeatureDispatcher()
    res = dispatcher.dispatch_features("agent_sapper_helper", ["F1_SEARCH_ENGINE"])
    assert res["status"] == "SUCCESS"
    assert res["dispatched_count"] == 1
    assert res["is_all_5_installed"] is False
    assert res["zdr_verified_mb"] == 0.00


def test_dispatch_all_5_features_to_agent():
    dispatcher = AgentFeatureDispatcher()
    res = dispatcher.dispatch_all_5_features("agent_office3_claude")
    assert res["status"] == "SUCCESS"
    assert res["total_features"] == 5
    assert res["is_all_5_installed"] is True
    assert res["zdr_verified_mb"] == 0.00

    agent_data = dispatcher.get_agent_features("agent_office3_claude")
    assert len(agent_data["installed_features"]) == 5
    for k in ALL_5_FEATURE_KEYS:
        assert k in agent_data["installed_features"]
        assert agent_data["installed_features"][k]["status"] == "ONLINE"


def test_persistence_and_revocation():
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
        tmp_path = tmp.name

    try:
        d1 = AgentFeatureDispatcher(registry_file=tmp_path)
        d1.dispatch_all_5_features("agent_xiaomi_deputy")
        
        # Load in another instance
        d2 = AgentFeatureDispatcher(registry_file=tmp_path)
        agent_data = d2.get_agent_features("agent_xiaomi_deputy")
        assert len(agent_data["installed_features"]) == 5

        # Revoke one
        rev = d2.revoke_feature("agent_xiaomi_deputy", "F4_SKILL_MANAGER")
        assert rev["status"] == "REVOKED"
        assert rev["zdr_residual_mb"] == 0.00
        
        # Check count is now 4
        assert len(d2.get_agent_features("agent_xiaomi_deputy")["installed_features"]) == 4
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
