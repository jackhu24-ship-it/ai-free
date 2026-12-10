"""Rust 微內核實測。Triton 部分因本機無 GPU/torch/triton 而 skip（見末尾）。

延遲定義（誠實界線）：一個控制步 = 64 關節的四元數積分+正規化。
84µs 是先前規劃的目標值；本測試量的是「這個定義」下的數字，
不等於先前其他賽事專案宣稱的 84µs（該處的量測定義未在本專案驗證）。
"""
import statistics
import sys
import time
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "02_SourceCode" / "track_b_core" / "gear2_embodied_world_model"))
import quat_kernel as qk  # noqa: E402

N_JOINTS = 64
BUDGET_US = 84.0


@pytest.fixture(scope="module")
def lib():
    try:
        return qk.load()
    except qk.KernelUnavailable as e:
        pytest.skip(f"Rust 內核不可用: {e}")


def _rand(n, seed=0):
    rng = np.random.default_rng(seed)
    q = rng.normal(size=(n, 4)).astype(np.float32)
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    w = rng.normal(size=(n, 3)).astype(np.float32)
    return np.ascontiguousarray(q), np.ascontiguousarray(w)


def test_matches_numpy_reference(lib):
    q, w = _rand(N_JOINTS)
    expected = qk.quat_step_reference(q, w, 0.001)
    assert qk.quat_step(lib, q, w, 0.001) == 0
    assert np.max(np.abs(q - expected)) < 1e-5


def test_norm_invariant_over_many_steps(lib):
    q, w = _rand(N_JOINTS, seed=1)
    for _ in range(20000):
        qk.quat_step(lib, q, w, 0.001)
    assert np.max(np.abs(np.linalg.norm(q, axis=1) - 1.0)) < 1e-4


@pytest.mark.parametrize("bad", [np.nan, np.inf, 0.0])
def test_degenerate_input_resets_to_unit(lib, bad):
    q = np.full((4, 4), bad, dtype=np.float32)
    w = np.zeros((4, 3), dtype=np.float32)
    qk.quat_step(lib, q, w, 0.001)
    assert np.allclose(np.linalg.norm(q, axis=1), 1.0, atol=1e-5)


def test_invalid_args_rejected(lib):
    q, w = _rand(4)
    assert lib.pg_quat_step(None, w.ctypes.data, 4, 0.001) == -1
    assert lib.pg_quat_step(q.ctypes.data, w.ctypes.data, 0, 0.001) == -1
    assert lib.pg_quat_step(q.ctypes.data, w.ctypes.data, 4, float("nan")) == -1


def test_latency_within_budget(lib, capsys):
    q, w = _rand(N_JOINTS)
    for _ in range(200):  # 暖機
        qk.quat_step(lib, q, w, 0.001)
    samples = []
    for _ in range(5000):
        t0 = time.perf_counter_ns()
        qk.quat_step(lib, q, w, 0.001)
        samples.append((time.perf_counter_ns() - t0) / 1000.0)
    samples.sort()
    p50, p99 = statistics.median(samples), samples[int(len(samples) * 0.99)]
    inner_us = lib.pg_bench_ns(N_JOINTS, 200000) / 1000.0
    with capsys.disabled():
        print(f"\n[latency] {N_JOINTS} joints | via ctypes p50={p50:.2f}us p99={p99:.2f}us | rust-internal mean={inner_us:.3f}us")
    assert p99 < BUDGET_US, f"p99={p99:.2f}us 超過 {BUDGET_US}us"


@pytest.mark.skip(reason="本機無 NVIDIA GPU，且未安裝 torch/triton；Triton SRAM 算子無法在此實測，需在 GPU 機器上補測")
def test_triton_kernel_on_gpu():
    raise NotImplementedError
