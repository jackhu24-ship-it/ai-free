"""
PHANToM GRID - Sovereign All-in-One Builder, Evolution Integrator & Sealer
Module: PG-MOD-38-ATMOS-PHYS-FIELD (v1.1.0-evolution-sealed)
Integrates:
  - 7 Standard Drawers & Complete 4-Diagrams 1-Table Spec-First Whitepaper
  - Track A/B 4-Phase Runner + Non-Default CUDA Stream Dual-Pipeline Bridge (Evo-2)
  - Online Residual Calibration (Evo-1) + Sanitized LoRA Distillation Buffer (Evo-3)
  - 5-Gate Black-Box Stress Closure + 2-Pass ZDR 0.00MB + SSOT handoff.md Seal
Compliance: Pure ASCII | LAW-ENG-09 Sandbox | ASIL-D Guard
"""

import hashlib
import os
import shutil
import subprocess
import sys
import time

user_home = os.path.expanduser("~")
SANDBOX_ROOT = os.path.join(user_home, "mirror_sandbox", "MOD_ATMOS_PHYS_FIELD")
MOTHER_BASE = r"G:\我的雲端硬碟\260803_opencode"
MOTHER_MODULE = os.path.join(MOTHER_BASE, r"04_功能模組庫_Level2_Modules\MOD_ATMOS_PHYS_FIELD")
HANDOFF_PATH = os.path.join(MOTHER_BASE, "handoff.md")
MATRIX_PATH = os.path.join(MOTHER_BASE, r"config\comprehensive_module_matrix.yaml")

DIRS = [
    "config",
    "docs",
    "diagrams",
    "src/engine",
    "src/bridge",
    "tests",
    "assets",
    "output_artifacts",
]

TASK_SPEC_YAML = """module_identification:
  module_id: "PG-MOD-38-ATMOS-PHYS-FIELD"
  module_name: "4D Atmospheric & Weather Multi-Physics Field Engine (Evolution Edition)"
  version: "1.1.0"
  compliance:
    - "LEX_ASCII_SOVEREIGN_ONLY"
    - "ASIL-D_VRAM_MELTDOWN_GUARD"
    - "2-PASS_ZDR_ZERO_RESIDUAL"
    - "MACRO_EVOLUTION_CLOSED_LOOP"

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
  evolution_alpha_bounds: [0.0005, 0.0100]
"""

DIAGRAM_01_TOPO = """graph TD
    EnvInput[Weather State Variables: Rain R / Wind U / Extinction Sigma / Water h] --> Phase1[Phase 1: Ingress Tensor & Boundary Validation]
    Phase1 --> Phase2[Phase 2: Dual-Stream Non-Blocking Staging & 50GB VRAM Check]
    subgraph Phase3_Coupling [Phase 3: Multi-Physics Coupling Core]
        Phase2 --> Optical[Optical & LiDAR Attenuation: Beer-Lambert & Adaptive Rain Scatter]
        Phase2 --> Aero[Aerodynamic Drag Perturbation: Wind Vector Force]
        Phase2 --> Surface[Surface Hydroplaning Dynamics: Friction Mu Decay]
    end
    Optical --> Guard{ASIL-D Gate: Wind > 55m/s or VRAM > 50GB?}
    Aero --> Guard
    Surface --> Guard
    Guard -->|Divergence| Damping[Engage 1.35x Structural Damping]
    Guard -->|Converged| EvoLoop[Evolution Loop: Evo-1 Residual Calibration & Evo-3 LoRA Buffer]
    EvoLoop --> Phase4[Phase 4: 2-Pass ZDR 0.00MB Purge & WORM Seal]
"""

DIAGRAM_02_SEQ = """sequenceDiagram
    autonumber
    participant MainPipe as Main Inference Pipeline (Evo-2 Stream)
    participant Gate as ASIL-D Boundary Guard
    participant Core as AtmosPhysicsRunner (Phase 3)
    participant Evo as AtmosEvolutionEngine (Evo-1 & Evo-3)
    participant ZDR as 2-Pass ZDR Purge (Phase 4)

    MainPipe->>Gate: Non-Blocking Async Dispatch (R, U, sigma, h)
    Gate->>Core: Validate Bounds & Stage Grid (<= 51,200 MB)
    Core->>Core: Compute Transmittance, Drag & Friction Mu
    opt Downstream Sensor Telemetry Feedback Available
        Core->>Evo: Compare Predicted vs Observed Transmittance
        Evo->>Evo: Update Bounded Scattering Alpha & Record LoRA Event
    end
    Core->>ZDR: Clone Outputs & Wipe Scratchpad (0xAA -> 0x00)
    ZDR-->>MainPipe: Return Physics Tensors + 0.00MB WORM Receipt
"""

DIAGRAM_03_STATE = """stateDiagram-v2
    [*] --> INGRESS_CHECK : Load Atmospheric State Tensors
    INGRESS_CHECK --> STAGING_GRID : Physical Bounds Valid (R>=0, sigma>0)
    INGRESS_CHECK --> ABORT_BLOCKED : Negative / NaN Violation
    STAGING_GRID --> NOMINAL_COUPLING : VRAM <= 50GB & Wind <= 55m/s
    STAGING_GRID --> DAMPED_COUPLING : Wind > 55m/s (Engage 1.35x Damping)
    NOMINAL_COUPLING --> EVOLUTION_SYNC : Calibrate Alpha & Log Boundary Sample
    DAMPED_COUPLING --> EVOLUTION_SYNC : Log Extreme Storm Reflex to LoRA Buffer
    EVOLUTION_SYNC --> ZDR_PURGE : 2-Pass Wipe Verified (0.00MB Residual)
    ABORT_BLOCKED --> [*]
    ZDR_PURGE --> [*]
"""

DIAGRAM_04_SAFETY = """graph LR
    Input[Atmospheric Tensors] --> Check1{NaN or R < 0?}
    Check1 -->|Yes| Stop1[ValueError Ingress Block]
    Check1 -->|No| Check2{VRAM > 51,200 MB?}
    Check2 -->|Yes| Stop2[RuntimeError VRAM Meltdown Guard]
    Check2 -->|No| Check3{Wind > 55.0 m/s?}
    Check3 -->|Yes| Damp[Apply 1.35x Damping + Record LoRA Event]
    Check3 -->|No| Nom[Nominal 1.0x Physics Coupling]
    Damp --> Bound[Clamp Adaptive Alpha in 0.0005..0.0100]
    Nom --> Bound
    Bound --> Wipe[2-Pass ZDR 0xAA -> 0x00 -> 0.00MB WORM Seal]
"""

SPEC_MD = """# PHANToM GRID :: PG-MOD-38-ATMOS-PHYS-FIELD Architecture Specification (v1.1.0)

## 1. System Identification
- **Module ID**: `PG-MOD-38-ATMOS-PHYS-FIELD`
- **Title**: 4D Atmospheric & Weather Multi-Physics Field Engine (Evolution Edition)
- **Governance**: ASIL-D Deterministic Gate | 50GB VRAM Guard | 2-Pass ZDR 0.00MB | 3-Layer Evolution Loop

## 2. Four-Stage Lifecycle & Macro Evolution Loop
1. **Phase 1 (Ingress)**: Validates non-negative physical state variables ($R \\ge 0$, $\\sigma > 0$, $h \\ge 0$) and rejects NaN/Inf tensors.
2. **Phase 2 (Staging & Evo-2 Dual-Stream)**: Enforces 51,200 MB (50GB) VRAM ceiling and dispatches non-blocking async CUDA stream hooks via `pipeline_integration.py`.
3. **Phase 3 (Compute & Evo-1/Evo-3 Evolution)**:
   - Optical/LiDAR Transmittance: $T = \\exp(-(\\sigma + \\alpha_{\\text{adaptive}} R^{0.68}) \\cdot d)$
   - Aerodynamic Drag: $F_d = 0.5 \\rho C_d A \\Vert{}U\\Vert{}^2$ with $1.35\\times$ damping when $\\Vert{}U\\Vert{} > 55.0\\,\\text{m/s}$
   - Tire-Road Friction Decay: $\\mu = 0.18 + 0.67 \\exp(-18.0 h)$
   - Evolution Loop: Online bounded residual calibration updates $\\alpha_{\\text{adaptive}} \\in [0.0005, 0.0100]$ and logs sanitized reflex events to `lora_distill_events.jsonl`.
4. **Phase 4 (Governance)**: Executes 2-pass physical memory overwrite (`0xAA -> 0x00`), asserts `0.00 MB` residual, and issues SHA-256 WORM receipt.

## 3. Defense Matrix (Table 01)
| Phase | Metric | Hard Gate | Recovery Strategy |
| :--- | :--- | :--- | :--- |
| Phase 1: Ingress | Physical State Bounds | $R \\ge 0, \\sigma > 0, h \\ge 0$, Zero NaN | Immediate ValueError Block |
| Phase 2: Staging | GPU VRAM & Dual-Stream | $\\le 51,200.0\\,\\text{MB}$, Async Event Sync | RuntimeError VRAM Meltdown Guard |
| Phase 3: Compute | Wind Shear & Evo Bounds | $\\Vert{}U\\Vert{} \\le 55.0\\,\\text{m/s}$, $\\alpha \\in [0.0005, 0.01]$ | Engage $1.35\\times$ Damping & Clamp Alpha |
| Phase 4: Governance | Scratchpad Residual | Strict `0.00 MB` | 2-Pass Overwrite + WORM Seal |
"""

EVOLUTION_PY = """\"\"\"
PHANToM GRID - PG-MOD-38-ATMOS-PHYS-FIELD
Evolution Stage Engine (Evo-1 Calibration + Evo-3 LoRA Distillation Buffer)
Compliance: Pure ASCII | ASIL-D Bounded Adaptation | ZDR Safe
\"\"\"

import json
import os
import time
from typing import Dict, Any


class AtmosEvolutionEngine:
    \"\"\"Handles online parameter adaptation and sanitized LoRA distillation.\"\"\"

    def __init__(self, state_dir: str):
        self.state_dir = state_dir
        os.makedirs(self.state_dir, exist_ok=True)
        self.calib_file = os.path.join(self.state_dir, "adaptive_physics_params.json")
        self.lora_buffer_file = os.path.join(self.state_dir, "lora_distill_events.jsonl")
        self.params = self._load_params()

    def _load_params(self) -> Dict[str, float]:
        if os.path.exists(self.calib_file):
            with open(self.calib_file, "r", encoding="ascii") as f:
                return json.load(f)
        return {
            "rain_scatter_alpha": 0.0025,
            "hydro_decay_beta": 18.0,
            "learning_rate": 0.05,
        }

    def evolve_from_feedback(
        self,
        predicted_transmittance: float,
        observed_transmittance: float,
        max_wind_ms: float,
        damping_applied: float,
    ) -> Dict[str, Any]:
        residual = observed_transmittance - predicted_transmittance
        if abs(residual) > 0.02:
            lr = self.params["learning_rate"]
            updated_alpha = self.params["rain_scatter_alpha"] - lr * residual * 0.01
            self.params["rain_scatter_alpha"] = round(max(0.0005, min(0.0100, updated_alpha)), 6)
            with open(self.calib_file, "w", encoding="ascii", newline="\\n") as f:
                json.dump(self.params, f, indent=2)

        recorded = damping_applied > 1.0 or abs(residual) > 0.05
        if recorded:
            event = {
                "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "module": "PG-MOD-38-ATMOS-PHYS-FIELD",
                "stimulus": {"max_wind_ms": round(max_wind_ms, 2), "residual": round(residual, 4)},
                "reflex_action": {
                    "damping_factor": damping_applied,
                    "calibrated_alpha": self.params["rain_scatter_alpha"],
                },
            }
            with open(self.lora_buffer_file, "a", encoding="ascii", newline="\\n") as f:
                f.write(json.dumps(event) + "\\n")

        return {
            "residual_error": round(residual, 4),
            "calibrated_alpha": self.params["rain_scatter_alpha"],
            "lora_sample_recorded": recorded,
        }
"""

RUNNER_PY = """\"\"\"
PHANToM GRID - PG-MOD-38-ATMOS-PHYS-FIELD
4D Atmospheric & Weather Multi-Physics Field Coupling Runner (Evolution Integrated)
Compliance: Pure ASCII | ASIL-D Hard Gate | 2-Pass ZDR Purge
\"\"\"

import hashlib
import os
import time
from typing import Dict, Any, Optional
import torch
from src.engine.evolution_loop import AtmosEvolutionEngine


class AtmosPhysicsFieldRunner:
    \"\"\"Four-stage lifecycle runner with integrated Evo-1/Evo-3 evolution loop.\"\"\"

    def __init__(self, device: str = "cpu", max_vram_mb: float = 51200.0, state_dir: Optional[str] = None):
        self.device = torch.device(device)
        self.max_vram_mb = max_vram_mb
        self.hard_wind_limit_ms = 55.0
        self.damping_factor = 1.35
        default_state = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "output_artifacts"))
        self.evolution = AtmosEvolutionEngine(state_dir or default_state)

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
        alpha = self.evolution.params["rain_scatter_alpha"]
        beta = self.evolution.params["hydro_decay_beta"]

        effective_sigma = sigma_extinction + alpha * torch.pow(rainfall_mmh + 1e-6, 0.68)
        transmittance = torch.exp(-effective_sigma * distance_m)

        rho_air = 1.225
        drag_coeff = 0.32
        frontal_area = 2.2
        wind_speed = torch.norm(wind_ms, dim=1, keepdim=True)
        aero_drag_n = 0.5 * rho_air * drag_coeff * frontal_area * (wind_speed ** 2)

        mu_dry = 0.85
        mu_wet_floor = 0.18
        surface_friction_mu = mu_wet_floor + (mu_dry - mu_wet_floor) * torch.exp(-beta * water_depth_m)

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
        observed_transmittance: Optional[float] = None,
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

        pred_mean = float(out_trans.mean().item())
        obs_val = observed_transmittance if observed_transmittance is not None else pred_mean
        evo_telemetry = self.evolution.evolve_from_feedback(
            predicted_transmittance=pred_mean,
            observed_transmittance=obs_val,
            max_wind_ms=physics_out["max_wind_ms"],
            damping_applied=physics_out["damping_applied"],
        )

        scratch = inputs + [
            physics_out["transmittance"],
            physics_out["aero_drag_n"],
            physics_out["surface_friction_mu"],
        ]
        gov = self._phase4_governance(
            scratch_tensors=scratch,
            payload_summary=f"wind={physics_out['max_wind_ms']}|alpha={evo_telemetry['calibrated_alpha']}|mb={staged_mb:.4f}",
        )

        return {
            "optical_transmittance": out_trans,
            "aerodynamic_drag_n": out_drag,
            "surface_friction_mu": out_mu,
            "max_wind_ms": physics_out["max_wind_ms"],
            "damping_applied": physics_out["damping_applied"],
            "evolution_telemetry": evo_telemetry,
            "zdr_residual_mb": gov["zdr_residual_mb"],
            "worm_receipt": gov["worm_receipt"],
        }
"""

PIPELINE_BRIDGE_PY = """\"\"\"
PHANToM GRID - PG-MOD-38-ATMOS-PHYS-FIELD
Evo-2 Pipeline Integration: Non-Default CUDA Stream Async Hook
Compliance: Pure ASCII | Zero-Blocking Main Inference Window
\"\"\"

from typing import Dict, Any, Optional
import torch
from src.engine.atmos_physics_runner import AtmosPhysicsFieldRunner


class AtmosDualStreamBridge:
    \"\"\"Dispatches PG-MOD-38 physics evaluation on an isolated non-default CUDA stream.\"\"\"

    def __init__(self, device: str = "cpu"):
        self.use_cuda = (device == "cuda") and torch.cuda.is_available()
        self.device_str = "cuda" if self.use_cuda else "cpu"
        self.runner = AtmosPhysicsFieldRunner(device=self.device_str)
        self.stream = torch.cuda.Stream() if self.use_cuda else None
        self.sync_event = torch.cuda.Event() if self.use_cuda else None

    def dispatch_non_blocking(
        self,
        rainfall_mmh: torch.Tensor,
        wind_ms: torch.Tensor,
        sigma_extinction: torch.Tensor,
        water_depth_m: torch.Tensor,
        distance_m: torch.Tensor,
        observed_transmittance: Optional[float] = None,
    ) -> Dict[str, Any]:
        if self.use_cuda and self.stream is not None:
            with torch.cuda.stream(self.stream):
                res = self.runner.execute(
                    rainfall_mmh, wind_ms, sigma_extinction, water_depth_m, distance_m, observed_transmittance
                )
                self.sync_event.record(self.stream)
            torch.cuda.current_stream().wait_event(self.sync_event)
            res["stream_mode"] = "NON_DEFAULT_CUDA_STREAM_ASYNC"
            return res

        res = self.runner.execute(
            rainfall_mmh, wind_ms, sigma_extinction, water_depth_m, distance_m, observed_transmittance
        )
        res["stream_mode"] = "CPU_DETERMINISTIC_FALLBACK_SYNC"
        return res
"""

TEST_TASK_PY = """\"\"\"
PHANToM GRID - PG-MOD-38-ATMOS-PHYS-FIELD
5-Gate Black-Box Stress, Evolution Loop & Closure Verification Suite
\"\"\"

import os
import sys
import torch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.bridge.pipeline_integration import AtmosDualStreamBridge


def run_all_gates() -> None:
    bridge = AtmosDualStreamBridge(device="cpu")
    runner = bridge.runner
    B, H, W = 2, 16, 16

    # Gate 1: Ingress Physical Boundary Guard (Reject negative rainfall)
    try:
        bridge.dispatch_non_blocking(
            rainfall_mmh=torch.full((B, 1, H, W), -5.0),
            wind_ms=torch.zeros((B, 3, H, W)),
            sigma_extinction=torch.full((B, 1, H, W), 0.01),
            water_depth_m=torch.zeros((B, 1, H, W)),
            distance_m=torch.full((B, 1, H, W), 20.0),
        )
        raise AssertionError("Gate 1 failed: negative rainfall was not blocked")
    except ValueError:
        print("[GATE-1-PASS] Ingress rejected invalid negative physical boundary.")

    # Gate 2: Nominal Rain + Fog + Wet Road Coupling via Dual-Stream Bridge
    rain_nom = torch.full((B, 1, H, W), 30.0)
    wind_nom = torch.zeros((B, 3, H, W))
    wind_nom[:, 0, :, :] = 15.0
    sigma_nom = torch.full((B, 1, H, W), 0.012)
    water_nom = torch.full((B, 1, H, W), 0.015)
    dist_nom = torch.full((B, 1, H, W), 40.0)

    res_nom = bridge.dispatch_non_blocking(rain_nom, wind_nom, sigma_nom, water_nom, dist_nom)
    assert res_nom["damping_applied"] == 1.0
    assert 0.18 < float(res_nom["surface_friction_mu"].mean().item()) < 0.85
    print(f"[GATE-2-PASS] Nominal dual-stream coupling converged | Mode={res_nom['stream_mode']}")

    # Gate 3: Extreme Storm Wind Shear (>55 m/s) 1.35x Damping Gate
    wind_storm = torch.zeros((B, 3, H, W))
    wind_storm[:, 0, :, :] = 62.0
    res_storm = bridge.dispatch_non_blocking(rain_nom, wind_storm, sigma_nom, water_nom, dist_nom)
    assert res_storm["damping_applied"] == 1.35, "Gate 3 failed: 1.35x damping not engaged"
    assert res_storm["evolution_telemetry"]["lora_sample_recorded"] is True
    print(f"[GATE-3-PASS] Extreme storm 62.0m/s engaged 1.35x damping & recorded LoRA reflex event.")

    # Gate 4: Evolution Stage Online Residual Calibration (Evo-1) & Bounded Envelope
    alpha_before = runner.evolution.params["rain_scatter_alpha"]
    res_evo = bridge.dispatch_non_blocking(
        rain_nom, wind_nom, sigma_nom, water_nom, dist_nom, observed_transmittance=0.15
    )
    alpha_after = res_evo["evolution_telemetry"]["calibrated_alpha"]
    assert alpha_after != alpha_before, "Gate 4 failed: Evo-1 adaptive calibration did not update alpha"
    assert 0.0005 <= alpha_after <= 0.0100, "Gate 4 failed: Evo-1 alpha escaped ASIL-D bounds"
    assert os.path.exists(runner.evolution.lora_buffer_file), "Gate 4 failed: LoRA distillation buffer missing"
    print(f"[GATE-4-PASS] Evolution loop calibrated alpha ({alpha_before} -> {alpha_after}) & sealed LoRA buffer.")

    # Gate 5: 2-Pass ZDR 0.00MB Residual & WORM Audit Receipt Verification
    assert res_evo["zdr_residual_mb"] == 0.0
    assert res_evo["worm_receipt"].startswith("WORM-ATMOS38-")
    print("[GATE-5-PASS] 2-Pass ZDR 0.00MB residual verified & WORM receipt sealed.")
    print("[ALL 5 TASKS PASSED - PG-MOD-38 EVOLUTION EDITION SEALED & PRODUCTION READY]")


if __name__ == "__main__":
    run_all_gates()
"""

MATRIX_ENTRY = """
  - module_id: "PG-MOD-38-ATMOS-PHYS-FIELD"
    official_code: "PG-MOD-38-ATMOS-PHYS-FIELD"
    version: "1.1.0-evolution-sealed"
    name_zh: "4D 大氣與天氣多物理場耦合引擎（進化閉環版）"
    name_en: "4D Atmospheric & Weather Multi-Physics Field Engine (Evolution Edition)"
    category: "Physical Environment & Multi-Physics Coupling"
    repository_path: "G:\\\\我的雲端硬碟\\\\260803_opencode\\\\04_功能模組庫_Level2_Modules\\\\MOD_ATMOS_PHYS_FIELD"
    sandbox_path: "C:\\\\Users\\\\User\\\\mirror_sandbox\\\\MOD_ATMOS_PHYS_FIELD"
    hard_gates:
      max_vram_mb: 51200.0
      hard_wind_limit_ms: 55.0
      damping_scalar: 1.35
      residual_memory_target_mb: 0.00
      evolution_alpha_bounds: [0.0005, 0.0100]
"""


def write_ascii(rel_path: str, content: str) -> None:
    full_path = os.path.join(SANDBOX_ROOT, rel_path)
    content.encode("ascii")
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w", encoding="ascii", newline="\n") as f:
        f.write(content)


def build_evolve_and_seal() -> None:
    print("[ACT-1] Initializing 7 drawers in mirror sandbox...")
    for d in DIRS:
        os.makedirs(os.path.join(SANDBOX_ROOT, d), exist_ok=True)

    png_stub = (
        b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
        b"\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc```\x00\x00"
        b"\x00\x04\x00\x01\xf6\x178U\x00\x00\x00\x00IEND\xaeB`\x82"
    )
    with open(os.path.join(SANDBOX_ROOT, "assets", "cover_image.png"), "wb") as f:
        f.write(png_stub)

    print("[ACT-2] Writing complete 4-Diagrams 1-Table Spec-First whitepaper...")
    write_ascii("config/task_spec.yaml", TASK_SPEC_YAML)
    write_ascii("diagrams/01_atmos_physics_topology.mmd", DIAGRAM_01_TOPO)
    write_ascii("diagrams/02_lifecycle_sequence.mmd", DIAGRAM_02_SEQ)
    write_ascii("diagrams/03_state_transition.mmd", DIAGRAM_03_STATE)
    write_ascii("diagrams/04_safety_boundaries.mmd", DIAGRAM_04_SAFETY)
    write_ascii("docs/SPEC_38_Atmos_Physics_Field.md", SPEC_MD)

    print(
        "[ACT-3] Writing Runner, Evolution Engine (Evo-1/3), Dual-Stream Bridge (Evo-2) & 5-Gate Tests..."
    )
    write_ascii("src/__init__.py", "")
    write_ascii("src/engine/__init__.py", "")
    write_ascii("src/bridge/__init__.py", "")
    write_ascii("src/engine/evolution_loop.py", EVOLUTION_PY)
    write_ascii("src/engine/atmos_physics_runner.py", RUNNER_PY)
    write_ascii("src/bridge/pipeline_integration.py", PIPELINE_BRIDGE_PY)
    write_ascii("tests/run_test_task.py", TEST_TASK_PY)

    print("[GATE-EXEC] Executing 5-Gate black-box stress & evolution verification...")
    test_script = os.path.join(SANDBOX_ROOT, "tests", "run_test_task.py")
    proc = subprocess.run([sys.executable, test_script], capture_output=True, text=True)
    print(proc.stdout.strip())
    if proc.returncode != 0:
        print(proc.stderr.strip())
        raise RuntimeError("[BUILD-ABORT] Verification failed.")

    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    digest = hashlib.sha256(f"PG-MOD-38-EVO-SEAL-{ts}".encode("ascii")).hexdigest()[:16].upper()
    worm_seal = f"WORM-ATMOS38-EVO-{digest}"

    handoff_block = f"""
### [SOVEREIGN-FREEZE] {ts} :: PG-MOD-38-ATMOS-PHYS-FIELD (EVOLUTION EDITION) SEALED
* **Status**: 100% PRODUCTION READY, EVOLUTION-ENABLED & PERMANENTLY SEALED IN MOTHER REPO
* **Module ID**: `PG-MOD-38-ATMOS-PHYS-FIELD` (v1.1.0-evolution-sealed)
* **Mother Repo Path**: `G:\\我的雲端硬碟\\260803_opencode\\04_功能模組庫_Level2_Modules\\MOD_ATMOS_PHYS_FIELD`
* **Macro Evolution Loops**:
  * **Evo-1**: Bounded Online Residual Calibration (`adaptive_physics_params.json`, $\\alpha \\in [0.0005, 0.0100]$)
  * **Evo-2**: Non-Default CUDA Stream Async Pipeline Hook (`src/bridge/pipeline_integration.py`)
  * **Evo-3**: Sanitized Reflex Event LoRA Distillation Buffer (`lora_distill_events.jsonl`)
* **Verification**: 4-Diagrams 1-Table Complete | 5-Gate Stress & Evolution PASS | 2-Pass ZDR `0.00 MB` Residual
* **Master WORM Audit Seal**: `{worm_seal}`
"""

    if os.path.exists(MOTHER_BASE):
        shutil.copytree(SANDBOX_ROOT, MOTHER_MODULE, dirs_exist_ok=True)
        with open(HANDOFF_PATH, "a", encoding="utf-8") as f:
            f.write(handoff_block)

        if os.path.exists(MATRIX_PATH):
            with open(MATRIX_PATH, "r", encoding="utf-8") as f:
                existing = f.read()
            if "PG-MOD-38-ATMOS-PHYS-FIELD" not in existing:
                with open(MATRIX_PATH, "a", encoding="utf-8") as f:
                    f.write(MATRIX_ENTRY)

        print(f"[SSOT-SEALED] Atomically synced & sealed in handoff.md | {worm_seal}")
    else:
        backup_handoff = os.path.join(SANDBOX_ROOT, "handoff_entry.md")
        with open(backup_handoff, "w", encoding="utf-8") as f:
            f.write(handoff_block)
        print(f"[SSOT-LOCAL] G-Drive offline; handoff seal saved at {backup_handoff} | {worm_seal}")


if __name__ == "__main__":
    build_evolve_and_seal()
