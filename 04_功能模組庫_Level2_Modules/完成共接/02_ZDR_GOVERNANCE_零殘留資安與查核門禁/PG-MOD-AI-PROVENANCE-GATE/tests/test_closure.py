import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import unittest
from unittest.mock import patch
import torch

from src.engine.runner import AIProvenanceRunner, VRAMCircuitBreakerError, ZDRAuditGuard


class TestAIProvenanceClosure(unittest.TestCase):
    def setUp(self):
        self.runner = AIProvenanceRunner(decision_threshold=0.65)
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

    def test_gate1_and_gate2_damping_and_classification(self):
        if self.device != "cuda":
            self.skipTest("CUDA device required for Triton kernel gate.")

        # Batch 0: Long AI text (uniform low NLL, high seq_logit)
        # Batch 1: Short polished human text (triggers 1.35x damping)
        log_probs = torch.full((2, 256), -0.4, dtype=torch.float32, device="cuda")
        log_probs[1, :32] = torch.linspace(-0.2, -3.5, 32, device="cuda")

        seq_scores = torch.tensor([2.4, 0.9], dtype=torch.float32, device="cuda")
        valid_lengths = torch.tensor([256, 32], dtype=torch.int32, device="cuda")

        verdicts = self.runner.run(log_probs, seq_scores, valid_lengths)

        # Gate 1: Long AI text detected
        self.assertTrue(verdicts[0].is_ai_generated)
        self.assertFalse(verdicts[0].damping_applied)

        # Gate 2: Short text receives 1.35x damping, suppressing false positive
        self.assertTrue(verdicts[1].damping_applied)
        self.assertFalse(verdicts[1].is_ai_generated)

    def test_gate3_vram_circuit_breaker(self):
        dummy = torch.zeros((1, 16), device=self.device)
        scores = torch.zeros((1,), device=self.device)
        lens = torch.tensor([16], dtype=torch.int32, device=self.device)

        with patch("torch.cuda.is_available", return_value=True), patch(
            "torch.cuda.memory_allocated", return_value=int(51.2 * (1024 ** 3))
        ):
            with self.assertRaises(VRAMCircuitBreakerError):
                self.runner.run(dummy, scores, lens)

    def test_gate4_zdr_two_pass_wipe(self):
        buf = bytearray(b"SENSITIVE_USER_TEXT_PAYLOAD_12345")
        receipt = ZDRAuditGuard.purge_buffer(buf)
        self.assertEqual(len(receipt), 64)
        self.assertTrue(all(b == 0x00 for b in buf))


if __name__ == "__main__":
    unittest.main()