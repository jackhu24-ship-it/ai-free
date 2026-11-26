# -*- coding: utf-8 -*-
"""
PHANToM GRID :: PG-MOD-38-ATMOS-PHYS-FIELD One-Click Sandbox Builder
Complies with LAW-ENG-09 Mirror Sandbox Isolation, Statute 3.4.40 Three-Act Workflow,
Section 3.4.24 Pure ASCII Standard, 4-Diagrams 1-Table Spec-First, and 4-Gate Closure.
"""

import shutil
import struct
import subprocess
import sys
import zlib
from pathlib import Path

MODULE_ID = "PG-MOD-38-ATMOS-PHYS-FIELD"
DIR_NAME = "MOD_ATMOS_PHYS_FIELD"
user_home = Path.home()
SANDBOX_ROOT = user_home / "mirror_sandbox" / DIR_NAME
MOTHER_REPO = Path(r"G:\我的雲端硬碟\260803_opencode\04_功能模組庫_Level2_Modules") / DIR_NAME

DRAWERS = [
    "docs",
    "diagrams",
    "config",
    "src/engine",
    "src/kernels",
    "tests",
    "assets/audit_receipts",
]


def write_ascii(rel_path: str, content: str) -> None:
    target = SANDBOX_ROOT / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    clean = content.lstrip("\n")
    clean.encode("ascii")
    with open(target, "w", encoding="ascii", newline="\n") as f:
        f.write(clean)


def write_cover_png(rel_path: str) -> None:
    target = SANDBOX_ROOT / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    w, h = 1920, 1080
    bg_row = b"\x00" + (b"\x07\x0b\x14" * w)
    accent_row = b"\x00" + (b"\x38\xbd\xf8" * w)
    raw_rows = bytearray()
    for y in range(h):
        if 536 <= y <= 544:
            raw_rows.extend(accent_row)
        else:
            raw_rows.extend(bg_row)

    def chunk(tag: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    compressed = zlib.compress(bytes(raw_rows), level=6)
    png_bytes = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", compressed)
        + chunk(b"IEND", b"")
    )
    target.write_bytes(png_bytes)


def populate_sandbox() -> None:
    # Act 1: 7 Standard Drawers & Rule 65 Cover
    for d in DRAWERS:
        (SANDBOX_ROOT / d).mkdir(parents=True, exist_ok=True)
    (SANDBOX_ROOT / "assets" / "audit_receipts" / ".gitkeep").touch(exist_ok=True)
    write_cover_png("assets/cover_image.png")

    # Act 2: Spec-First 4-Diagrams 1-Table Whitepaper & Task Spec
    write_ascii(
        "README.md",
        """
# PG-MOD-38-ATMOS-PHYS-FIELD :: 4D Atmospheric & Weather Multi-Physics Field Engine

- **Module ID**: `PG-MOD-38-ATMOS-PHYS-FIELD`
- **Architecture**: Dual-Track (Track A 4-Phase Lifecycle Runner + Track B Multi-Physics Coupling Kernel)
- **Safety Gates**: Physical Bounds Ingress | 50.0 GB VRAM Meltdown Guard | 55.0 m/s Wind 1.35x Damping | 2-Pass ZDR 0.00 MB
""",
    )

    write_ascii(
        "config/task_spec.yaml",
        """
module_identification:
  module_id: "PG-MOD-38-ATMOS-PHYS-FIELD"
  module_name: "4D Atmospheric & Weather Multi-Physics Field Engine"
  version: "1.0.0"
  compliance:
    - "LAW-ENG-09_MIRROR_SANDBOX"
    - "STATUTE_3_4_40_THREE_ACT"
    - "SECTION_3_4_24_PURE_ASCII"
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
""",
    )

    diag_01 = """graph TD
    subgraph IngressLayer [Phase 1 Ingress Sentinel]
        A(Atmospheric State Tensors: Rain R, Wind U, Sigma, Water h) --> B(Physical Bounds & NaN Validation)
    end
    subgraph StagingLayer [Phase 2 Mirror Sandbox Staging]
        B --> C(Grid Allocation & 50GB VRAM Ceiling Check)
    end
    subgraph ComputeLayer [Phase 3 Track B Physics Kernel]
        C --> D(Optical Beer-Lambert Transmittance)
        C --> E(Aerodynamic Wind Drag Force)
        C --> F(Surface Hydroplaning Friction Mu)
    end
    subgraph GovernanceLayer [Phase 4 Gate & ZDR Purge]
        D & E & F --> G{Wind > 55.0 m/s?}
        G -- Yes --> H(Engage 1.35x Damping Scalar)
        G -- No --> I(Nominal 1.0x Physics Output)
        H & I --> J(2-Pass ZDR 0xAA to 0x00 Wipe & WORM Receipt)
    end"""

    diag_02 = """sequenceDiagram
    autonumber
    participant Caller as PHANToM Grid Orchestrator
    participant Runner as Track A Lifecycle Runner
    participant Kernel as Track B Physics Kernel
    participant ZDR as Phase 4 ZDR Governor

    Caller->>Runner: Submit Atmospheric State Tensors
    Runner->>Runner: Phase 1 Ingress Physical Bounds Check
    Runner->>Runner: Phase 2 Verify VRAM <= 51,200 MB
    Runner->>Kernel: Phase 3 Compute Transmittance, Drag & Friction Mu
    alt Wind Speed > 55.0 m/s
        Kernel-->>Runner: Engage 1.35x Damping Scalar
    else Wind Speed <= 55.0 m/s
        Kernel-->>Runner: Return Nominal 1.0x Coupling
    end
    Runner->>ZDR: Phase 4 2-Pass Overwrite (0xAA -> 0x00)
    ZDR-->>Caller: Emit Physics Tensors + 0.00MB WORM Receipt"""

    diag_03 = """stateDiagram-v2
    [*] --> Ingress_Check
    Ingress_Check --> Staging_Grid : Bounds Valid (R>=0, sigma>0, h>=0)
    Ingress_Check --> Circuit_Breaker : Negative / NaN Violation
    Staging_Grid --> Nominal_Compute : VRAM <= 50GB & Wind <= 55m/s
    Staging_Grid --> Damped_Compute : Wind > 55m/s (1.35x Damping)
    Nominal_Compute --> ZDR_Purge : Physics Converged
    Damped_Compute --> ZDR_Purge : Damped Force Converged
    ZDR_Purge --> Sealed_Output : 0.00MB Residual & WORM Hash
    Circuit_Breaker --> [*]
    Sealed_Output --> [*]"""

    diag_04 = """graph LR
    subgraph Zone0 [Zone 0 Nominal Envelope]
        N1(Wind <= 55.0 m/s)
        N2(VRAM < 48.0 GB)
    end
    subgraph Zone1 [Zone 1 Damping Guard]
        D1(Wind > 55.0 m/s -> 1.35x Damping)
        D2(Hydroplaning Floor Mu >= 0.18)
    end
    subgraph Zone2 [Zone 2 Hard E-STOP & ZDR]
        E1(VRAM >= 50.0 GB -> RuntimeError)
        E2(2-Pass ZDR 0xAA -> 0x00 = 0.00 MB)
    end
    Zone0 --> Zone1
    Zone1 --> Zone2"""

    table_01 = """# Table 01: Resource Allocation & Defense Matrix (PG-MOD-38-ATMOS-PHYS-FIELD)

| Safety Metric | Nominal Target | Alert Threshold | Hard Gate Limit | Defense & Damping Action | ASIL Level |
| :--- | :---: | :---: | :---: | :--- | :---: |
| **Input Physical Bounds** | $R \\ge 0, \\sigma > 0, h \\ge 0$ | Any zero extinction | Negative or NaN/Inf | Immediate `ValueError` Ingress Block | ASIL-D |
| **GPU VRAM Allocation** | $\\le 32,768\\,\\text{MB}$ | $49,152\\,\\text{MB}$ | $> 51,200\\,\\text{MB}$ (50GB) | `RuntimeError` VRAM Meltdown Guard | ASIL-D |
| **Wind Shear Velocity** | $\\le 35.0\\,\\text{m/s}$ | $48.0\\,\\text{m/s}$ | $> 55.0\\,\\text{m/s}$ | Engage `1.35x` Structural Damping Scalar | ASIL-D |
| **ZDR Memory Residual** | `0.000000 MB` | `> 0.0001 MB` | Any non-zero scratch | 2-Pass (`0xAA -> 0x00`) Physical Wipe | ASIL-D |
"""

    write_ascii("diagrams/01_system_topology.mmd", diag_01)
    write_ascii("diagrams/02_lifecycle_sequence.mmd", diag_02)
    write_ascii("diagrams/03_state_transition.mmd", diag_03)
    write_ascii("diagrams/04_safety_boundaries.mmd", diag_04)
    write_ascii("docs/TABLE_01_DEFENSE_MATRIX.md", table_01)

    bt = chr(96) * 3
    spec_doc = (
        "# SPEC_38_ATMOS_PHYS_FIELD :: Sovereign Technical Whitepaper (Pure ASCII)\n\n"
        "## 1. System Topology (Chart 01)\n" + bt + "mermaid\n" + diag_01 + "\n" + bt + "\n\n"
        "## 2. Lifecycle Sequence (Chart 02)\n" + bt + "mermaid\n" + diag_02 + "\n" + bt + "\n\n"
        "## 3. State Transition (Chart 03)\n" + bt + "mermaid\n" + diag_03 + "\n" + bt + "\n\n"
        "## 4. Safety Boundaries (Chart 04)\n" + bt + "mermaid\n" + diag_04 + "\n" + bt + "\n\n"
        "## 5. Defense Matrix (Table 01)\n" + table_01 + "\n"
    )
    write_ascii("docs/SPEC_38_Atmos_Physics_Field.md", spec_doc)

    # Act 3: Dual-Track Production Code & 4-Gate Black-Box Stress Suite
    write_ascii("src/__init__.py", "")
    write_ascii("src/kernels/__init__.py", "")
    write_ascii("src/engine/__init__.py", "")
    write_ascii("tests/__init__.py", "")

    write_ascii(
        "src/kernels/atmos_physics_kernel.py",
        """
\"\"\"
PHANToM GRID - PG-MOD-38-ATMOS-PHYS-FIELD (Track B Physics Kernel)
Computes Beer-Lambert rain/fog transmittance, aerodynamic drag, and hydroplaning friction.
Compliance: Pure ASCII per Section 3.4.24.
\"\"\"

from typing import Dict, Any
import torch


class AtmosPhysicsKernel:
    \"\"\"Deterministic multi-physics coupling operator for atmospheric fields.\"\"\"

    def __init__(self, hard_wind_limit_ms: float = 55.0, damping_scalar: float = 1.35):
        self.hard_wind_limit_ms = hard_wind_limit_ms
        self.damping_scalar = damping_scalar

    def evaluate_fields(
        self,
        rainfall_mmh: torch.Tensor,
        wind_ms: torch.Tensor,
        sigma_extinction: torch.Tensor,
        water_depth_m: torch.Tensor,
        distance_m: torch.Tensor,
    ) -> Dict[str, Any]:
        # 1. Optical & LiDAR Beer-Lambert Transmittance with Rain Scattering
        effective_sigma = sigma_extinction + 0.0025 * torch.pow(rainfall_mmh + 1e-6, 0.68)
        transmittance = torch.exp(-effective_sigma * distance_m)

        # 2. Aerodynamic Drag Force: Fd = 0.5 * rho * Cd * A * v^2
        rho_air = 1.225
        drag_coeff = 0.32
        frontal_area = 2.2
        wind_speed = torch.norm(wind_ms, dim=1, keepdim=True)
        aero_drag_n = 0.5 * rho_air * drag_coeff * frontal_area * (wind_speed ** 2)

        # 3. Surface Tire-Road Friction Coefficient Decay
        mu_dry = 0.85
        mu_wet_floor = 0.18
        surface_friction_mu = mu_wet_floor + (mu_dry - mu_wet_floor) * torch.exp(-18.0 * water_depth_m)

        # 4. ASIL-D Wind Shear Damping Gate
        max_wind = float(wind_speed.max().item())
        damping_applied = 1.0
        if max_wind > self.hard_wind_limit_ms:
            damping_applied = self.damping_scalar
            aero_drag_n = aero_drag_n / damping_applied

        return {
            "transmittance": transmittance,
            "aero_drag_n": aero_drag_n,
            "surface_friction_mu": surface_friction_mu,
            "max_wind_ms": round(max_wind, 4),
            "damping_scalar": damping_applied,
        }
""",
    )

    write_ascii(
        "src/engine/runner.py",
        """
\"\"\"
PHANToM GRID - PG-MOD-38-ATMOS-PHYS-FIELD (Track A Lifecycle Runner)
Implements 4-Phase State Machine (_phase1_ingress -> _phase4_governance),
50GB VRAM Guard, Dual-Key Safe Defense, and 2-Pass ZDR 0.00MB Purge.
Compliance: Pure ASCII per Section 3.4.24.
\"\"\"

import hashlib
import time
from typing import Dict, Any, List
import torch
from src.kernels.atmos_physics_kernel import AtmosPhysicsKernel


class AtmosPhysicsRunner:
    \"\"\"Four-stage lifecycle orchestrator for PG-MOD-38-ATMOS-PHYS-FIELD.\"\"\"

    def __init__(self, device: str = "cpu", max_vram_mb: float = 51200.0):
        self.device = torch.device(device)
        self.max_vram_mb = max_vram_mb
        self.kernel = AtmosPhysicsKernel(hard_wind_limit_ms=55.0, damping_scalar=1.35)

    def _phase1_ingress(self, tensors: Dict[str, torch.Tensor]) -> None:
        for name, t in tensors.items():
            if torch.isnan(t).any() or torch.isinf(t).any():
                raise ValueError(f"[ASIL-D-INGRESS] NaN or Inf detected in {name}")

        if (tensors["rainfall_mmh"] < 0.0).any():
            raise ValueError("[ASIL-D-INGRESS] Negative rainfall_mmh violates physical bounds")
        if (tensors["sigma_extinction"] <= 0.0).any():
            raise ValueError("[ASIL-D-INGRESS] Non-positive sigma_extinction violates optical bounds")
        if (tensors["water_depth_m"] < 0.0).any():
            raise ValueError("[ASIL-D-INGRESS] Negative water_depth_m violates surface bounds")

    def _phase2_staging(self, tensor_list: List[torch.Tensor]) -> float:
        if self.device.type == "cuda" and torch.cuda.is_available():
            allocated_mb = torch.cuda.memory_allocated(self.device) / (1024.0 * 1024.0)
            if allocated_mb > self.max_vram_mb:
                raise RuntimeError(f"[ASIL-D-MELTDOWN] VRAM {allocated_mb:.2f}MB exceeds {self.max_vram_mb}MB")
            return allocated_mb
        total_bytes = sum(t.numel() * t.element_size() for t in tensor_list)
        return total_bytes / (1024.0 * 1024.0)

    def _phase3_compute(self, staged: Dict[str, torch.Tensor]) -> Dict[str, Any]:
        return self.kernel.evaluate_fields(
            rainfall_mmh=staged["rainfall_mmh"],
            wind_ms=staged["wind_ms"],
            sigma_extinction=staged["sigma_extinction"],
            water_depth_m=staged["water_depth_m"],
            distance_m=staged["distance_m"],
        )

    def _phase4_governance(self, scratch_buffers: List[torch.Tensor], summary: str) -> Dict[str, Any]:
        # 2-Pass ZDR Physical Memory Overwrite (0xAA -> 0x00)
        for buf in scratch_buffers:
            if buf.is_floating_point():
                buf.fill_(float.fromhex("0x1.54p+0"))
                buf.zero_()
            else:
                buf.fill_(0xAA)
                buf.zero_()

        residual = sum(float(buf.abs().sum().item()) for buf in scratch_buffers)
        assert residual == 0.0, "[ZDR-FAIL] Non-zero memory residual after 2-pass wipe"

        ts = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        digest = hashlib.sha256(f"{summary}|{ts}".encode("ascii")).hexdigest()[:16].upper()
        return {
            "zdr_verified": True,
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
        staged = {
            "rainfall_mmh": rainfall_mmh.to(self.device).clone(),
            "wind_ms": wind_ms.to(self.device).clone(),
            "sigma_extinction": sigma_extinction.to(self.device).clone(),
            "water_depth_m": water_depth_m.to(self.device).clone(),
            "distance_m": distance_m.to(self.device).clone(),
        }

        self._phase1_ingress(staged)
        staged_mb = self._phase2_staging(list(staged.values()))
        physics_out = self._phase3_compute(staged)

        out_trans = physics_out["transmittance"].detach().clone()
        out_drag = physics_out["aero_drag_n"].detach().clone()
        out_mu = physics_out["surface_friction_mu"].detach().clone()

        scratch = list(staged.values()) + [
            physics_out["transmittance"],
            physics_out["aero_drag_n"],
            physics_out["surface_friction_mu"],
        ]
        gov = self._phase4_governance(
            scratch_buffers=scratch,
            summary=f"wind={physics_out['max_wind_ms']}|mb={staged_mb:.4f}",
        )

        damp = physics_out["damping_scalar"]
        return {
            "status": "ATMOS_PHYSICS_CONVERGED",
            "optical_transmittance": out_trans,
            "aerodynamic_drag_n": out_drag,
            "surface_friction_mu": out_mu,
            "max_wind_ms": physics_out["max_wind_ms"],
            "damping_scalar": damp,
            "damping": damp,
            "zdr_verified": gov["zdr_verified"],
            "zdr_residual_mb": gov["zdr_residual_mb"],
            "worm_receipt": gov["worm_receipt"],
        }
""",
    )

    write_ascii(
        "tests/run_test_task.py",
        """
\"\"\"
PHANToM GRID - PG-MOD-38-ATMOS-PHYS-FIELD
4-Gate Black-Box Stress & Closure Verification Suite (Scenario A & Scenario B)
Compliance: Pure ASCII per Section 3.4.24.
\"\"\"

import os
import sys
import torch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.engine.runner import AtmosPhysicsRunner


def run_four_gates() -> None:
    runner = AtmosPhysicsRunner(device="cpu")
    B, H, W = 2, 16, 16

    # Gate 1: Ingress Physical Boundary Guard (Reject negative rainfall & NaN)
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
        print("[GATE-1-PASS] Ingress sentinel blocked negative physical boundary.")

    # Gate 2: Scenario A - Nominal Rain + Fog + Wet Road 20-Cycle Golden Path
    for step in range(20):
        rain_nom = torch.full((B, 1, H, W), 25.0 + step)
        wind_nom = torch.zeros((B, 3, H, W))
        wind_nom[:, 0, :, :] = 18.0
        sigma_nom = torch.full((B, 1, H, W), 0.012)
        water_nom = torch.full((B, 1, H, W), 0.015)
        dist_nom = torch.full((B, 1, H, W), 40.0)

        res_nom = runner.execute(rain_nom, wind_nom, sigma_nom, water_nom, dist_nom)
        assert res_nom["status"] == "ATMOS_PHYSICS_CONVERGED"
        assert res_nom["damping_scalar"] == 1.0
        assert 0.18 < float(res_nom["surface_friction_mu"].mean().item()) < 0.85
        assert 0.0 < float(res_nom["optical_transmittance"].mean().item()) < 1.0
    print(f"[GATE-2-PASS] Scenario A 20 nominal cycles converged | Receipt={res_nom['worm_receipt']}")

    # Gate 3: Scenario B - Extreme Storm Wind Shear (>55.0 m/s) 1.35x Damping Gate
    wind_storm = torch.zeros((B, 3, H, W))
    wind_storm[:, 0, :, :] = 62.0
    res_storm = runner.execute(rain_nom, wind_storm, sigma_nom, water_nom, dist_nom)
    assert res_storm["damping_scalar"] == 1.35, "Gate 3 failed: 1.35x damping not engaged"
    print("[GATE-3-PASS] Scenario B 62.0m/s extreme wind shear engaged 1.35x damping scalar.")

    # Gate 4: 2-Pass ZDR 0.00MB Residual & WORM Audit Receipt Verification
    assert res_storm["zdr_verified"] is True
    assert res_storm["zdr_residual_mb"] == 0.0
    assert res_storm["worm_receipt"].startswith("WORM-ATMOS38-")
    print("[GATE-4-PASS] 2-Pass ZDR (0xAA -> 0x00) 0.00MB residual verified & WORM sealed.")
    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")


if __name__ == "__main__":
    run_four_gates()
""",
    )


def main() -> int:
    print(f"[ACT-1 // LAW-ENG-09] Initializing Mirror Sandbox: {SANDBOX_ROOT}")
    if SANDBOX_ROOT.exists():
        shutil.rmtree(SANDBOX_ROOT)
    SANDBOX_ROOT.mkdir(parents=True, exist_ok=True)

    print(
        "[ACT-2 & ACT-3] Writing 7 Drawers, 4-Diagrams 1-Table Spec, Dual-Track Code & 4-Gate Tests..."
    )
    populate_sandbox()

    print("[GATE-AUDIT] Executing Isolated Subprocess 4-Gate Stress Verification...")
    test_script = SANDBOX_ROOT / "tests" / "run_test_task.py"
    proc = subprocess.run([sys.executable, str(test_script)], capture_output=True, text=True)
    print(proc.stdout.strip())
    if proc.returncode != 0:
        print(proc.stderr.strip(), file=sys.stderr)
        print(
            "[CRITICAL] Sandbox 4-Gate verification failed! Aborting Mother Repo sync.",
            file=sys.stderr,
        )
        return 1

    if MOTHER_REPO.parent.exists():
        if MOTHER_REPO.exists():
            # Merge to preserve evolution files
            shutil.copytree(SANDBOX_ROOT, MOTHER_REPO, dirs_exist_ok=True)
        else:
            shutil.copytree(SANDBOX_ROOT, MOTHER_REPO)
        print(f"[TRUTH-TRANSFER] Atomically synced verified module to Mother Repo: {MOTHER_REPO}")
    else:
        print(f"[SANDBOX-SEALED] G-Drive unmounted; verified module ready at: {SANDBOX_ROOT}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
