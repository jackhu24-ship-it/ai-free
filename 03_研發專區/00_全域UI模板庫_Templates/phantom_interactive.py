import ctypes
import os
import time
import numpy as np

dll_path = r"C:\cargo_target\release\phantom_core.dll"
phantom = ctypes.CDLL(dll_path)

# 註冊 C-ABI 介面
phantom.phantom_rmsnorm_f32.argtypes = [ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float), ctypes.c_size_t, ctypes.c_float]
phantom.phantom_rmsnorm_f32.restype = ctypes.c_int

phantom.phantom_rope_f32.argtypes = [ctypes.POINTER(ctypes.c_float), ctypes.c_size_t, ctypes.c_size_t, ctypes.c_float]
phantom.phantom_rope_f32.restype = ctypes.c_int

phantom.phantom_attention_head_f32.argtypes = [ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float), ctypes.POINTER(ctypes.c_float), ctypes.c_size_t, ctypes.c_size_t, ctypes.POINTER(ctypes.c_float)]
phantom.phantom_attention_head_f32.restype = ctypes.c_int

class AriaTitanEngine:
    def __init__(self, dim=4096, head_dim=128, max_seq=512):
        self.dim = dim
        self.head_dim = head_dim
        self.max_seq = max_seq
        self.norm_weight = np.ones(dim, dtype=np.float32)
        self.k_cache = np.zeros((max_seq, head_dim), dtype=np.float32)
        self.v_cache = np.zeros((max_seq, head_dim), dtype=np.float32)
        self.seq_len = 0

    def step(self):
        t = self.seq_len
        # 1. 產生模擬輸入並執行 RMSNorm
        x = np.random.randn(self.dim).astype(np.float32)
        normed_x = np.empty(self.dim, dtype=np.float32)
        phantom.phantom_rmsnorm_f32(
            x.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            self.norm_weight.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            normed_x.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            self.dim,
            ctypes.c_float(1e-5)
        )

        # 2. 截取 Head 維度並進行 RoPE 位置旋轉
        head_vec = normed_x[:self.head_dim].copy()
        phantom.phantom_rope_f32(
            head_vec.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            self.head_dim,
            t,
            ctypes.c_float(10000.0)
        )

        # 3. 寫入動態 KV-Cache
        self.k_cache[t] = head_vec
        self.v_cache[t] = np.random.randn(self.head_dim).astype(np.float32)

        # 4. Multi-Head Attention 微內核計算
        attn_out = np.empty(self.head_dim, dtype=np.float32)
        phantom.phantom_attention_head_f32(
            head_vec.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            self.k_cache.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            self.v_cache.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            self.head_dim,
            t + 1,
            attn_out.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        )
        self.seq_len += 1
        return attn_out

print("=" * 65)
print("  ⚡ [PHANToM GRID :: ARIA-TITAN] 原生流式自回歸生成器已就位")
print("=" * 65)
engine = AriaTitanEngine()
tokens_to_gen = 50
print(">>> 開始即時串流解碼測試 (50 Tokens)...")
start = time.perf_counter()

for i in range(tokens_to_gen):
    out = engine.step()
    # 模擬流式 Token 輸出打印
    char_token = chr(65 + (i % 26))
    print(char_token, end="", flush=True)
    time.sleep(0.01)

total_time = time.perf_counter() - start
print(f"\n\n✓ 串流生成完畢: 50 Tokens | 實測微內核單步延遲: {(total_time / tokens_to_gen - 0.01) * 1e6:.2f} us")
print("=" * 65)
