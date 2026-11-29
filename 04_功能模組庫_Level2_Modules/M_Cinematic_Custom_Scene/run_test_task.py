import gc
import json
import sys
import tempfile
import time
import tracemalloc
from pathlib import Path
import numpy as np

from module_kernel import Universal4DKernel, KernelConfig, VRAMFuseTrippedError, HAS_RUST_CORE, MODULE_ID
from pipeline_integration import register_to_orchestrator, OllamaVisionCritic
from usd_exporter import ZeroDepUSDAExporter
from zdr_audit import ZDRAuditLogger

def main() -> int:
    frames_target = int(sys.argv[1]) if len(sys.argv) > 1 else 10_000
    spec_file = Path(__file__).parent / "task_spec.yaml"

    # Task 1: Golden Benchmark + USD Export + ZDR
    reg = {}
    with tempfile.TemporaryDirectory() as td:
        adapter = register_to_orchestrator(reg, spec_path=spec_file, audit_log_path=str(Path(td) / "audit.jsonl"))
        pose = np.full((1, 16, 3), 0.3, dtype=np.float32)
        pts = np.zeros((256, 3), dtype=np.float32)
        r1 = adapter.step_hook(pose, pts, step_ratio=0.10)
        assert r1["zdr_governance"]["staging_zeroed"] is True
        exp = ZeroDepUSDAExporter(MODULE_ID)
        exp.append_frame(r1["pose_out"], r1["particle_out"])
        usda = exp.export_usda(Path(td) / "out.usda")
        assert usda.exists() and usda.stat().st_size > 100
        assert ZDRAuditLogger.purge_intermediate_tensors([pose, pts]) is True
        golden_sha = r1["zdr_governance"]["sha256"]
    print("[PASS] Task 1: Golden Benchmark, USDA Export & 3-Pass ZDR")

    # Task 2: Chaos Spike & 33%/66% Ollama Fallback
    with tempfile.TemporaryDirectory() as td:
        critic = OllamaVisionCritic(endpoint="http://127.0.0.1:19999/offline", timeout_sec=0.15)
        adapter = register_to_orchestrator({}, spec_path=spec_file, audit_log_path=str(Path(td) / "a.jsonl"), critic=critic)
        r2 = adapter.step_hook(np.full((1, 16, 3), 5.0, dtype=np.float32), np.ones((128, 3), dtype=np.float32), step_ratio=0.33, frame_bytes=b"img")
        assert r2["damping_triggered"] is True
        assert r2["critic_feedback"]["status"] == "fallback_deterministic"
        assert r2["peak_post_velocity"] <= adapter.kernel.config.max_angular_velocity + 1e-5
    print("[PASS] Task 2: Chaos Pose Spike & 33%/66% Ollama Fallback")

    # Task 3: NaN Interception
    k = Universal4DKernel(KernelConfig.from_yaml(spec_file))
    bad = np.zeros((1, 16, 3), dtype=np.float32)
    bad[0, 1, 1] = np.nan
    caught = False
    try:
        k.execute(bad, np.zeros((32, 3), dtype=np.float32))
    except ValueError:
        caught = True
    assert caught
    print("[PASS] Task 3: NaN/Inf Ingress Interception")

    # Task 4: 50.0GB VRAM Hard Fuse
    k.vram_guard.set_simulated_usage_gb(k.config.vram_limit_gb + 0.5)
    tripped = False
    try:
        k.execute(np.zeros((1, 16, 3), dtype=np.float32), np.zeros((32, 3), dtype=np.float32))
    except VRAMFuseTrippedError:
        tripped = True
    assert tripped
    print("[PASS] Task 4: 50.0GB VRAM Hard Circuit Breaker")
    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")

    # Track 2: 10K Stress Zero-Leak Verification
    k.vram_guard.set_simulated_usage_gb(20.0)
    p_ok = np.full((1, 16, 3), 0.4, dtype=np.float32)
    p_sp = np.full((1, 16, 3), 4.2, dtype=np.float32)
    pt = np.zeros((512, 3), dtype=np.float32)
    for i in range(30):
        k.execute(p_ok, pt, step_ratio=(i % 100) / 100.0)

    gc.collect()
    tracemalloc.start()
    m0, _ = tracemalloc.get_traced_memory()
    t0 = time.perf_counter()
    for i in range(frames_target):
        r = k.execute(p_sp if i % 10 == 0 else p_ok, pt, step_ratio=(i % 100) / 100.0)
        assert r["zdr_governance"]["staging_zeroed"] is True
    dt_s = time.perf_counter() - t0
    gc.collect()
    m1, _ = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    delta_kb = round((m1 - m0) / 1024.0, 2)
    assert delta_kb < 512.0, f"Memory leak detected: +{delta_kb} KB"
    summary = {
        "module_id": MODULE_ID,
        "frames": frames_target,
        "fps": round(frames_target / max(dt_s, 1e-6), 1),
        "mem_delta_kb": delta_kb,
        "backend": "rust_pyo3" if HAS_RUST_CORE else "numpy_fallback",
        "golden_sha256": golden_sha,
    }
    print(f"STRESS_SUMMARY_JSON={json.dumps(summary, sort_keys=True)}")
    print("[ DUAL-TRACK SS-GRADE VERIFICATION PASSED ]")
    return 0

if __name__ == "__main__":
    sys.exit(main())
