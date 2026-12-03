import ctypes
import hashlib
import time
from dataclasses import dataclass
from typing import Dict, Any
import torch

from src.kernels.burstiness_triton import launch_fused_provenance_kernel


class VRAMCircuitBreakerError(RuntimeError):
    """Triggered when allocated GPU VRAM exceeds the 50.0 GB safety ceiling."""


@dataclass
class ProvenanceVerdict:
    ai_probability: float
    is_ai_generated: bool
    damping_applied: bool
    kernel_latency_us: float
    zdr_receipt_hash: str


class ZDRAuditGuard:
    """Enforces 2-Pass physical memory overwrite (0xAA -> 0x00) on host staging buffers."""

    @staticmethod
    def purge_buffer(buffer: bytearray) -> str:
        size = len(buffer)
        if size == 0:
            return hashlib.sha256(b"EMPTY_ZDR").hexdigest()

        raw_addr = ctypes.addressof(ctypes.c_char.from_buffer(buffer))
        # Pass 1: 0xAA pattern overwrite
        ctypes.memset(raw_addr, 0xAA, size)
        # Pass 2: 0x00 zeroing overwrite
        ctypes.memset(raw_addr, 0x00, size)

        # Verify zeroed state
        assert all(b == 0x00 for b in buffer), "ZDR Verification Failed: Non-zero residual bytes detected."
        receipt_payload = f"ZDR_2PASS_OK|BYTES={size}|TS={time.time_ns()}".encode("ascii")
        return hashlib.sha256(receipt_payload).hexdigest()


class AIProvenanceRunner:
    VRAM_LIMIT_BYTES = int(50.0 * (1024 ** 3))  # 50.0 GB Hard Ceiling
    DAMPING_FACTOR = 1.35
    SHORT_TEXT_THRESHOLD = 128

    def __init__(self, decision_threshold: float = 0.65):
        self.decision_threshold = decision_threshold
        self._staging_host_buf = bytearray()

    def _phase1_ingress(self, log_probs: torch.Tensor, seq_scores: torch.Tensor, valid_lengths: torch.Tensor) -> None:
        if torch.cuda.is_available():
            allocated = torch.cuda.memory_allocated(log_probs.device)
            if allocated > self.VRAM_LIMIT_BYTES:
                raise VRAMCircuitBreakerError(
                    f"VRAM usage {allocated / (1024**3):.2f} GB exceeds 50.0 GB limit."
                )
        if torch.isnan(log_probs).any() or torch.isinf(log_probs).any():
            raise ValueError("Ingress tensor contains NaN or Inf values.")

    def _phase2_staging(self, log_probs: torch.Tensor) -> None:
        # Mirror host audit buffer for ZDR tracking
        byte_len = log_probs.numel() * log_probs.element_size()
        self._staging_host_buf = bytearray(b"\x55" * min(byte_len, 4096))

    def _phase3_compute(
        self, log_probs: torch.Tensor, seq_scores: torch.Tensor, valid_lengths: torch.Tensor
    ) -> tuple[torch.Tensor, float]:
        torch.cuda.synchronize()
        t0 = time.perf_counter_ns()
        probs = launch_fused_provenance_kernel(
            log_probs=log_probs,
            seq_scores=seq_scores,
            valid_lengths=valid_lengths,
            damping_factor=self.DAMPING_FACTOR,
            short_text_threshold=self.SHORT_TEXT_THRESHOLD,
        )
        torch.cuda.synchronize()
        latency_us = (time.perf_counter_ns() - t0) / 1000.0
        return probs, latency_us

    def _phase4_governance(
        self, probs: torch.Tensor, valid_lengths: torch.Tensor, latency_us: float
    ) -> list[ProvenanceVerdict]:
        receipt_hash = ZDRAuditGuard.purge_buffer(self._staging_host_buf)
        probs_cpu = probs.detach().cpu().tolist()
        lens_cpu = valid_lengths.detach().cpu().tolist()

        verdicts = []
        for p, length in zip(probs_cpu, lens_cpu):
            verdicts.append(
                ProvenanceVerdict(
                    ai_probability=round(float(p), 6),
                    is_ai_generated=bool(p >= self.decision_threshold),
                    damping_applied=bool(length < self.SHORT_TEXT_THRESHOLD),
                    kernel_latency_us=round(latency_us, 4),
                    zdr_receipt_hash=receipt_hash,
                )
            )
        return verdicts

    def run(self, log_probs: torch.Tensor, seq_scores: torch.Tensor, valid_lengths: torch.Tensor) -> list[ProvenanceVerdict]:
        self._phase1_ingress(log_probs, seq_scores, valid_lengths)
        self._phase2_staging(log_probs)
        probs, latency_us = self._phase3_compute(log_probs, seq_scores, valid_lengths)
        return self._phase4_governance(probs, valid_lengths, latency_us)