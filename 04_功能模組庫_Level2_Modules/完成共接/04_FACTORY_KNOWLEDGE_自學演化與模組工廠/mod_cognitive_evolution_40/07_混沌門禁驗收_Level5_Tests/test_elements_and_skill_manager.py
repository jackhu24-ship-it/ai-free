# -*- coding: utf-8 -*-
"""
Test Suite: test_elements_and_skill_manager.py
Validates Level 0 Elements (mcts_tree_node, zdr_purger) and Room 4 Skill Manager (Voyager paradigm).
Standard: ASIL-D Zero-Split-Brain x ZDR 0.00MB
"""

import os
import sys
import tempfile
import pytest

# Dynamic path resolution to find Level 0 and Room 4 in G drive or local
base_dir = os.path.dirname(os.path.abspath(__file__))
g_base = os.path.abspath(os.path.join(base_dir, ".."))

# Level 0 Elements
d02 = None
d04 = None
for item in os.listdir(g_base):
    if item.startswith("02_"):
        d02 = os.path.join(g_base, item)
    elif item.startswith("04_"):
        d04 = os.path.join(g_base, item)

if d02 and os.path.exists(d02):
    sys.path.insert(0, d02)
if d04 and os.path.exists(d04):
    sys.path.insert(0, os.path.join(d04, "04_skill_manager"))

# Fallback to local worktree if needed
sys.path.insert(0, r"C:\Users\user\.gemini\antigravity\worktrees\260803_opencode\lets_get_started")

from mcts_tree_node import MCTSNode
from zdr_purger import ZDRPurger
from skill_library_manager import SkillLibraryManager


def test_mcts_node_operations():
    root = MCTSNode(state="root_state")
    assert root.is_leaf is True
    assert root.visits == 0
    assert root.value == 0.0

    child = root.add_child(child_state="child_state_1", action="action_explore")
    assert root.is_leaf is False
    assert child.parent == root
    assert child.action == "action_explore"

    # Test backpropagation
    child.backpropagate(reward=1.0)
    assert child.visits == 1
    assert child.value == 1.0
    assert root.visits == 1
    assert root.value == 1.0


def test_zdr_purger_physical_clean():
    res = ZDRPurger.purge_all()
    assert res["status"] == "PURGED"
    assert res["zdr_residual_mb"] == 0.00
    assert res["verified"] is True
    assert ZDRPurger.verify_clean() is True


def test_voyager_skill_library_crud_and_execution():
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as tmp:
        tmp_path = tmp.name

    try:
        manager = SkillLibraryManager(storage_path=tmp_path)
        
        # Register a valid code skill
        code_str = """
val = context.get('input_val', 10)
result = val * 2
"""
        skill = manager.register_skill(
            name="double_integer_tool",
            code=code_str,
            description="Multiplies input value by 2",
            tags=["math", "arithmetic", "v1"]
        )
        assert skill["name"] == "double_integer_tool"
        assert len(manager.list_all_skills()) == 1

        # Retrieve skill
        found = manager.retrieve_skills("arithmetic")
        assert len(found) == 1
        assert found[0]["name"] == "double_integer_tool"

        # Execute skill
        res = manager.execute_skill("double_integer_tool", context={"input_val": 25})
        assert res == 50

        # Verify persistence
        manager2 = SkillLibraryManager(storage_path=tmp_path)
        assert len(manager2.list_all_skills()) == 1
        assert manager2.get_skill("double_integer_tool") is not None
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
