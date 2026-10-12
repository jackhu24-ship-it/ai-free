import ctypes
import os
import time
import numpy as np

dll_path = r"C:\cargo_target\release\phantom_core.dll"
phantom = ctypes.CDLL(dll_path)

phantom.phantom_attention_head_f32.argtypes = [
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.c_size_t,
    ctypes.c_size_t,
    ctypes.POINTER(ctypes.c_float)
]
phantom.phantom_attention_head_f32.restype = ctypes.c_int

def run_autoregressive_bench():
    head_dim = 128
    num_heads = 32
    max_seq_len = 256
    
    print("=" * 65)
    print(">>> [Phase 3] 啟動 ARIA-TITAN 自回歸推理解碼與 Attention 微內核壓測")
    print(f"規格配置: Head Dim = {head_dim} | Heads = {num_heads} | Max Context = {max_seq_len}")
    print("=" * 65)
    
    # 初始化 KV-Cache 預分配記憶體
    k_cache = np.zeros((max_seq_len, head_dim), dtype=np.float32)
    v_cache = np.zeros((max_seq_len, head_dim), dtype=np.float32)
    
    start_time = time.perf_counter()
    total_tokens = 100
    
    for t in range(total_tokens):
        # 1. 產生當前步的 Q, K, V
        q = np.random.randn(head_dim).astype(np.float32)
        k_new = np.random.randn(head_dim).astype(np.float32)
        v_new = np.random.randn(head_dim).astype(np.float32)
        
        # 2. 寫入 KV-Cache
        k_cache[t] = k_new
        v_cache[t] = v_new
        
        # 3. 調用 Rust Attention 算子
        out = np.empty(head_dim, dtype=np.float32)
        
        ptr_q = q.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        ptr_k = k_cache.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        ptr_v = v_cache.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        ptr_out = out.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        
        ret = phantom.phantom_attention_head_f32(
            ptr_q, ptr_k, ptr_v, head_dim, t + 1, ptr_out
        )
        assert ret == 0, f"Attention 算子在 Step {t} 失敗"
        
    elapsed = time.perf_counter() - start_time
    avg_per_token_us = (elapsed / total_tokens) * 1e6
    
    print(f"✓ {total_tokens} 步自回歸推理解碼完成 | 總耗時: {elapsed * 1000:.2f} ms")
    print(f"✓ 每 Token 解碼純延遲: {avg_per_token_us:.2f} us")
    print(f"✓ 解碼吞吐效能: {total_tokens / elapsed:.1f} Tokens/sec")
    print("=" * 65)

run_autoregressive_bench()
