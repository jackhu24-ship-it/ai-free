# -*- coding: utf-8 -*-
"""
Unit and integration tests for ARC-AGI-3 Source Code drawer:
Testing ArcAgi3ReasoningCore, RunnerStateMachine, dual candidate predictions, 50GB guard, and ZDR.
"""
import os
import sys
import json
import pytest

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from arc_agi3_reasoning_core import ArcAgi3ReasoningCore
from runner import RunnerStateMachine, MemoryGuardException

def test_core_solve_grid_task_candidates():
    core = ArcAgi3ReasoningCore()
    sample_task = {
        "train": [{"input": [[1, 2], [3, 4]], "output": [[4, 3], [2, 1]]}],
        "test": [{"input": [[5, 6], [7, 8]]}]
    }
    preds = core.solve_grid_task(sample_task)
    assert isinstance(preds, list)
    assert len(preds) == 1
    first_pred = preds[0]
    assert "attempt_1" in first_pred
    assert "attempt_2" in first_pred
    assert isinstance(first_pred["attempt_1"], list)
    assert isinstance(first_pred["attempt_2"], list)

def test_runner_state_machine_pipeline(tmp_path):
    mock_challenges_file = str(tmp_path / "mock_test_challenges.json")
    mock_submission_file = str(tmp_path / "test_submission.json")
    
    mock_data = {
        "007bbfb7": {
            "test": [{"input": [[0, 7], [7, 0]]}]
        },
        "00d62c1b": {
            "test": [{"input": [[3, 0, 3], [0, 3, 0]]}]
        }
    }
    with open(mock_challenges_file, "w", encoding="utf-8") as f:
        json.dump(mock_data, f)
        
    runner = RunnerStateMachine(max_vram_gb=50.0)
    result = runner.execute_pipeline(mock_challenges_file, mock_submission_file)
    
    assert result["status"] == "SUCCESS"
    assert result["state"] == "COMPLETED"
    assert result["tasks_processed"] == 2
    assert result["residual_mb"] == 0.00
    
    # Assert JSON contents
    with open(mock_submission_file, "r", encoding="utf-8") as f:
        sub = json.load(f)
    assert "007bbfb7" in sub
    assert "00d62c1b" in sub
    assert "attempt_1" in sub["007bbfb7"][0]
    assert "attempt_2" in sub["007bbfb7"][0]

def test_memory_guard_circuit_breaker():
    # Artificially set fuse threshold low to trigger circuit breaker
    runner = RunnerStateMachine(max_vram_gb=0.0001)
    with pytest.raises(MemoryGuardException):
        runner.check_memory_envelope()
    assert runner.state == "CIRCUIT_BREAKER"
