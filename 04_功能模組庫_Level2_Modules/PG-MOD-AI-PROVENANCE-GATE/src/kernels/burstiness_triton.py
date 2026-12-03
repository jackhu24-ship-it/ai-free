import torch
import triton
import triton.language as tl


@triton.jit
def _fused_provenance_damping_kernel(
    log_probs_ptr,
    seq_scores_ptr,
    valid_lens_ptr,
    out_prob_ptr,
    stride_b,
    stride_s,
    damping_factor: tl.constexpr,
    short_text_threshold: tl.constexpr,
    BLOCK_SIZE: tl.constexpr,
):
    pid = tl.program_id(axis=0)
    valid_len = tl.load(valid_lens_ptr + pid)
    seq_logit = tl.load(seq_scores_ptr + pid)

    # 1. Single-pass Welford-style mean and variance of negative log-likelihood (Perplexity & Burstiness)
    offs = tl.arange(0, BLOCK_SIZE)
    mask = offs < valid_len
    row_ptr = log_probs_ptr + pid * stride_b + offs * stride_s

    lp = tl.load(row_ptr, mask=mask, other=0.0)
    nll = -lp

    safe_len = tl.maximum(valid_len, 1).to(tl.float32)
    mean_nll = tl.sum(nll, axis=0) / safe_len

    diff = tl.where(mask, nll - mean_nll, 0.0)
    var_nll = tl.sum(diff * diff, axis=0) / safe_len
    std_nll = tl.sqrt(var_nll + 1e-6)

    # Burstiness proxy: low variance & low perplexity indicates uniform LLM generation
    burstiness_index = std_nll / (mean_nll + 1e-4)
    stat_ai_logit = 1.5 - 2.2 * burstiness_index

    # 2. Apply 1.35x Rigid Geometric/Statistical Damping for short text (< 128 tokens)
    is_short = valid_len < short_text_threshold
    w_stat = tl.where(is_short, 0.20, 0.45)
    w_seq = tl.where(is_short, 0.80, 0.55)

    fused_logit = w_stat * stat_ai_logit + w_seq * seq_logit
    calibrated_logit = tl.where(is_short, fused_logit / damping_factor, fused_logit)

    # Sigmoid activation in SRAM
    ai_prob = 1.0 / (1.0 + tl.exp(-calibrated_logit))
    tl.store(out_prob_ptr + pid, ai_prob)


def launch_fused_provenance_kernel(
    log_probs: torch.Tensor,
    seq_scores: torch.Tensor,
    valid_lengths: torch.Tensor,
    damping_factor: float = 1.35,
    short_text_threshold: int = 128,
) -> torch.Tensor:
    assert log_probs.is_cuda and seq_scores.is_cuda and valid_lengths.is_cuda
    batch_size, seq_len = log_probs.shape
    block_size = triton.next_power_of_2(seq_len)
    out_prob = torch.empty((batch_size,), dtype=torch.float32, device=log_probs.device)

    grid = (batch_size,)
    _fused_provenance_damping_kernel[grid](
        log_probs,
        seq_scores,
        valid_lengths,
        out_prob,
        log_probs.stride(0),
        log_probs.stride(1),
        damping_factor=damping_factor,
        short_text_threshold=short_text_threshold,
        BLOCK_SIZE=block_size,
    )
    return out_prob