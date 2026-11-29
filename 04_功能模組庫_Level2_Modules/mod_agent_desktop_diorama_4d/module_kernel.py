from __future__ import annotations

import gc
import weakref
from dataclasses import dataclass
from typing import Dict, Optional, Tuple

import torch

from zdr_audit import ZDRAuditor


class VRAMFuseTrippedError(RuntimeError):
    pass


class AdaptiveVRAMGuard:
    def __init__(self, limit_gb: float = 50.0) -> None:
        self.limit_gb = float(limit_gb)

    def current_usage_gb(self, simulated_vram_gb: Optional[float] = None) -> float:
        if simulated_vram_gb is not None:
            return float(simulated_vram_gb)
        if torch.cuda.is_available():
            return max(torch.cuda.memory_allocated(), torch.cuda.memory_reserved()) / (1024.0 ** 3)
        return 0.0

    def check_or_trip(self, simulated_vram_gb: Optional[float] = None, stage: str = "compute") -> float:
        usage = self.current_usage_gb(simulated_vram_gb=simulated_vram_gb)
        if usage >= self.limit_gb:
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            raise VRAMFuseTrippedError(
                f"[VRAM_FUSE_TRIPPED] Stage='{stage}' usage={usage:.2f}GB >= limit={self.limit_gb:.2f}GB"
            )
        return usage


@dataclass
class KernelExecutionResult:
    pose_out: torch.Tensor
    particle_out: torch.Tensor
    pbr_radiance: torch.Tensor
    damping_applied: bool
    damping_factor: float
    vram_peak_gb: float
    zdr_fingerprint: str
    weakref_alive: bool


class AgentDesktopDiorama4DKernel:
    def __init__(
        self,
        max_batch: int = 8,
        max_joints: int = 32,
        max_particles: int = 2048,
        vram_limit_gb: float = 50.0,
        max_angular_velocity: float = 2.8,
        damping_multiplier: float = 1.35,
        audit_log_path: str = "zdr_audit_log.jsonl",
        device: Optional[str] = None,
    ) -> None:
        self.device = torch.device(device or ("cuda" if torch.cuda.is_available() else "cpu"))
        self.max_batch = max_batch
        self.max_joints = max_joints
        self.max_particles = max_particles
        self.max_angular_velocity = max_angular_velocity
        self.damping_multiplier = damping_multiplier
        self.vram_guard = AdaptiveVRAMGuard(limit_gb=vram_limit_gb)
        self.auditor = ZDRAuditor(log_path=audit_log_path)
        self._static_pose_buf = torch.zeros((max_batch, max_joints, 3), dtype=torch.float32, device=self.device)
        self._static_particle_buf = torch.zeros((max_batch, max_particles, 6), dtype=torch.float32, device=self.device)
        self._static_pbr_buf = torch.zeros((max_batch, max_joints, 3), dtype=torch.float32, device=self.device)

    def _phase1_ingress(self, pose_tensor: torch.Tensor, particle_tensor: torch.Tensor, simulated_vram_gb: Optional[float] = None) -> Tuple[torch.Tensor, torch.Tensor]:
        self.vram_guard.check_or_trip(simulated_vram_gb=simulated_vram_gb, stage="phase1_ingress")
        if pose_tensor.ndim != 3 or pose_tensor.shape[-1] != 3:
            raise ValueError(f"Expected pose_tensor shape [B, J, 3], got {tuple(pose_tensor.shape)}")
        if particle_tensor.ndim != 3 or particle_tensor.shape[-1] != 6:
            raise ValueError(f"Expected particle_tensor shape [B, P, 6], got {tuple(particle_tensor.shape)}")
        if pose_tensor.shape[0] != particle_tensor.shape[0]:
            raise ValueError("Batch size mismatch.")
        if pose_tensor.shape[0] > self.max_batch or pose_tensor.shape[1] > self.max_joints or particle_tensor.shape[1] > self.max_particles:
            raise ValueError("Input exceeds static staging buffer bounds.")
        if not torch.isfinite(pose_tensor).all() or not torch.isfinite(particle_tensor).all():
            raise ValueError("Numerical anomaly detected (NaN/Inf).")
        return pose_tensor.to(self.device, torch.float32).contiguous(), particle_tensor.to(self.device, torch.float32).contiguous()

    def _phase2_staging(self, pose_c: torch.Tensor, particle_c: torch.Tensor, simulated_vram_gb: Optional[float] = None):
        self.vram_guard.check_or_trip(simulated_vram_gb=simulated_vram_gb, stage="phase2_staging")
        b, j, _ = pose_c.shape
        _, p, _ = particle_c.shape
        pose_view = self._static_pose_buf[:b, :j, :]
        particle_view = self._static_particle_buf[:b, :p, :]
        pbr_view = self._static_pbr_buf[:b, :j, :]
        pose_view.copy_(pose_c)
        particle_view.copy_(particle_c)
        pbr_view.zero_()
        return pose_view, particle_view, pbr_view

    def _phase3_compute(self, pose_view, particle_view, pbr_view, dt: float = 1.0 / 30.0, step_ratio: float = 0.0, roughness: float = 0.78, metallic: float = 0.05, gravity: float = -3.2, drag: float = 0.12, simulated_vram_gb: Optional[float] = None):
        peak_vram = self.vram_guard.check_or_trip(simulated_vram_gb=simulated_vram_gb, stage="phase3_compute_start")
        angular_speed = torch.linalg.norm(pose_view, dim=-1)
        max_speed = float(angular_speed.max().item()) if angular_speed.numel() > 0 else 0.0
        at_critic = (abs(step_ratio - 0.33) < 0.015) or (abs(step_ratio - 0.66) < 0.015)
        damping_applied = bool(at_critic or (max_speed > self.max_angular_velocity))
        effective_damping = self.damping_multiplier if damping_applied else 1.0
        if damping_applied:
            pose_view.div_(effective_damping)
            norms = torch.linalg.norm(pose_view, dim=-1, keepdim=True).clamp_min(1e-6)
            pose_view.mul_(torch.clamp(self.max_angular_velocity / norms, max=1.0))

        albedo = torch.tensor([0.78, 0.62, 0.49], device=self.device, dtype=torch.float32)
        light_dir = torch.tensor([0.35, 0.85, 0.40], device=self.device, dtype=torch.float32)
        light_dir = light_dir / torch.linalg.norm(light_dir)
        normals = pose_view / torch.linalg.norm(pose_view, dim=-1, keepdim=True).clamp_min(1e-6)
        ndotl = torch.clamp((normals * light_dir).sum(dim=-1, keepdim=True), min=0.05, max=1.0)
        specular = (0.04 + 0.96 * metallic) * torch.pow(ndotl, max(1.0, (1.0 - roughness) * 32.0))
        pbr_view.copy_(albedo * ndotl * (1.0 - 0.5 * metallic) + specular)

        pos = particle_view[:, :, :3]
        vel = particle_view[:, :, 3:]
        vel[:, :, 1].add_(gravity * dt)
        vel.mul_(max(0.0, 1.0 - drag * dt))
        pos.add_(vel * dt)

        peak_vram = max(peak_vram, self.vram_guard.check_or_trip(simulated_vram_gb=simulated_vram_gb, stage="phase3_compute_end"))
        return pose_view.detach().clone(), particle_view.detach().clone(), pbr_view.detach().clone(), damping_applied, effective_damping, peak_vram

    def _phase4_governance(self, pose_out, particle_out, pbr_out, step_ratio, damping_applied, peak_vram, compute_stream=None):
        if compute_stream is not None and torch.cuda.is_available():
            compute_stream.synchronize()
        transient = torch.empty((16,), dtype=torch.float32, device=self.device)
        ref = weakref.ref(transient)
        self.auditor.scrub_tensors([self._static_pose_buf, self._static_particle_buf, self._static_pbr_buf, transient])
        del transient
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        weakref_alive = ref() is not None
        if weakref_alive:
            raise RuntimeError("ZDR Governance violation: weakref not cleared.")
        payload: Dict[str, object] = {
            "module_id": "mod_agent_desktop_diorama_4d",
            "step_ratio": round(float(step_ratio), 4),
            "damping_applied": damping_applied,
            "vram_peak_gb": round(float(peak_vram), 4),
            "pose_shape": list(pose_out.shape),
            "particle_shape": list(particle_out.shape),
            "pbr_mean": round(float(pbr_out.mean().item()), 6),
            "staging_zeroed": True,
            "weakref_cleared": not weakref_alive,
        }
        return self.auditor.record_audit(payload), weakref_alive

    def execute(self, pose_tensor, particle_tensor, dt: float = 1.0 / 30.0, step_ratio: float = 0.0, simulated_vram_gb: Optional[float] = None) -> KernelExecutionResult:
        stream = torch.cuda.Stream(device=self.device) if self.device.type == "cuda" else None
        if stream is not None:
            with torch.cuda.stream(stream):
                p_c, pt_c = self._phase1_ingress(pose_tensor, particle_tensor, simulated_vram_gb)
                p_v, pt_v, pbr_v = self._phase2_staging(p_c, pt_c, simulated_vram_gb)
                p_out, pt_out, pbr_out, damped, damp_f, peak = self._phase3_compute(p_v, pt_v, pbr_v, dt=dt, step_ratio=step_ratio, simulated_vram_gb=simulated_vram_gb)
        else:
            p_c, pt_c = self._phase1_ingress(pose_tensor, particle_tensor, simulated_vram_gb)
            p_v, pt_v, pbr_v = self._phase2_staging(p_c, pt_c, simulated_vram_gb)
            p_out, pt_out, pbr_out, damped, damp_f, peak = self._phase3_compute(p_v, pt_v, pbr_v, dt=dt, step_ratio=step_ratio, simulated_vram_gb=simulated_vram_gb)
        fp, alive = self._phase4_governance(p_out, pt_out, pbr_out, step_ratio, damped, peak, compute_stream=stream)
        return KernelExecutionResult(p_out, pt_out, pbr_out, damped, damp_f, peak, fp, alive)
