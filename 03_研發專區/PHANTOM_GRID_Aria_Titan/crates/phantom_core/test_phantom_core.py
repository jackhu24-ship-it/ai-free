import ctypes
import os
import time
import numpy as np

# 1. 載入編譯好的 phantom_core.dll
dll_path = r"C:\cargo_target\release\phantom_core.dll"
if not os.path.exists(dll_path):
    raise FileNotFoundError(f"找不到動態庫: {dll_path}")

phantom = ctypes.CDLL(dll_path)

# 定義 C-ABI 介面簽名
phantom.phantom_rmsnorm_f32.argtypes = [
    ctypes.POINTER(ctypes.c_float),  # x
    ctypes.POINTER(ctypes.c_float),  # weight
    ctypes.POINTER(ctypes.c_float),  # out
    ctypes.c_size_t,                 # n
    ctypes.c_float                   # eps
]
phantom.phantom_rmsnorm_f32.restype = ctypes.c_int

def rust_rmsnorm(x: np.ndarray, weight: np.ndarray, eps: float = 1e-5) -> np.ndarray:
    assert x.dtype == np.float32 and weight.dtype == np.float32
    n = x.size
    out = np.empty(n, dtype=np.float32)

    ptr_x = x.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    ptr_w = weight.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
    ptr_out = out.ctypes.data_as(ctypes.POINTER(ctypes.c_float))

    ret = phantom.phantom_rmsnorm_f32(ptr_x, ptr_w, ptr_out, n, ctypes.c_float(eps))
    if ret != 0:
        raise RuntimeError("phantom_rmsnorm_f32 執行異常")
    return out

# 2. 正確性校驗 (Golden Output Verification)
print("=" * 60)
print(">>> [Phase 1] 算子精度校驗 (vs NumPy Golden Reference)")
dim = 4096
np.random.seed(42)
x = np.random.randn(dim).astype(np.float32)
w = np.ones(dim, dtype=np.float32)
eps = 1e-5

# NumPy 基準值
golden_rms = 1.0 / np.sqrt(np.mean(x ** 2) + eps)
golden_out = x * golden_rms * w

# Rust 微內核計算值
rust_out = rust_rmsnorm(x, w, eps)

max_diff = np.max(np.abs(golden_out - rust_out))
print(f"向量維度: {dim} | 最大誤差 (Max Absolute Diff): {max_diff:.8e}")
assert max_diff < 1e-5, "精度誤差超出容忍閾值！"
print("✓ 精度校驗完全通過！")

# 3. 發動 1,500 次極限混沌循環整合壓測
print("\n" * 1 + "=" * 60)
print(">>> [Phase 2] 發動 1,500 次端到端極限混沌測試 (方向 B 驗收)")
total_rounds = 1500
failures = 0
start_time = time.perf_counter()

for round_idx in range(total_rounds):
    # 混沌注入：每 20 輪隨機引入尺度干擾與極端浮點值
    if round_idx % 20 == 0:
        chaos_x = (np.random.randn(dim) * 1e3).astype(np.float32)
    else:
        chaos_x = np.random.randn(dim).astype(np.float32)

    try:
        out = rust_rmsnorm(chaos_x, w, eps)
        if np.isnan(out).any() or np.isinf(out).any():
            failures += 1
    except Exception:
        failures += 1

elapsed = time.perf_counter() - start_time
avg_latency_us = (elapsed / total_rounds) * 1e6

print(f"測試輪次: {total_rounds} 輪 | 崩潰與溢出次數: {failures}")
print(f"平均算子調度延遲: {avg_latency_us:.2f} 微秒 (us)")
print(f"吞吐效能: {total_rounds / elapsed:.1f} ops/sec")

if failures == 0:
    print("✓ 1,500 輪極限混沌整合壓測：【零異常通過】！")
print("=" * 60)