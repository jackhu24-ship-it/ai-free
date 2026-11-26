"""
PHANToM GRID - PG-MOD-37-OPTO-ELECTRO-COUPLING
Track B: Triton SRAM Fused Opto-Electro Radiative Coupling Kernel + PyTorch Reference
Compliance: Pure ASCII | FP32 Accumulation | Log-Radiance HDR Guard
"""

import math
import torch

try:
    import triton
    import triton.language as tl
    HAS_TRITON = True
except ImportError:
    HAS_TRITON = False


if HAS_TRITON:
    @triton.jit
    def _opto_electro_coupling_kernel(
        ray_angle_ptr,
        droplet_density_ptr,
        plasma_dist_ptr,
        out_rgb_ptr,
        n_elements,
        sun_elevation_rad,
        peak_current_ka,
        damping_scale,
        BLOCK_SIZE: tl.constexpr,
    ):
        pid = tl.program_id(axis=0)
        block_start = pid * BLOCK_SIZE
        offsets = block_start + tl.arange(0, BLOCK_SIZE)
        mask = offsets < n_elements

        theta = tl.load(ray_angle_ptr + offsets, mask=mask, other=0.0).to(tl.float32)
        n_drop = tl.load(droplet_density_ptr + offsets, mask=mask, other=0.0).to(tl.float32)
        dist_arc = tl.load(plasma_dist_ptr + offsets, mask=mask, other=1e4).to(tl.float32)

        sun_gate = tl.where(sun_elevation_rad < 0.7383, 1.0, 0.0)
        drop_factor = tl.minimum(n_drop / 2500.0, 1.0) * sun_gate

        sigma = 0.0065
        inv_2var = 1.0 / (2.0 * sigma * sigma)

        d_r = theta - 0.7383
        d_g = theta - 0.7226
        d_b = theta - 0.7086

        l_rain_r = drop_factor * 0.85 * tl.exp(-(d_r * d_r) * inv_2var)
        l_rain_g = drop_factor * 0.90 * tl.exp(-(d_g * d_g) * inv_2var)
        l_rain_b = drop_factor * 0.80 * tl.exp(-(d_b * d_b) * inv_2var)

        arc_power = (peak_current_ka / 30.0) / damping_scale
        core_glow = arc_power * tl.exp(-(dist_arc * dist_arc) / 0.0004)
        mie_scatter = arc_power * drop_factor * 0.45 * tl.exp(-dist_arc / 0.045)

        l_emp_r = core_glow * 0.92 + mie_scatter * 0.48
        l_emp_g = core_glow * 0.95 + mie_scatter * 0.65
        l_emp_b = core_glow * 1.00 + mie_scatter * 1.15

        raw_r = tl.maximum(l_rain_r + l_emp_r, 0.0)
        raw_g = tl.maximum(l_rain_g + l_emp_g, 0.0)
        raw_b = tl.maximum(l_rain_b + l_emp_b, 0.0)

        k_comp = 4.0
        norm_denom = 3.2580965  # log(1 + 4.0 * 6.25)
        out_r = tl.minimum(tl.log(1.0 + k_comp * raw_r) / norm_denom, 1.0)
        out_g = tl.minimum(tl.log(1.0 + k_comp * raw_g) / norm_denom, 1.0)
        out_b = tl.minimum(tl.log(1.0 + k_comp * raw_b) / norm_denom, 1.0)

        base_out = offsets * 3
        tl.store(out_rgb_ptr + base_out + 0, out_r, mask=mask)
        tl.store(out_rgb_ptr + base_out + 1, out_g, mask=mask)
        tl.store(out_rgb_ptr + base_out + 2, out_b, mask=mask)


def pytorch_reference_coupling(
    ray_angles_rad: torch.Tensor,
    droplet_density_m3: torch.Tensor,
    plasma_dist: torch.Tensor,
    sun_elevation_rad: float,
    peak_current_ka: float,
    damping_scale: float = 1.0,
) -> torch.Tensor:
    """Bit-accurate FP32 PyTorch reference implementation for CPU/GPU equivalence."""
    theta = ray_angles_rad.to(torch.float32)
    n_drop = droplet_density_m3.to(torch.float32)
    dist_arc = plasma_dist.to(torch.float32)

    sun_gate = 1.0 if sun_elevation_rad < 0.7383 else 0.0
    drop_factor = torch.clamp(n_drop / 2500.0, max=1.0) * sun_gate

    sigma = 0.0065
    inv_2var = 1.0 / (2.0 * sigma * sigma)

    l_rain_r = drop_factor * 0.85 * torch.exp(-((theta - 0.7383) ** 2) * inv_2var)
    l_rain_g = drop_factor * 0.90 * torch.exp(-((theta - 0.7226) ** 2) * inv_2var)
    l_rain_b = drop_factor * 0.80 * torch.exp(-((theta - 0.7086) ** 2) * inv_2var)

    arc_power = (peak_current_ka / 30.0) / damping_scale
    core_glow = arc_power * torch.exp(-(dist_arc ** 2) / 0.0004)
    mie_scatter = arc_power * drop_factor * 0.45 * torch.exp(-dist_arc / 0.045)

    l_emp_r = core_glow * 0.92 + mie_scatter * 0.48
    l_emp_g = core_glow * 0.95 + mie_scatter * 0.65
    l_emp_b = core_glow * 1.00 + mie_scatter * 1.15

    raw = torch.stack(
        [
            torch.clamp(l_rain_r + l_emp_r, min=0.0),
            torch.clamp(l_rain_g + l_emp_g, min=0.0),
            torch.clamp(l_rain_b + l_emp_b, min=0.0),
        ],
        dim=-1,
    )
    k_comp = 4.0
    norm_denom = math.log(1.0 + k_comp * 6.25)
    return torch.clamp(torch.log1p(k_comp * raw) / norm_denom, max=1.0)


def launch_opto_electro_kernel(
    ray_angles_rad: torch.Tensor,
    droplet_density_m3: torch.Tensor,
    plasma_dist: torch.Tensor,
    sun_elevation_rad: float,
    peak_current_ka: float,
    damping_scale: float = 1.0,
) -> torch.Tensor:
    """Dispatches Triton SRAM kernel on CUDA if available, otherwise PyTorch FP32 path."""
    orig_shape = ray_angles_rad.shape
    if HAS_TRITON and ray_angles_rad.is_cuda:
        flat_theta = ray_angles_rad.contiguous().view(-1)
        flat_drop = droplet_density_m3.contiguous().view(-1)
        flat_dist = plasma_dist.contiguous().view(-1)
        n_elements = flat_theta.numel()
        out_flat = torch.empty((n_elements, 3), dtype=torch.float32, device=ray_angles_rad.device)

        BLOCK_SIZE = 1024
        grid = (triton.cdiv(n_elements, BLOCK_SIZE),)
        _opto_electro_coupling_kernel[grid](
            flat_theta,
            flat_drop,
            flat_dist,
            out_flat,
            n_elements,
            float(sun_elevation_rad),
            float(peak_current_ka),
            float(damping_scale),
            BLOCK_SIZE=BLOCK_SIZE,
        )
        return out_flat.view(*orig_shape, 3)

    return pytorch_reference_coupling(
        ray_angles_rad,
        droplet_density_m3,
        plasma_dist,
        sun_elevation_rad,
        peak_current_ka,
        damping_scale,
    )
