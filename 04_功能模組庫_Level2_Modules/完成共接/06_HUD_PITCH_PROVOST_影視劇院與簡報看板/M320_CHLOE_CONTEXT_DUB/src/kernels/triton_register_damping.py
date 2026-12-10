"""M320 register damping kernel.

Applies a 1.35x rigid bias to logits so honorific / casual register does not drift.
Track B1: Triton kernel (used when triton + torch + CUDA are available).
Track B2: pure-Python fallback with identical semantics (used otherwise).
"""
from __future__ import annotations
import time
from typing import List, Sequence

DAMPING_FACTOR = 1.35

try:  # pragma: no cover - environment dependent
    import torch
    import triton
    import triton.language as tl
    HAS_TRITON = bool(torch.cuda.is_available())
except Exception:
    HAS_TRITON = False

if HAS_TRITON:  # pragma: no cover
    @triton.jit
    def _register_damping_kernel(logits_ptr, speaker_rank_ptr, listener_rank_ptr,
                                 honorific_mask_ptr, out_ptr,
                                 damping_factor: tl.constexpr, n_vocab: tl.constexpr,
                                 BLOCK_SIZE: tl.constexpr):
        pid = tl.program_id(axis=0)
        s_rank = tl.load(speaker_rank_ptr + pid)
        l_rank = tl.load(listener_rank_ptr + pid)
        is_honorific = (l_rank - s_rank) > 0
        offsets = tl.arange(0, BLOCK_SIZE)
        mask = offsets < n_vocab
        logits = tl.load(logits_ptr + pid * n_vocab + offsets, mask=mask, other=-1e9)
        h_mask = tl.load(honorific_mask_ptr + offsets, mask=mask, other=0.0)
        bias = tl.where(is_honorific, h_mask * damping_factor, -h_mask * damping_factor)
        tl.store(out_ptr + pid * n_vocab + offsets, logits + bias, mask=mask)


def register_damping_py(logits: Sequence[Sequence[float]], speaker_rank: Sequence[int],
                        listener_rank: Sequence[int], honorific_mask: Sequence[float],
                        damping: float = DAMPING_FACTOR) -> List[List[float]]:
    """Reference implementation. rank_delta = listener - speaker; >0 => honorific boost."""
    out = []
    for row, s, l in zip(logits, speaker_rank, listener_rank):
        sign = 1.0 if (l - s) > 0 else -1.0
        out.append([x + sign * m * damping for x, m in zip(row, honorific_mask)])
    return out


def register_damping(logits, speaker_rank, listener_rank, honorific_mask, damping=DAMPING_FACTOR):
    """Dispatch to Triton when available, else the Python reference."""
    if HAS_TRITON:  # pragma: no cover
        lg = torch.as_tensor(logits, dtype=torch.float32, device="cuda")
        sr = torch.as_tensor(speaker_rank, dtype=torch.int32, device="cuda")
        lr = torch.as_tensor(listener_rank, dtype=torch.int32, device="cuda")
        hm = torch.as_tensor(honorific_mask, dtype=torch.float32, device="cuda")
        out = torch.empty_like(lg)
        n_rows, n_vocab = lg.shape
        block = triton.next_power_of_2(n_vocab)
        _register_damping_kernel[(n_rows,)](lg, sr, lr, hm, out, damping, n_vocab, block)
        return out.cpu().tolist()
    return register_damping_py(logits, speaker_rank, listener_rank, honorific_mask, damping)


def backend_name() -> str:
    return "triton-cuda" if HAS_TRITON else "python-fallback"


def measure_latency_us(iterations: int = 2000) -> float:
    """Mean per-row latency (microseconds) of the active backend on a tiny vocab."""
    logits = [[0.0] * 8]
    mask = [1.0] * 8
    t0 = time.perf_counter()
    for _ in range(iterations):
        register_damping(logits, [1], [2], mask)
    return (time.perf_counter() - t0) / iterations * 1e6
