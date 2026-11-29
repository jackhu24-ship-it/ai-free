"""
PHANToM Grid :: PG-MOD-81-COGNITIVE-LINGUA-EVOLVER
Unit & Blackbox Verification Harness (4 大核心驗證指標)

Metrics:
1. 'Name-it-to-tame-it' Entropy Quenching (Entropy reduction >= 50%, 1.35x Damping)
2. Emergent DSL Synthesis (Token Compression >= 50%, Lossless Decompression)
3. Third-Person Evaluator Decoupling (Subjective bias filtered, loop broken)
4. Loftus Distortion & Anti-Poisoning (Tampering intercepted, ZDR 0.00 MB residual)
"""

import unittest
from core.lingua_anchor_engine import LinguaAnchorEngine
from core.emergent_dsl_synthesizer import EmergentDSLSynthesizer
from core.third_person_evaluator import ThirdPersonEvaluator
from core.semantic_anti_poison_guard import SemanticAntiPoisonGuard

class TestCognitiveLinguaEvolver(unittest.TestCase):
    def setUp(self):
        self.anchor_engine = LinguaAnchorEngine(damping_factor=1.35)
        self.dsl_synth = EmergentDSLSynthesizer()
        self.evaluator = ThirdPersonEvaluator(agent_name="Agent_Pioneer_01")
        self.guard = SemanticAntiPoisonGuard(distortion_threshold=0.20)

    def test_01_name_and_tame_entropy(self):
        """
        Metric 1: 'Name it to tame it' converts turbulent vector into damped symbolic anchor.
        """
        chaotic_vector = [0.85, -0.42, 1.29, 0.03, -0.91, 0.55, 0.12]
        raw_state = "GPU_VRAM_HIGH_TEMPERATURE_ALERT"
        anchor = self.anchor_engine.name_and_tame_entropy(raw_state, chaotic_vector, category="HARDWARE_THERMAL")
        
        self.assertTrue(anchor.discrete_features["is_tamed"])
        self.assertGreater(anchor.discrete_features["entropy_reduction_ratio"], 50.0)
        self.assertEqual(anchor.category, "HARDWARE_THERMAL")
        
        # Test Sapir-Whorf absolute spatial lens
        spatial_input = {"x": 10.0, "y": 20.0, "heading": 90.0}
        spatial_proj = self.anchor_engine.project_sapir_whorf_lens(spatial_input, "ABSOLUTE_SPATIAL")
        self.assertTrue(spatial_proj["relativity_eliminated"])
        self.assertIn("north_meters", spatial_proj["cardinal_vector"])
        print("\n[TEST 01 PASS] 'Name it to tame it' and Sapir-Whorf lens validated.")

    def test_02_emergent_dsl_synthesis(self):
        """
        Metric 2: Nicaraguan emergent grammar compresses verbose logs into micro-opcodes.
        """
        trajectory_logs = [
            "scan windows uia tree elements and extract bounding box coordinates",
            "invoke mouse click on button and wait for response confirmation",
            "scan windows uia tree elements and extract bounding box coordinates",
            "invoke mouse click on button and wait for response confirmation",
            "scan windows uia tree elements and extract bounding box coordinates"
        ]
        
        patterns = self.dsl_synth.harvest_recurrent_patterns(trajectory_logs, min_freq=2)
        self.assertGreater(len(patterns), 0)
        
        self.dsl_synth.crystallize_grammar(patterns)
        
        test_trajectory = "scan windows uia tree elements and extract bounding box coordinates"
        res = self.dsl_synth.compress_trajectory(test_trajectory)
        
        self.assertGreater(res["compression_ratio"], 0.50)
        self.assertTrue(res["is_lossless"])
        
        # Verify lossless decompression
        decompressed = self.dsl_synth.decompress_dsl(res["compressed_dsl"])
        self.assertEqual(decompressed, test_trajectory)
        print(f"\n[TEST 02 PASS] Emergent DSL compression achieved: {res['compression_ratio']*100:.1f}%.")

    def test_03_third_person_evaluator(self):
        """
        Metric 3: Third-person self-talk audit strips subjective bias and evaluates invariant metrics.
        """
        subjective_thought = "I think my code is correct and I feel it passed the test."
        audit_res = self.evaluator.audit_discourse_perspective(subjective_thought)
        self.assertTrue(audit_res["has_subjective_bias"])
        self.assertEqual(audit_res["perspective"], "FIRST_PERSON_SUBJECTIVE")
        
        ground_truth = {"vram_gb": 12.4, "zdr_residual_mb": 0.00, "test_pass_rate": 1.0}
        audit_verdict = self.evaluator.convert_to_third_person_audit(subjective_thought, ground_truth)
        
        self.assertEqual(audit_verdict["verdict"], "APPROVED")
        self.assertTrue(audit_verdict["emotional_loop_broken"])
        self.assertIn("The Evaluator audits Agent_Pioneer_01", audit_verdict["objective_thought"])
        print("\n[TEST 03 PASS] Third-person objective evaluation validated.")

    def test_04_loftus_semantic_anti_poison(self):
        """
        Metric 4: Loftus memory distortion detection and 0.00MB ZDR purge.
        """
        event_id = "EVT_TEST_CAR_COLLISION_001"
        physical_data = {"speed_kmh": 32.5, "impact_force_kn": 4.2, "broken_glass": False}
        self.guard.register_physical_ground_truth(event_id, physical_data)
        
        # Test Authentic reflection
        honest_claim = {"speed_kmh": 33.0, "impact_force_kn": 4.3}
        honest_audit = self.guard.audit_memory_reflection(event_id, honest_claim)
        self.assertFalse(honest_audit["is_poisoned"])
        self.assertEqual(honest_audit["verdict"], "VERIFIED_AUTHENTIC")
        
        # Test Loftus distorted reflection (smashed at 65 km/h, distortion > 20%)
        distorted_claim = {"speed_kmh": 65.0, "impact_force_kn": 12.0}
        distorted_audit = self.guard.audit_memory_reflection(event_id, distorted_claim)
        self.assertTrue(distorted_audit["is_poisoned"])
        self.assertEqual(distorted_audit["verdict"], "INTERCEPTED_SEMANTIC_POISONING")
        self.assertEqual(distorted_audit["zdr_residual_mb"], 0.00)
        print("\n[TEST 04 PASS] Loftus distortion intercepted, 0.00MB ZDR enforced.")

if __name__ == "__main__":
    unittest.main()
