import ctypes
import os
import time
import numpy as np

dll_path = r"C:\cargo_target\release\phantom_core.dll"
phantom = ctypes.CDLL(dll_path)

# 綁定 RMSNorm
phantom.phantom_rmsnorm_f32.argtypes = [
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.c_size_t,
    ctypes.c_float
]
phantom.phantom_rmsnorm_f32.restype = ctypes.c_int

# 綁定 RoPE
phantom.phantom_rope_f32.argtypes = [
    ctypes.POINTER(ctypes.c_float),
    ctypes.c_size_t,
    ctypes.c_size_t,
    ctypes.c_float
]
phantom.phantom_rope_f32.restype = ctypes.c_int

def run_e2e_pipeline():
    dim = 4096
    tokens = 100
    w = np.ones(dim, dtype=np.float32)
    eps = 1e-5
    
    print("[Pipeline] 啟動 PHANToM GRID Level 0 端到端管線...")
    start = time.perf_counter()
    
    for pos in range(tokens):
        # 1. 產生 Token 嵌入向量
        x = np.random.randn(dim).astype(np.float32)
        out = np.empty(dim, dtype=np.float32)
        
        # 2. RMSNorm 算子
        ptr_x = x.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        ptr_w = w.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        ptr_out = out.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        phantom.phantom_rmsnorm_f32(ptr_x, ptr_w, ptr_out, dim, ctypes.c_float(eps))
        
        # 3. RoPE 位置旋轉算子
        phantom.phantom_rope_f32(ptr_out, dim, pos, ctypes.c_float(10000.0))
        
    elapsed = time.perf_counter() - start
    print(f"✓ 端到端管線執行完畢: {tokens} Tokens 耗時 {elapsed * 1000:.2f} ms")
    print(f"✓ 每 Token 純內核平均耗時: {(elapsed / tokens) * 1e6:.2f} us")

run_e2e_pipeline()
