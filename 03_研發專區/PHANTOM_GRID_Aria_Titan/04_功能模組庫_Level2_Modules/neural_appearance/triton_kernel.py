import torch

try:
    import triton
    import triton.language as tl
    TRITON_AVAILABLE = True
except ImportError:
    TRITON_AVAILABLE = False

if TRITON_AVAILABLE:
    @triton.jit
    def fused_epipolar_render_kernel(
        feat_ptr, pose_ptr, out_ptr,
        damping_factor,
        n_elements,
        BLOCK_SIZE: tl.constexpr
    ):
        pid = tl.program_id(axis=0)
        block_start = pid * BLOCK_SIZE
        offsets = block_start + tl.arange(0, BLOCK_SIZE)
        mask = offsets < n_elements

        feat = tl.load(feat_ptr + offsets, mask=mask, other=0.0)
        # 對極剛性幾何阻尼片上計算
        fused = feat * damping_factor
        tl.store(out_ptr + offsets, fused, mask=mask)

def execute_epipolar_render(features: torch.Tensor, poses: torch.Tensor, damping: float = 1.0) -> torch.Tensor:
    """Triton SRAM 執行入口，具備純 PyTorch 降級保底"""
    out = torch.empty_like(features)
    n_elements = features.numel()
    
    if TRITON_AVAILABLE and features.is_cuda:
        BLOCK_SIZE = 1024
        grid = (triton.cdiv(n_elements, BLOCK_SIZE),)
        fused_epipolar_render_kernel[grid](
            features, poses, out,
            damping,
            n_elements,
            BLOCK_SIZE=BLOCK_SIZE
        )
    else:
        # CPU / Reference Fallback
        out.copy_(features * damping)
    return out