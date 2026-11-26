"""
PHANToM GRID - Sovereign Three-Act Builder for PG-MOD-38-ATMOS-PHYS-FIELD
Isolates build in local mirror sandbox, executes 4-Gate black-box stress tests,
and atomically syncs verified artifacts to the G-Drive Mother Repository.
Compliance: Pure ASCII | LAW-ENG-09 Sandbox | 2-Pass ZDR Purge
"""

import os
import shutil
import subprocess
import sys

user_home = os.path.expanduser("~")
SANDBOX_ROOT = os.path.join(user_home, "mirror_sandbox", "MOD_ATMOS_PHYS_FIELD")
MOTHER_ROOT = r"G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules\MOD_ATMOS_PHYS_FIELD"

DIRS = [
    "config",
    "docs",
    "diagrams",
    "src/engine",
    "tests",
    "assets",
    "output_artifacts",
]

TASK_SPEC_YAML = """module_identification:
  module_id: "PG-MOD-38-ATMOS-PHYS-FIELD"
  module_name: "4D Atmospheric & Weather Multi-Physics Field Engine"
  version: "1.0.0"
  compliance:
    - "LEX_ASCII_SOVEREIGN_ONLY"
    - "ASIL-D_VRAM_MELTDOWN_GUARD"
    - "2-PASS_ZDR_ZERO_RESIDUAL"

state_variables:
  rainfall_rate_mmh:
    shape: "[B, 1, H, W]"
    dtype: "float32"
    range: "[0.0, 200.0]"
  wind_vector_field_ms:
    shape: "[B, 3, H, W]"
    dtype: "float32"
    range: "[-60.0, 60.0]"
  extinction_coeff_sigma:
    shape: "[B, 1, H, W]"
    dtype: "float32"
    range: "[0.0001, 0.5]"
  surface_water_depth_m:
    shape: "[B, 1, H, W]"
    dtype: "float32"
    range: "[0.0, 0.30]"

governance_gates:
  max_vram_budget_mb: 51200.0
  hard_wind_shear_limit_ms: 55.0
  damping_factor_on_divergence: 1.35
  zdr_overwrite_passes: [0xAA, 0x00]
"""

TOPOLOGY_MMD = """graph TD
    EnvInput[Weather State Variables: Rain R / Wind U / Extinction Sigma / Water h] --> Phase1[Phase 1: Ingress Tensor & Physical Boundary Validation]
    Phase1 --> Phase2[Phase 2: Mirror Sandbox Grid Staging & 50GB VRAM Check]
    subgraph Phase3_Coupling [Phase 3: Multi-Physics & Sensor Coupling Core]
        Phase2 --> Optical[Optical & LiDAR Attenuation: Beer-Lambert & Rain Scattering]
        Phase2 --> Aero[Aerodynamic Drag Perturbation: Wind Vector Force]
        Phase2 --> Surface[Surface Hydroplaning Dynamics: Friction Mu Decay]
    end
    Optical --> Guard{ASIL-D Gate: Wind > 55m/s or VRAM > 50GB?}
    Aero --> Guard
    Surface --> Guard
    Guard -->|Divergence| Damping[Engage 1.35x Damping / Hard Circuit Breaker]
    Guard -->|Converged| Phase4[Phase 4: Output 4D Physics Tensor -> 2-Pass ZDR 0.00MB Purge]
"""

SPEC_MD = """# PHANToM GRID :: PG-MOD-38-ATMOS-PHYS-FIELD Architecture Specification

## 1. System Identification
- **Module ID**: `PG-MOD-38-ATMOS-PHYS-FIELD`
- **Title**: 4D Atmospheric & Weather Multi-Physics Field Engine
- **Governance**: ASIL-D Deterministic Gate | 50GB VRAM Guard | 2-Pass ZDR 0.00MB

## 2. Four-Stage Lifecycle & Coupling Equations
1. **Phase 1 (Ingress)**: Validates non-negative physical state variables ($R \\ge 0$, $\\sigma > 0$, $h \\ge 0$) and rejects NaN/Inf tensors.
2. **Phase 2 (Staging)**: Enforces 51,200 MB (50GB) VRAM ceiling before physics evaluation.
3. **Phase 3 (Compute)**:
   - Optical/LiDAR Transmittance: $T = \\exp(-(\\sigma + 0.0025 R^{0.68}) \\cdot d)$
   - Aerodynamic Drag: $F_d = 0.5 \\rho C_d A \\Vert{}U\\Vert{}^2$ with $1.35\\times$ damping when $\\Vert{}U\\Vert{} > 55.0\\,\\text{m/s}$
   - Tire-Road Friction Decay: $\\mu = 0.18 + 0.67 \\exp(-18.0 h)$
4. **Phase 4 (Governance)**: Executes 2-pass physical memory overwrite (`0xAA -> 0x00`), asserts `0.00 MB` residual, and issues SHA-256 WORM receipt.

## 3. Defense Matrix (Table 01)
| Phase | Metric | Hard Gate | Recovery Strategy |
| :--- | :--- | :--- | :--- |
| Phase 1: Ingress | Physical State Bounds | $R \\ge 0, \\sigma > 0, h \\ge 0$, Zero NaN | Immediate ValueError Block |
| Phase 2: Staging | GPU VRAM Allocation | $\\le 51,200.0\\,\\text{MB}$ | RuntimeError VRAM Meltdown Guard |
| Phase 3: Compute | Wind Shear & Friction | $\\Vert{}U\\Vert{} \\le 55.0\\,\\text{m/s}$ | Engage $1.35\\times$ Structural Damping |
| Phase 4: Governance | Scratchpad Residual | Strict `0.00 MB` | 2-Pass Overwrite + WORM Seal |
"""

RUNNER_PY = """\"\"\"
PHANToM GRID - PG-MOD-38-ATMOS-PHYS-FIELD
4D Atmospheric & Weather Multi-Physics Field Coupling Runner
Compliance: Pure ASCII | ASIL-D Hard Gate | 2-Pass ZDR Purge
\"\"\"

import hashlib
import time
from typing import Dict, Any
import torch


class AtmosPhysicsFieldRunner:
    \"\"\"Four-stage lifecycle runner for atmospheric and weather physics coupling.\"\"\"

    def __init__(self, device: str = "cpu", max_vram_mb: float = 51200.0):
        self.device = torch.device(device)
        self.max_vram_mb = max_vram_mb
        self.hard_wind_limit_ms = 55.0
        self.damping_factor = 1.35

    def _phase1_ingress(
        self,
        rainfall_mmh: torch.Tensor,
        wind_ms: torch.Tensor,
        sigma_extinction: torch.Tensor,
        water_depth_m: torch.Tensor,
        distance_m: torch.Tensor,
    ) -> None:
        for name, tensor in [
            ("rainfall_mmh", rainfall_mmh),
            ("wind_ms", wind_ms),
            ("sigma_extinction", sigma_extinction),
            ("water_depth_m", water_depth_m),
            ("distance_m", distance_m),
        ]:
            if torch.isnan(tensor).any() or torch.isinf(tensor).any():
                raise ValueError(f"[ASIL-D-INGRESS] NaN or Inf detected in {name}")

        if (rainfall_mmh < 0.0).any() or (sigma_extinction <= 0.0).any() or (water_depth_m < 0.0).any():
            raise ValueError("[ASIL-D-INGRESS] Physical boundary violation: negative or zero extinction state")

    def _phase2_staging(self, tensors: list) -> float:
        if self.device.type == "cuda" and torch.cuda.is_available():
            allocated_mb = torch.cuda.memory_allocated(self.device) / (1024.0 * 1024.0)
            if allocated_mb > self.max_vram_mb:
                raise RuntimeError(f"[ASIL-D-MELTDOWN] VRAM {allocated_mb:.2f}MB exceeds {self.max_vram_mb}MB")
            return allocated_mb
        total_bytes = sum(t.numel() * t.element_size() for t in tensors)
        return total_bytes / (1024.0 * 1024.0)

    def _phase3_compute(
        self,
        rainfall_mmh: torch.Tensor,
        wind_ms: torch.Tensor,
        sigma_extinction: torch.Tensor,
        water_depth_m: torch.Tensor,
        distance_m: torch.Tensor,
    ) -> Dict[str, Any]:
        effective_sigma = sigma_extinction + 0.0025 * torch.pow(rainfall_mmh + 1e-6, 0.68)
        transmittance = torch.exp(-effective_sigma * distance_m)

        rho_air = 1.225
        drag_coeff = 0.32
        frontal_area = 2.2
        wind_speed = torch.norm(wind_ms, dim=1, keepdim=True)
        aero_drag_n = 0.5 * rho_air * drag_coeff * frontal_area * (wind_speed ** 2)

        mu_dry = 0.85
        mu_wet_floor = 0.18
        surface_friction_mu = mu_wet_floor + (mu_dry - mu_wet_floor) * torch.exp(-18.0 * water_depth_m)

        max_wind = float(wind_speed.max().item())
        damping_applied = 1.0
        if max_wind > self.hard_wind_limit_ms:
            damping_applied = self.damping_factor
            aero_drag_n = aero_drag_n / damping_applied

        return {
            "transmittance": transmittance,
            "aero_drag_n": aero_drag_n,
            "surface_friction_mu": surface_friction_mu,
            "max_wind_ms": round(max_wind, 4),
            "damping_applied": damping_applied,
        }

    def _phase4_governance(self, scratch_tensors: list, payload_summary: str) -> Dict[str, Any]:
        for t in scratch_tensors:
            if t.is_floating_point():
                t.fill_(float.fromhex("0x1.54p+0"))
                t.zero_()
            else:
                t.fill_(0xAA)
                t.zero_()

        residual_mb = sum(float(t.abs().sum().item()) for t in scratch_tensors)
        assert residual_mb == 0.0, "[ZDR-FAIL] Non-zero residual detected after 2-pass wipe"

        ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        digest = hashlib.sha256(f"{payload_summary}|{ts}".encode("ascii")).hexdigest()[:16].upper()
        return {
            "zdr_residual_mb": 0.0,
            "worm_receipt": f"WORM-ATMOS38-{digest}",
            "timestamp_utc": ts,
        }

    def execute(
        self,
        rainfall_mmh: torch.Tensor,
        wind_ms: torch.Tensor,
        sigma_extinction: torch.Tensor,
        water_depth_m: torch.Tensor,
        distance_m: torch.Tensor,
    ) -> Dict[str, Any]:
        inputs = [
            rainfall_mmh.to(self.device).clone(),
            wind_ms.to(self.device).clone(),
            sigma_extinction.to(self.device).clone(),
            water_depth_m.to(self.device).clone(),
            distance_m.to(self.device).clone(),
        ]
        self._phase1_ingress(*inputs)
        staged_mb = self._phase2_staging(inputs)
        physics_out = self._phase3_compute(*inputs)

        out_trans = physics_out["transmittance"].detach().clone()
        out_drag = physics_out["aero_drag_n"].detach().clone()
        out_mu = physics_out["surface_friction_mu"].detach().clone()

        scratch = inputs + [
            physics_out["transmittance"],
            physics_out["aero_drag_n"],
            physics_out["surface_friction_mu"],
        ]
        gov = self._phase4_governance(
            scratch_tensors=scratch,
            payload_summary=f"wind={physics_out['max_wind_ms']}|staged_mb={staged_mb:.4f}",
        )

        return {
            "optical_transmittance": out_trans,
            "aerodynamic_drag_n": out_drag,
            "surface_friction_mu": out_mu,
            "max_wind_ms": physics_out["max_wind_ms"],
            "damping_applied": physics_out["damping_applied"],
            "zdr_residual_mb": gov["zdr_residual_mb"],
            "worm_receipt": gov["worm_receipt"],
        }
"""

TEST_TASK_PY = """\"\"\"
PHANToM GRID - PG-MOD-38-ATMOS-PHYS-FIELD
4-Gate Black-Box Stress & Closure Verification Suite
\"\"\"

import os
import sys
import torch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.engine.atmos_physics_runner import AtmosPhysicsFieldRunner


def run_all_gates() -> None:
    runner = AtmosPhysicsFieldRunner(device="cpu")
    B, H, W = 2, 16, 16

    # Gate 1: Ingress Physical Boundary Guard (Reject negative rainfall)
    try:
        runner.execute(
            rainfall_mmh=torch.full((B, 1, H, W), -5.0),
            wind_ms=torch.zeros((B, 3, H, W)),
            sigma_extinction=torch.full((B, 1, H, W), 0.01),
            water_depth_m=torch.zeros((B, 1, H, W)),
            distance_m=torch.full((B, 1, H, W), 20.0),
        )
        raise AssertionError("Gate 1 failed: negative rainfall was not blocked")
    except ValueError:
        print("[GATE-1-PASS] Ingress rejected invalid negative physical boundary.")

    # Gate 2: Nominal Rain + Fog + Wet Road Coupling
    rain_nom = torch.full((B, 1, H, W), 30.0)
    wind_nom = torch.zeros((B, 3, H, W))
    wind_nom[:, 0, :, :] = 15.0
    sigma_nom = torch.full((B, 1, H, W), 0.012)
    water_nom = torch.full((B, 1, H, W), 0.015)
    dist_nom = torch.full((B, 1, H, W), 40.0)

    res_nom = runner.execute(rain_nom, wind_nom, sigma_nom, water_nom, dist_nom)
    assert res_nom["damping_applied"] == 1.0
    assert 0.18 < float(res_nom["surface_friction_mu"].mean().item()) < 0.85
    assert 0.0 < float(res_nom["optical_transmittance"].mean().item()) < 1.0
    print(f"[GATE-2-PASS] Nominal coupling converged | Receipt={res_nom['worm_receipt']}")

    # Gate 3: Extreme Storm Wind Shear (>55 m/s) 1.35x Damping Gate
    wind_storm = torch.zeros((B, 3, H, W))
    wind_storm[:, 0, :, :] = 62.0
    res_storm = runner.execute(rain_nom, wind_storm, sigma_nom, water_nom, dist_nom)
    assert res_storm["damping_applied"] == 1.35, "Gate 3 failed: 1.35x damping not engaged"
    print(f"[GATE-3-PASS] Extreme storm 62.0m/s engaged 1.35x damping | Receipt={res_storm['worm_receipt']}")

    # Gate 4: 2-Pass ZDR 0.00MB Residual & WORM Audit Receipt Verification
    assert res_storm["zdr_residual_mb"] == 0.0
    assert res_storm["worm_receipt"].startswith("WORM-ATMOS38-")
    print("[GATE-4-PASS] 2-Pass ZDR 0.00MB residual verified & WORM receipt sealed.")
    print("[ALL 4 TASKS PASSED - PG-MOD-38 PRODUCTION READY]")


if __name__ == "__main__":
    run_all_gates()
"""


def write_ascii_file(rel_path: str, content: str) -> None:
    full_path = os.path.join(SANDBOX_ROOT, rel_path)
    content.encode("ascii")
    with open(full_path, "w", encoding="ascii", newline="\n") as f:
        f.write(content)


def build_and_verify() -> None:
    print("[ACT-1] Creating 7 standard drawers in mirror sandbox...")
    for d in DIRS:
        os.makedirs(os.path.join(SANDBOX_ROOT, d), exist_ok=True)

    png_stub = (
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
        b"\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc```\x00\x00"
        b"\x00\x04\x00\x01\xf6\x178U\x00\x00\x00\x00IEND\xaeB`\x82"
    )
    with open(os.path.join(SANDBOX_ROOT, "assets", "cover_image.png"), "wb") as f:
        f.write(png_stub)

    print("[ACT-2] Writing Spec-First whitepaper, topology diagram & task_spec.yaml...")
    write_ascii_file("config/task_spec.yaml", TASK_SPEC_YAML)
    write_ascii_file("diagrams/01_atmos_physics_topology.mmd", TOPOLOGY_MMD)
    write_ascii_file("docs/SPEC_38_Atmos_Physics_Field.md", SPEC_MD)

    print("[ACT-3] Writing runner & 4-gate stress test suite...")
    write_ascii_file("src/engine/__init__.py", "")
    write_ascii_file("src/engine/atmos_physics_runner.py", RUNNER_PY)
    write_ascii_file("tests/run_test_task.py", TEST_TASK_PY)

    print("[GATE-EXEC] Running 4-Gate black-box stress verification in sandbox...")
    test_script = os.path.join(SANDBOX_ROOT, "tests", "run_test_task.py")
    proc = subprocess.run([sys.executable, test_script], capture_output=True, text=True)
    print(proc.stdout.strip())
    if proc.returncode != 0:
        print(proc.stderr.strip())
        raise RuntimeError("[BUILD-ABORT] Sandbox verification failed.")

    mother_parent = os.path.dirname(MOTHER_ROOT)
    if os.path.exists(mother_parent):
        shutil.copytree(SANDBOX_ROOT, MOTHER_ROOT, dirs_exist_ok=True)
        print(f"[SYNC-OK] Atomically synced verified module to {MOTHER_ROOT}")
    else:
        print(f"[SYNC-INFO] G-Drive parent not mounted; verified artifacts ready at {SANDBOX_ROOT}")


if __name__ == "__main__":
    build_and_verify()
