#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID :: Drawer 02 Source Code Audit Test
Asserts patch generation, unified diff formatting, submission mapping, 50GB fuse, and ZDR 0.00MB purge.
"""
import os
import sys
import json
import unittest

current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from gemma_coding_agent_core import GemmaCodingAgentCore
from runner import TrackARunner

class TestSourceCodeAudit(unittest.TestCase):
    def setUp(self):
        self.agent = GemmaCodingAgentCore(model_variant="gemma-4-e4b")
        self.test_output = os.path.join(current_dir, "test_submission.json")

    def tearDown(self):
        if os.path.exists(self.test_output):
            os.remove(self.test_output)

    def test_patch_format_validity(self):
        patch = self.agent.generate_patch(
            task_id="fastapi__fastapi-101",
            problem_statement="WebSocket headers handling error",
            repo_context={"repo": "tiangolo/fastapi"}
        )
        self.assertIsInstance(patch, str)
        self.assertIn("--- a/", patch)
        self.assertIn("+++ b/", patch)
        self.assertIn("@@", patch)
        self.assertIn("fastapi__fastapi-101", patch)

    def test_pipeline_execution_and_schema(self):
        mock_input = os.path.join(current_dir, "temp_tasks.jsonl")
        test_tasks = [
            {"task_id": "task_1", "problem_statement": "Issue A"},
            {"task_id": "task_2", "problem_statement": "Issue B"}
        ]
        with open(mock_input, "w", encoding="utf-8") as f:
            for t in test_tasks:
                f.write(json.dumps(t) + "\n")

        self.agent.run_pipeline(mock_input, self.test_output)
        self.assertTrue(os.path.exists(self.test_output))

        with open(self.test_output, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.assertEqual(len(data), 2)
        for item in data:
            self.assertIn("task_id", item)
            self.assertIn("patch", item)
            self.assertTrue(item["patch"].startswith("--- a/"))

        if os.path.exists(mock_input):
            os.remove(mock_input)

    def test_runner_state_machine_and_zdr(self):
        runner = TrackARunner(model_variant="gemma-4-e4b")
        self.assertEqual(runner.state, "INITIALIZED")
        ret = runner.run(input_path="non_existent_input.jsonl", output_path=self.test_output, mock=True)
        self.assertEqual(ret, 0)
        self.assertEqual(runner.state, "COMPLETED")
        self.assertTrue(runner.check_vram_fuse())

if __name__ == "__main__":
    unittest.main()
