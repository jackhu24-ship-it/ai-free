"""SS-tier kernel: register bias x irony relaxation x syllable (viseme) overflow penalty.

Triton path needs CUDA; otherwise the Python reference (identical math) is used.
"""
from __future__ import annotations
import time
from typing import List, Sequence

SS_DAMPING = 1.50
VISEME_PENALTY = 0.5
IRONY_THRESHOLD = 0.75

try:  # pragma: no cover - environment dependent
    import torch
    import triton
    import triton.language as tl
    HAS_TRITON = bool(torch.cuda.is_available())
except Exception:
    HAS_TRITON = False

if HAS_TRITON:  # pragma: no cover
    @triton.jit
    def _ss_viseme_register_kernel(logits_ptr, power_delta_ptr, irony_score_ptr, target_syllables_ptr,
                                   token_syllable_ptr, honorific_mask_ptr, out_ptr,
                                   damping_factor: tl.constexpr, viseme_penalty: tl.constexpr,
                                   n_vocab: tl.constexpr, BLOCK_SIZE: tl.constexpr):
        pid = tl.program_id(axis=0)
        p_delta = tl.load(power_delta_ptr + pid)
        irony = tl.load(irony_score_ptr + pid)
        max_syl = tl.load(target_syllables_ptr + pid)
        offsets = tl.arange(0, BLOCK_SIZE)
        mask = offsets < n_vocab
        logits = tl.load(logits_ptr + pid * n_vocab + offsets, mask=mask, other=-1e9)
        h_mask = tl.load(honorific_mask_ptr + offsets, mask=mask, other=0.0)
        t_syl = tl.load(token_syllable_ptr + offsets, mask=mask, other=1.0)
        eff = tl.where(irony > 0.75, damping_factor * 0.4, damping_factor)
        reg = tl.where(p_delta > 0.0, h_mask * eff, -h_mask * eff)
        over = tl.maximum(0.0, t_syl - max_syl)
        tl.store(out_ptr + pid * n_vocab + offsets, logits + reg - viseme_penalty * over * over, mask=mask)


def ss_register_py(logits: Sequence[Sequence[float]], power_delta: Sequence[float],
                   irony: Sequence[float], max_syl: Sequence[float], token_syl: Sequence[float],
                   honorific_mask: Sequence[float], damping: float = SS_DAMPING,
                   penalty: float = VISEME_PENALTY) -> List[List[float]]:
    out = []
    for row, p, ir, ms in zip(logits, power_delta, irony, max_syl):
        eff = damping * 0.4 if ir > IRONY_THRESHOLD else damping
        sign = 1.0 if p > 0.0 else -1.0
        out.append([x + sign * h * eff - penalty * max(0.0, t - ms) ** 2
                    for x, h, t in zip(row, honorific_mask, token_syl)])
    return out


def ss_register(logits, power_delta, irony, max_syl, token_syl, honorific_mask):
    if HAS_TRITON:  # pragma: no cover
        d = "cuda"
        lg = torch.as_tensor(logits, dtype=torch.float32, device=d)
        args = [torch.as_tensor(a, dtype=torch.float32, device=d)
                for a in (power_delta, irony, max_syl, token_syl, honorific_mask)]
        out = torch.empty_like(lg)
        n_rows, n_vocab = lg.shape
        _ss_viseme_register_kernel[(n_rows,)](lg, *args, out, SS_DAMPING, VISEME_PENALTY,
                                              n_vocab, triton.next_power_of_2(n_vocab))
        return out.cpu().tolist()
    return ss_register_py(logits, power_delta, irony, max_syl, token_syl, honorific_mask)


def backend_name() -> str:
    return "triton-cuda" if HAS_TRITON else "python-fallback"


def measure_latency_us(iterations: int = 2000) -> float:
    a = ([[0.0] * 8], [1.0], [0.0], [4.0], [1.0] * 8, [1.0] * 8)
    t0 = time.perf_counter()
    for _ in range(iterations):
        ss_register(*a)
    return (time.perf_counter() - t0) / iterations * 1e6
