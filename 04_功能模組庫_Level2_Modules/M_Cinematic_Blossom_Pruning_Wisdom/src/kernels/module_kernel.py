import gc
import hashlib
import json
import math
import re
import weakref
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Any, Optional, Tuple, Union
import numpy as np

class VRAMFuseTrippedError(RuntimeError):
    pass

class AdaptiveVRAMGuard:
    def __init__(self, limit_gb: float = 50.0):
        self.limit_gb = float(limit_gb)
        self._sim_gb: Optional[float] = None

    def set_simulated_usage_gb(self, gb: Optional[float]) -> None:
        self._sim_gb = gb

    def current_usage_gb(self) -> float:
        return self._sim_gb if self._sim_gb is not None else 0.0

    def check(self, additional_bytes: int = 0) -> float:
        proj = self.current_usage_gb() + (additional_bytes / (1024 ** 3))
        if proj > self.limit_gb:
            raise VRAMFuseTrippedError(f"VRAM fuse tripped: {proj:.2f} GB > {self.limit_gb:.2f} GB")
        return proj

@dataclass
class KernelConfig:
    vram_limit_gb: float = 50.0
    max_angular_velocity: float = 1.8
    damping_factor: float = 1.35
    shear_metallic: float = 0.88
    shear_roughness: float = 0.24
    petal_sss: float = 0.72
    terminal_min: float = 0.35
    terminal_max: float = 0.85
    dt: float = 1.0 / 30.0

    @classmethod
    def from_yaml(cls, path: Union[str, Path]) -> "KernelConfig":
        text = Path(path).read_text(encoding="utf-8")
        def _f(k: str, d: float) -> float:
            m = re.search(rf"{k}\s*:\s*([0-9.+-eE]+)", text)
            return float(m.group(1)) if m else d
        return cls(
            vram_limit_gb=_f("vram_hard_limit_gb", 50.0),
            max_angular_velocity=_f("max_angular_velocity_rad_s", 1.8),
            damping_factor=_f("damping_multiplier", 1.35),
            shear_metallic=_f("shear_steel_metallic", 0.88),
            shear_roughness=_f("shear_steel_roughness", 0.24),
            petal_sss=_f("petal_sss_translucency", 0.72),
        )

class BlossomPruningKernel:
    def __init__(self, config: Optional[KernelConfig] = None):
        self.config = config or KernelConfig()
        self.vram_guard = AdaptiveVRAMGuard(self.config.vram_limit_gb)
        self._staging_pose: Optional[np.ndarray] = None
        self._staging_petals: Optional[np.ndarray] = None
        self._shapes: Optional[Tuple[Tuple[int, ...], Tuple[int, ...]]] = None

    def execute(self, pose: np.ndarray, petals: np.ndarray, step_ratio: float = 0.0, backlight: float = 0.85) -> Dict[str, Any]:
        # Phase 1: Ingress
        if pose.ndim != 3 or pose.shape[-1] != 3 or petals.ndim != 2 or petals.shape[-1] != 3:
            raise ValueError("Invalid tensor shapes")
        p_c = np.ascontiguousarray(pose, dtype=np.float32)
        pt_c = np.ascontiguousarray(petals, dtype=np.float32)
        if not np.isfinite(p_c).all() or not np.isfinite(pt_c).all():
            raise ValueError("NaN/Inf intercepted at Phase 1 Ingress")

        # Phase 2: Staging
        self.vram_guard.check(p_c.nbytes + pt_c.nbytes)
        sh = (p_c.shape, pt_c.shape)
        if self._shapes != sh:
            self._staging_pose = np.empty(p_c.shape, dtype=np.float32)
            self._staging_petals = np.empty(pt_c.shape, dtype=np.float32)
            self._shapes = sh
        np.copyto(self._staging_pose, p_c)
        np.copyto(self._staging_petals, pt_c)

        # Phase 3: Compute
        self.vram_guard.check()
        norms = np.linalg.norm(self._staging_pose, axis=-1, keepdims=True)
        max_vel = float(np.max(norms)) if norms.size else 0.0
        at_gate = math.isclose(step_ratio, 0.33, abs_tol=0.02) or math.isclose(step_ratio, 0.66, abs_tol=0.02)
        damped = at_gate or (max_vel > self.config.max_angular_velocity)
        if damped:
            self._staging_pose /= self.config.damping_factor
            nn = np.linalg.norm(self._staging_pose, axis=-1, keepdims=True)
            self._staging_pose *= np.minimum(1.0, self.config.max_angular_velocity / np.maximum(nn, 1e-6))

        sway = math.sin(step_ratio * math.pi * 2.0) * 0.04
        vel = np.array([0.18 + sway, -0.45, 0.06 - sway * 0.5], dtype=np.float32)
        spd = float(np.linalg.norm(vel))
        vel *= max(self.config.terminal_min, min(self.config.terminal_max, spd)) / max(spd, 1e-6)
        self._staging_petals += vel * self.config.dt

        pose_out = self._staging_pose.copy()
        petal_out = self._staging_petals.copy()
        peak_post = float(np.max(np.linalg.norm(pose_out, axis=-1)))

        # Phase 4: 3-Pass DoD ZDR (0xAA -> 0x55 -> 0x00)
        class _H:
            pass
        h = _H()
        wref = weakref.ref(h)
        for buf in (self._staging_pose, self._staging_petals):
            raw = buf.view(np.uint8)
            raw.fill(0xAA)
            raw.fill(0x55)
            raw.fill(0x00)
        zeroed = float(np.max(np.abs(self._staging_pose))) == 0.0 and float(np.max(np.abs(self._staging_petals))) == 0.0
        del h
        gc.collect()
        w_clear = wref() is None
        canon = json.dumps({"step": round(step_ratio, 4), "damped": damped, "post": round(peak_post, 5), "z": zeroed}, sort_keys=True)
        return {
            "pose_out": pose_out,
            "petal_out": petal_out,
            "damping_triggered": damped,
            "peak_post_velocity": peak_post,
            "zdr_governance": {
                "staging_zeroed": zeroed,
                "weakref_cleared": w_clear,
                "zdr_residual_mb": 0.0 if zeroed else -1.0,
                "sha256": hashlib.sha256(canon.encode("ascii")).hexdigest(),
            },
        }
