# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'tools')))

from standby_wake_orchestrator import StandbyWakeOrchestrator


class TestInterstellar2ReadinessSuite(unittest.TestCase):
    def test_standby_wake_orchestrator(self):
        orch = StandbyWakeOrchestrator()
        res = orch.execute_wake_up_sequence()
        self.assertEqual(res["overall_status"], "ALL_AGENTS_AWAKENED_AND_READY")
        self.assertTrue(res["handoff_verified"])
        self.assertEqual(len(res["agents_readiness"]), 5)

    def test_specs_exist(self):
        arch_spec = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'architecture', '20270301_INTERSTELLAR_2_0_HYPER_DIMENSIONAL_SPEC.md'))
        ai_eval = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'ai', '20270302_NEXTGEN_EMBODIED_INTERSTELLAR_AI_EVALUATION.md'))
        self.assertTrue(os.path.exists(arch_spec))
        self.assertTrue(os.path.exists(ai_eval))


if __name__ == '__main__':
    unittest.main()
