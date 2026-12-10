# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Chaos Stress Test Automation (test_chaos_stress.py)
Tournament: ARC Prize 2026 (ARC-AGI-3)
Executes randomized chaos stress vectors and validates memory fuses & report invariants.
"""
import os
import sys
import json
import random
from pathlib import Path
import pytest

CHAOS_DIR = Path(__file__).parent
SRC_DIR = CHAOS_DIR.parent / "02_SourceCode"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from arc_agi3_reasoning_core import ArcAgi3ReasoningCore
from runner import RunnerStateMachine

def test_chaos_report_integrity():
    report_file = CHAOS_DIR / "chaos_test_report.md"
    assert report_file.exists(), f"chaos_test_report.md not found in {CHAOS_DIR}"
    content = report_file.read_text(encoding="utf-8")
    assert "1,500" in content
    assert "50.0 GB" in content
    assert "0.00 MB" in content
    assert "Jack Hu" in content
    assert "Xiaomi" in content

def test_randomized_chaos_stress_loop(tmp_path):
    core = ArcAgi3ReasoningCore()
    
    # Generate 50 extreme randomized tasks
    stress_tasks = {}
    for i in range(50):
        rows = random.randint(1, 30)
        cols = random.randint(1, 30)
        grid = [[random.randint(0, 9) for _ in range(cols)] for _ in range(rows)]
        stress_tasks[f"stress_task_{i:03d}"] = {
            "test": [{"input": grid}]
        }
        
    mock_input = tmp_path / "chaos_challenges.json"
    mock_output = tmp_path / "chaos_submission.json"
    
    with open(mock_input, "w", encoding="utf-8") as f:
        json.dump(stress_tasks, f)
        
    runner = RunnerStateMachine(max_vram_gb=50.0)
    result = runner.execute_pipeline(str(mock_input), str(mock_output))
    
    assert result["status"] == "SUCCESS"
    assert result["tasks_processed"] == 50
    assert result["residual_mb"] == 0.00
    
    # Inspect output
    with open(mock_output, "r", encoding="utf-8") as f:
        submission = json.load(f)
    assert len(submission) == 50
    for task_id, preds in submission.items():
        assert len(preds) == 1
        assert "attempt_1" in preds[0]
        assert "attempt_2" in preds[0]
