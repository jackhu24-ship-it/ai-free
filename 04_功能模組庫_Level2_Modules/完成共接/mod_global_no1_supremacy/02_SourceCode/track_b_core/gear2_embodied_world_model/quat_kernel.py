"""Rust 四元數微內核的 ctypes 包裝。找不到 DLL 時嘗試用 cargo 建置。"""
import ctypes
import subprocess
import sys
from pathlib import Path

import numpy as np

KDIR = Path(__file__).resolve().parent / "rust_microkernel"
_NAME = {"win32": "phantom_kernel.dll", "darwin": "libphantom_kernel.dylib"}.get(sys.platform, "libphantom_kernel.so")
DLL = KDIR / "target" / "release" / _NAME


class KernelUnavailable(Exception):
    pass


def build() -> Path:
    try:
        subprocess.run(["cargo", "build", "--release"], cwd=KDIR, check=True, capture_output=True, timeout=300)
    except (OSError, subprocess.SubprocessError) as e:
        raise KernelUnavailable(f"cargo build failed: {type(e).__name__}") from e
    return DLL


def load() -> ctypes.CDLL:
    if not DLL.is_file():
        build()
    if not DLL.is_file():
        raise KernelUnavailable("dll missing")
    lib = ctypes.CDLL(str(DLL))
    lib.pg_quat_step.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_float]
    lib.pg_quat_step.restype = ctypes.c_int32
    lib.pg_bench_ns.argtypes = [ctypes.c_size_t, ctypes.c_size_t]
    lib.pg_bench_ns.restype = ctypes.c_double
    return lib


def quat_step(lib, q: np.ndarray, omega: np.ndarray, dt: float) -> int:
    """原地更新 q（n,4 float32，C 連續）。"""
    assert q.dtype == np.float32 and q.flags["C_CONTIGUOUS"] and q.shape[1] == 4
    assert omega.dtype == np.float32 and omega.flags["C_CONTIGUOUS"] and omega.shape == (q.shape[0], 3)
    return lib.pg_quat_step(q.ctypes.data, omega.ctypes.data, q.shape[0], dt)


def quat_step_reference(q: np.ndarray, omega: np.ndarray, dt: float) -> np.ndarray:
    """NumPy 參考實作（float64 計算），用來對照 Rust 結果。"""
    q = q.astype(np.float64)
    w = omega.astype(np.float64)
    qw, qx, qy, qz = q.T
    wx, wy, wz = w.T
    h = 0.5 * dt
    n = np.stack([qw + h * (-qx * wx - qy * wy - qz * wz),
                  qx + h * (qw * wx + qy * wz - qz * wy),
                  qy + h * (qw * wy + qz * wx - qx * wz),
                  qz + h * (qw * wz + qx * wy - qy * wx)], axis=1)
    return n / np.linalg.norm(n, axis=1, keepdims=True)
