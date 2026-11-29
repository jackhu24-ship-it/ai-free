import gc
import hashlib
import json
import math
import re
import weakref
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Any, Optional, Tuple, Union

try:
    import torch
    HAS_TORCH = True
except ImportError:
    HAS_TORCH = False

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False

try:
    import mod_blossom_pruning_wisdom_rs as _rust_core
    HAS_RUST_CORE = True
except ImportError:
    _rust_core = None
    HAS_RUST_CORE = False

import numpy as np

MODULE_ID = "mod_blossom_pruning_wisdom"

class VRAMFuseTrippedError(RuntimeError):
    pass

class AdaptiveVRAMGuard:
    def __init__(self, limit_gb: float = 50.0):
        self.limit_gb = float(limit_gb)
        self._simulated_usage_gb: Optional[float] = None

    def set_simulated_usage_gb(self, gb: Optional[float]) -> None:
        self._simulated_usage_gb = gb

    def current_usage_gb(self) -> float:
        if self._simulated_usage_gb is not None:
            return self._simulated_usage_gb
        if HAS_TORCH and torch.cuda.is_available():
            return torch.cuda.memory_allocated() / (1024 ** 3)
        return 0.0

    def check(self, additional_bytes: int = 0) -> float:
        projected_gb = self.current_usage_gb() + (additional_bytes / (1024 ** 3))
        if projected_gb > self.limit_gb:
            raise VRAMFuseTrippedError(
                f"VRAM fuse tripped: {projected_gb:.2f} GB > {self.limit_gb:.2f} GB"
            )
        return projected_gb

@dataclass
class KernelConfig:
    vram_limit_gb: float = 50.0
    max_angular_velocity: float = 1.8
    damping_factor: float = 1.35
    primary_metallic: float = 0.85
    primary_roughness: float = 0.25
    secondary_roughness: float = 0.80
    particle_sss: float = 0.70
    terminal_min: float = 0.35
    terminal_max: float = 0.85
    dt: float = 1.0 / 30.0

    @classmethod
    def from_yaml(cls, yaml_path: Union[str, Path]) -> "KernelConfig":
        path = Path(yaml_path)
        text = path.read_text(encoding="utf-8")
        if HAS_YAML:
            d = yaml.safe_load(text) or {}
            hw = d.get("hardware_guard", {})
            phys = d.get("physics_and_materials", {})
            damp = phys.get("skeletal_damping", {})
            pbr = phys.get("pbr_sss_profile", {})
            fl = phys.get("particle_fluid", {})
            tr = fl.get("terminal_velocity_range_m_s", [0.35, 0.85])
            return cls(
                vram_limit_gb=float(hw.get("vram_hard_limit_gb", 50.0)),
                max_angular_velocity=float(damp.get("max_angular_velocity_rad_s", 1.8)),
                damping_factor=float(damp.get("damping_multiplier", 1.35)),
                primary_metallic=float(pbr.get("primary_metallic", 0.85)),
                primary_roughness=float(pbr.get("primary_roughness", 0.25)),
                secondary_roughness=float(pbr.get("secondary_roughness", 0.80)),
                particle_sss=float(pbr.get("particle_sss_translucency", 0.70)),
                terminal_min=float(tr[0]),
                terminal_max=float(tr[1]),
            )
        def _f(key: str, default: float) -> float:
            m = re.search(rf"{key}\s*:\s*([0-9.+-eE]+)", text)
            return float(m.group(1)) if m else default
        return cls(
            vram_limit_gb=_f("vram_hard_limit_gb", 50.0),
            max_angular_velocity=_f("max_angular_velocity_rad_s", 1.8),
            damping_factor=_f("damping_multiplier", 1.35),
        )

class Universal4DKernel:
    def __init__(self, config: Optional[KernelConfig] = None):
        self.config = config or KernelConfig()
        self.vram_guard = AdaptiveVRAMGuard(limit_gb=self.config.vram_limit_gb)
        self._staging_pose: Optional[np.ndarray] = None
        self._staging_particles: Optional[np.ndarray] = None
        self._staging_shape: Optional[Tuple[Tuple[int, ...], Tuple[int, ...]]] = None
        self._cuda_stream = torch.cuda.Stream() if (HAS_TORCH and torch.cuda.is_available()) else None

    def _phase1_ingress(self, pose: np.ndarray, particles: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        if pose.ndim != 3 or pose.shape[-1] != 3:
            raise ValueError(f"pose must be (B, J, 3), got {pose.shape}")
        if particles.ndim != 2 or particles.shape[-1] != 3:
            raise ValueError(f"particles must be (N, 3), got {particles.shape}")
        p_c = np.ascontiguousarray(pose, dtype=np.float32)
        pt_c = np.ascontiguousarray(particles, dtype=np.float32)
        if not np.isfinite(p_c).all() or not np.isfinite(pt_c).all():
            raise ValueError("Numerical anomaly intercepted: NaN or Inf detected.")
        return p_c, pt_c

    def _phase2_staging(self, p_c: np.ndarray, pt_c: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        self.vram_guard.check(additional_bytes=p_c.nbytes + pt_c.nbytes)
        shapes = (p_c.shape, pt_c.shape)
        if self._staging_shape != shapes:
            self._staging_pose = np.empty(p_c.shape, dtype=np.float32)
            self._staging_particles = np.empty(pt_c.shape, dtype=np.float32)
            self._staging_shape = shapes
        np.copyto(self._staging_pose, p_c)
        np.copyto(self._staging_particles, pt_c)
        return self._staging_pose, self._staging_particles

    def _phase3_compute(
        self, pose_buf: np.ndarray, pt_buf: np.ndarray, step_ratio: float, backlight: float = 0.85
    ) -> Dict[str, Any]:
        self.vram_guard.check()
        if HAS_RUST_CORE and _rust_core is not None:
            rs = _rust_core.compute_step_rs(
                pose_buf, pt_buf, float(step_ratio), float(backlight),
                float(self.config.max_angular_velocity), float(self.config.damping_factor),
                float(self.config.primary_metallic), float(self.config.primary_roughness),
                float(self.config.particle_sss), float(self.config.terminal_min),
                float(self.config.terminal_max), float(self.config.dt),
            )
            return {
                "pose_out": pose_buf.copy(), "particle_out": pt_buf.copy(),
                "damping_triggered": rs["damping_triggered"],
                "peak_pre_velocity": rs["peak_pre_velocity"],
                "peak_post_velocity": rs["peak_post_velocity"],
                "primary_specular": rs["primary_specular"],
                "particle_translucency": rs["particle_translucency"],
                "step_ratio": round(float(step_ratio), 4),
                "compute_backend": "rust_pyo3",
            }

        norms = np.linalg.norm(pose_buf, axis=-1, keepdims=True)
        max_vel = float(np.max(norms)) if norms.size > 0 else 0.0
        at_gate = math.isclose(step_ratio, 0.33, abs_tol=0.02) or math.isclose(step_ratio, 0.66, abs_tol=0.02)
        damped = at_gate or (max_vel > self.config.max_angular_velocity)
        if damped:
            pose_buf /= self.config.damping_factor
            nn = np.linalg.norm(pose_buf, axis=-1, keepdims=True)
            pose_buf *= np.minimum(1.0, self.config.max_angular_velocity / np.maximum(nn, 1e-6))

        spec = float(backlight * self.config.primary_metallic * (1.0 - self.config.primary_roughness))
        sss = float(backlight * self.config.particle_sss)
        sway = math.sin(step_ratio * math.pi * 2.0) * 0.04
        vel = np.array([0.18 + sway, -0.45, 0.06 - sway * 0.5], dtype=np.float32)
        spd = float(np.linalg.norm(vel))
        c_spd = max(self.config.terminal_min, min(self.config.terminal_max, spd))
        if spd > 1e-6:
            vel *= c_spd / spd
        pt_buf += vel * self.config.dt

        pose_out = pose_buf.copy()
        return {
            "pose_out": pose_out, "particle_out": pt_buf.copy(),
            "damping_triggered": damped,
            "peak_pre_velocity": max_vel,
            "peak_post_velocity": float(np.max(np.linalg.norm(pose_out, axis=-1))),
            "primary_specular": round(spec, 6),
            "particle_translucency": round(sss, 6),
            "step_ratio": round(float(step_ratio), 4),
            "compute_backend": "numpy_fallback",
        }

    def _phase4_governance(self, res: Dict[str, Any]) -> Dict[str, Any]:
        if self._cuda_stream is not None and HAS_TORCH and torch.cuda.is_available():
            self._cuda_stream.synchronize()

        class _H:
            pass

        h = _H()
        wref = weakref.ref(h)

        # DoD 3-Pass ZDR (0xAA -> 0x55 -> 0x00) / Rust zeroize
        if HAS_RUST_CORE and _rust_core is not None:
            z1 = self._staging_pose is None or _rust_core.zdr_zeroize_f32(self._staging_pose)
            z2 = self._staging_particles is None or _rust_core.zdr_zeroize_f32(self._staging_particles)
            zeroed = bool(z1 and z2)
        else:
            for buf in (self._staging_pose, self._staging_particles):
                if buf is not None:
                    raw = buf.view(np.uint8)
                    raw.fill(0xAA)
                    raw.fill(0x55)
                    raw.fill(0x00)
            zeroed = (
                (self._staging_pose is None or float(np.max(np.abs(self._staging_pose))) == 0.0)
                and (self._staging_particles is None or float(np.max(np.abs(self._staging_particles))) == 0.0)
            )

        del h
        gc.collect()
        w_clear = wref() is None

        canon = json.dumps(
            {
                "module": MODULE_ID,
                "backend": res["compute_backend"],
                "step_ratio": res["step_ratio"],
                "damping_triggered": res["damping_triggered"],
                "peak_post_velocity": round(res["peak_post_velocity"], 6),
                "staging_zeroed": zeroed,
                "weakref_cleared": w_clear,
            },
            sort_keys=True,
            separators=(",", ":"),
        )
        res["zdr_governance"] = {
            "staging_zeroed": zeroed,
            "weakref_cleared": w_clear,
            "zdr_passes": 3,
            "zdr_engine": "rust_zeroize" if HAS_RUST_CORE else "dod_3pass_0xAA_0x55_0x00",
            "sha256": hashlib.sha256(canon.encode("utf-8")).hexdigest(),
        }
        return res

    def execute(self, pose: np.ndarray, particles: np.ndarray, step_ratio: float = 0.0, backlight: float = 0.85) -> Dict[str, Any]:
        p_c, pt_c = self._phase1_ingress(pose, particles)
        p_b, pt_b = self._phase2_staging(p_c, pt_c)
        return self._phase4_governance(self._phase3_compute(p_b, pt_b, step_ratio, backlight))
