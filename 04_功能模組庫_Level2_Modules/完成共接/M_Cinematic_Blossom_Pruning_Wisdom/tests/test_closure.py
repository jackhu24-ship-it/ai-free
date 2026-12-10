"""Gate 1: White-Box 4 Hard Gates + 7-Drawer & Rule 65 Cover Asset Verification."""
import sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.runner import BlossomPruningRunner
from src.kernels.module_kernel import VRAMFuseTrippedError

def run_gate1() -> int:
    required = [
        ROOT / "README.md",
        ROOT / "docs" / "TABLE_01_DEFENSE_MATRIX.md",
        ROOT / "diagrams" / "01_topology.mmd",
        ROOT / "diagrams" / "02_sequence.mmd",
        ROOT / "diagrams" / "03_state_damping.mmd",
        ROOT / "diagrams" / "04_security_boundary.mmd",
        ROOT / "config" / "task_spec.yaml",
        ROOT / "src" / "runner.py",
        ROOT / "src" / "kernels" / "module_kernel.py",
        ROOT / "assets" / "cover_image.png",
        ROOT / "assets" / "audit_receipts" / ".gitkeep",
    ]
    for p in required:
        assert p.exists(), f"Missing required SS-Tier artifact: {p}"
    assert (ROOT / "assets" / "cover_image.png").read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"

    runner = BlossomPruningRunner()
    pose = np.full((1, 16, 3), 0.3, dtype=np.float32)
    petals = np.zeros((256, 3), dtype=np.float32)

    # Gate 1.1: Nominal + 3-Pass ZDR
    r1 = runner.run_step(pose, petals, step_ratio=0.10)
    assert r1["damping_triggered"] is False
    assert r1["zdr_governance"]["staging_zeroed"] is True
    assert r1["zdr_governance"]["weakref_cleared"] is True

    # Gate 1.2: 33%/66% & Chaos Spike 1.35x Damping
    r2 = runner.run_step(np.full((1, 16, 3), 5.0, dtype=np.float32), petals, step_ratio=0.33)
    assert r2["damping_triggered"] is True
    assert r2["peak_post_velocity"] <= runner.config.max_angular_velocity + 1e-5

    # Gate 1.3: NaN Interception
    bad = pose.copy()
    bad[0, 0, 0] = np.nan
    caught = False
    try:
        runner.run_step(bad, petals, step_ratio=0.20)
    except ValueError:
        caught = True
    assert caught

    # Gate 1.4: 50.0GB VRAM Hard Breaker
    runner.kernel.vram_guard.set_simulated_usage_gb(50.5)
    tripped = False
    try:
        runner.run_step(pose, petals, step_ratio=0.40)
    except VRAMFuseTrippedError:
        tripped = True
    assert tripped

    print("[PASS] Gate 1 (White-Box Closure + 7 Drawers + Rule 65 Cover + 4 Hard Gates)")
    return 0

if __name__ == "__main__":
    sys.exit(run_gate1())
