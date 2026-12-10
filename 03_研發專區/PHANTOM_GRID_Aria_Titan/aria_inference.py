# -*- coding: utf-8 -*-
"""
PHANTOM GRID :: ARIA TITAN (Python ctypes Native FFI Wrapper)
模組: aria_inference.py
所屬單位: 第三辦公室 (落地模組工廠／無限 Token 苦工製造廠)
職責:
  1. 對接 Rust 原生動態庫 phantom_grid_aria_titan.dll (ASIL-D 零內存洩漏、ZDR 物理銷毀)
  2. 支援 RMSNorm、RoPE、MatMul (矩陣乘法) 與 Scaled Dot-Product Attention 核心算子
  3. 提供高頻自回歸 Token 生成與張量推論接口
"""

import ctypes
import os
import time
import math
import random
from typing import List, Optional, Tuple, Dict, Any

class PhantomInferenceEngine:
    def __init__(self, dll_path: Optional[str] = None):
        if dll_path is None:
            # 依序搜尋可能之 DLL 路徑
            base_dir = os.path.dirname(os.path.abspath(__file__))
            candidates = [
                r"C:\260728-code\03_研發專區\PHANTOM_GRID_Aria_Titan\target\release\phantom_grid_aria_titan.dll",
                os.path.join(base_dir, "target", "release", "phantom_grid_aria_titan_v2.dll"),
                os.path.join(base_dir, "target", "release", "phantom_grid_aria_titan.dll"),
                os.path.join(base_dir, "target", "debug", "phantom_grid_aria_titan.dll"),
                os.path.join(base_dir, "phantom_grid_aria_titan.dll"),
                os.path.abspath("target/release/phantom_grid_aria_titan.dll")
            ]
            found_path = None
            for p in candidates:
                if os.path.exists(p):
                    found_path = p
                    break
            if not found_path:
                raise FileNotFoundError(f"找不到動態連結庫 phantom_grid_aria_titan.dll，候選路徑: {candidates}")
            self.dll_path = found_path
        else:
            self.dll_path = os.path.abspath(dll_path)
            if not os.path.exists(self.dll_path):
                raise FileNotFoundError(f"找不到動態連結庫: {self.dll_path}")

        self._lib = ctypes.CDLL(self.dll_path)
        self._setup_ffi_signatures()
        self.ctx_handle = ctypes.c_size_t(0)
        self.vocab_size = 32000
        self.context_window = 4096
        self.hidden_dim = 128

    def _setup_ffi_signatures(self):
        # 1. phantom_rust_inference_init
        self._lib.phantom_rust_inference_init.argtypes = [
            ctypes.c_char_p,
            ctypes.POINTER(ctypes.c_size_t)
        ]
        self._lib.phantom_rust_inference_init.restype = ctypes.c_int

        # 2. phantom_rust_rmsnorm
        self._lib.phantom_rust_rmsnorm.argtypes = [
            ctypes.c_size_t,
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_size_t,
            ctypes.c_float
        ]
        self._lib.phantom_rust_rmsnorm.restype = ctypes.c_int

        # 3. phantom_rust_rope
        self._lib.phantom_rust_rope.argtypes = [
            ctypes.c_size_t,
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_size_t,
            ctypes.c_size_t,
            ctypes.c_float
        ]
        self._lib.phantom_rust_rope.restype = ctypes.c_int

        # 4. phantom_rust_matmul (M x K * K x N -> M x N)
        self._lib.phantom_rust_matmul.argtypes = [
            ctypes.c_size_t,
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_size_t,
            ctypes.c_size_t,
            ctypes.c_size_t
        ]
        self._lib.phantom_rust_matmul.restype = ctypes.c_int

        # 5. phantom_rust_attention
        self._lib.phantom_rust_attention.argtypes = [
            ctypes.c_size_t,
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_size_t,
            ctypes.c_size_t,
            ctypes.c_size_t,
            ctypes.c_float
        ]
        self._lib.phantom_rust_attention.restype = ctypes.c_int

        # 6. phantom_rust_forward
        self._lib.phantom_rust_forward.argtypes = [
            ctypes.c_size_t,
            ctypes.POINTER(ctypes.c_longlong),
            ctypes.c_size_t,
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_size_t
        ]
        self._lib.phantom_rust_forward.restype = ctypes.c_int

        # 7. phantom_rust_zdr_destroy
        self._lib.phantom_rust_zdr_destroy.argtypes = [ctypes.c_size_t]
        self._lib.phantom_rust_zdr_destroy.restype = ctypes.c_int

        # 8. phantom_rust_sentry_inspect
        self._lib.phantom_rust_sentry_inspect.argtypes = [
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_size_t,
            ctypes.c_size_t
        ]
        self._lib.phantom_rust_sentry_inspect.restype = ctypes.c_int

        # 9. phantom_rust_zdr_physical_wipe
        self._lib.phantom_rust_zdr_physical_wipe.argtypes = [
            ctypes.POINTER(ctypes.c_uint8),
            ctypes.c_size_t
        ]
        self._lib.phantom_rust_zdr_physical_wipe.restype = ctypes.c_int

    def load_model(self, model_path: str = "aria_titan_weights.bin"):
        path_str = os.path.abspath(model_path) if os.path.exists(model_path) else model_path
        ret = self._lib.phantom_rust_inference_init(
            path_str.encode("utf-8"),
            ctypes.byref(self.ctx_handle)
        )
        if ret != 0 or self.ctx_handle.value == 0:
            raise RuntimeError(f"模型初始化失敗，錯誤碼: {ret}")
        print(f"[Engine] 核心就緒，Handle: {hex(self.ctx_handle.value)}")

    def matmul(self, a: List[float], b: List[float], m: int, k: int, n: int) -> List[float]:
        if self.ctx_handle.value == 0:
            raise RuntimeError("推論引擎尚未初始化")
        if len(a) != m * k or len(b) != k * n:
            raise ValueError(f"矩陣維度不符: len(a)={len(a)} vs {m*k}, len(b)={len(b)} vs {k*n}")

        c_a = (ctypes.c_float * (m * k))(*a)
        c_b = (ctypes.c_float * (k * n))(*b)
        c_out = (ctypes.c_float * (m * n))()

        ret = self._lib.phantom_rust_matmul(
            self.ctx_handle.value,
            c_a, c_b, c_out,
            m, k, n
        )
        if ret != 0:
            raise RuntimeError(f"MatMul 運算失敗，錯誤碼: {ret}")
        return list(c_out)

    def attention(
        self,
        q: List[float],
        k: List[float],
        v: List[float],
        seq_len: int,
        total_seq_len: int,
        hidden_dim: int,
        scale: float = 0.0
    ) -> List[float]:
        if self.ctx_handle.value == 0:
            raise RuntimeError("推論引擎尚未初始化")
        if len(q) != seq_len * hidden_dim or len(k) != total_seq_len * hidden_dim or len(v) != total_seq_len * hidden_dim:
            raise ValueError("Attention 張量維度不符")

        c_q = (ctypes.c_float * len(q))(*q)
        c_k = (ctypes.c_float * len(k))(*k)
        c_v = (ctypes.c_float * len(v))(*v)
        c_out = (ctypes.c_float * (seq_len * hidden_dim))()

        ret = self._lib.phantom_rust_attention(
            self.ctx_handle.value,
            c_q, c_k, c_v, c_out,
            seq_len, total_seq_len, hidden_dim,
            ctypes.c_float(scale)
        )
        if ret != 0:
            raise RuntimeError(f"Attention 運算失敗，錯誤碼: {ret}")
        return list(c_out)

    def rmsnorm(self, input_vec: List[float], weight_vec: Optional[List[float]] = None, eps: float = 1e-5) -> List[float]:
        if self.ctx_handle.value == 0:
            raise RuntimeError("推論引擎尚未初始化")
        dim = len(input_vec)
        c_in = (ctypes.c_float * dim)(*input_vec)
        c_out = (ctypes.c_float * dim)()
        c_w = None
        if weight_vec is not None:
            if len(weight_vec) != dim:
                raise ValueError("權重維度不符")
            c_w = (ctypes.c_float * dim)(*weight_vec)

        ret = self._lib.phantom_rust_rmsnorm(
            self.ctx_handle.value,
            c_in,
            c_w if c_w is not None else None,
            c_out,
            dim,
            ctypes.c_float(eps)
        )
        if ret != 0:
            raise RuntimeError(f"RMSNorm 運算失敗，錯誤碼: {ret}")
        return list(c_out)

    def rope(self, vec: List[float], pos: int, theta_base: float = 10000.0) -> List[float]:
        if self.ctx_handle.value == 0:
            raise RuntimeError("推論引擎尚未初始化")
        dim = len(vec)
        c_vec = (ctypes.c_float * dim)(*vec)
        ret = self._lib.phantom_rust_rope(
            self.ctx_handle.value,
            c_vec,
            dim,
            pos,
            ctypes.c_float(theta_base)
        )
        if ret != 0:
            raise RuntimeError(f"RoPE 運算失敗，錯誤碼: {ret}")
        return list(c_vec)

    def forward(self, token_ids: List[int]) -> List[float]:
        if self.ctx_handle.value == 0:
            raise RuntimeError("推論引擎尚未初始化或已銷毀")

        seq_len = len(token_ids)
        if seq_len == 0:
            raise ValueError("輸入序列長度不可為 0")
        if seq_len > self.context_window:
            raise ValueError(f"輸入序列長度 ({seq_len}) 超過限制 ({self.context_window})")

        c_tokens = (ctypes.c_longlong * seq_len)(*token_ids)
        c_logits = (ctypes.c_float * self.vocab_size)()

        ret = self._lib.phantom_rust_forward(
            self.ctx_handle.value,
            c_tokens,
            seq_len,
            c_logits,
            self.vocab_size
        )

        if ret != 0:
            raise RuntimeError(f"前向計算失敗，錯誤碼: {ret}")

        return list(c_logits)

    def sample_next_token(self, logits: List[float], temperature: float = 1.0) -> int:
        if temperature <= 0.0:
            return int(max(range(len(logits)), key=lambda i: logits[i]))

        top_k = 50
        indexed_logits = sorted(enumerate(logits), key=lambda x: x[1], reverse=True)[:top_k]

        max_val = indexed_logits[0][1]
        exp_vals = [math.exp((val - max_val) / temperature) for _, val in indexed_logits]
        sum_exp = sum(exp_vals)
        probs = [e / sum_exp for e in exp_vals]

        r = random.random()
        cumulative = 0.0
        for i, p in enumerate(probs):
            cumulative += p
            if r <= cumulative:
                return indexed_logits[i][0]
        return indexed_logits[-1][0]

    def generate(self, prompt_tokens: List[int], max_new_tokens: int = 16, temperature: float = 0.7) -> List[int]:
        current_tokens = list(prompt_tokens)
        start_time = time.perf_counter()
        for step in range(max_new_tokens):
            logits = self.forward(current_tokens)
            next_token = self.sample_next_token(logits, temperature=temperature)
            current_tokens.append(next_token)
        elapsed = time.perf_counter() - start_time

        tps = max_new_tokens / elapsed if elapsed > 0 else 0
        return current_tokens

    def sentry_inspect(self, buffer_ptr, length: int, max_safe_len: int = 0) -> int:
        """調用 Rust Sentry 哨兵快速檢測 NaN/Inf 與指針越界
        回傳碼: 0 正常, 1 NaN, 2 Inf, -1 空指針, -2 越界
        """
        c_ptr = ctypes.cast(buffer_ptr, ctypes.POINTER(ctypes.c_float))
        return self._lib.phantom_rust_sentry_inspect(c_ptr, length, max_safe_len)

    def zdr_physical_wipe(self, buffer_ptr, byte_len: int) -> int:
        """調用 Rust 核心 0xAA -> 0x55 -> 0x00 多輪覆寫歸零 (Zeroization)"""
        u8_ptr = ctypes.cast(buffer_ptr, ctypes.POINTER(ctypes.c_uint8))
        return self._lib.phantom_rust_zdr_physical_wipe(u8_ptr, byte_len)

    def close(self):
        if self.ctx_handle.value != 0:
            ret = self._lib.phantom_rust_zdr_destroy(self.ctx_handle.value)
            print(f"[Engine] ZDR 物理銷毀完成，釋放碼: {ret}")
            self.ctx_handle.value = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

if __name__ == "__main__":
    print("=== PHANTOM GRID :: ARIA-TITAN 端到端推論驗證 ===")
    with PhantomInferenceEngine() as engine:
        engine.load_model("aria_titan_weights.bin")

        prompt = [101, 2054, 2003, 1037]
        output_tokens = engine.generate(prompt, max_new_tokens=10, temperature=0.5)

        print(f"輸入序列: {prompt}")
        print(f"完整序列: {output_tokens}")
        print(f"新增 Token: {output_tokens[len(prompt):]}")

        # 驗證 MatMul 算子
        m, k, n = 2, 3, 2
        a = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0]
        b = [7.0, 8.0, 9.0, 1.0, 2.0, 3.0]
        c = engine.matmul(a, b, m, k, n)
        print(f"MatMul (2x3 * 3x2) 驗證結果: {c}")

        # 驗證 Attention 算子
        q = [1.0] * 128
        k_vec = [1.0] * 128
        v_vec = [2.0] * 128
        attn_out = engine.attention(q, k_vec, v_vec, seq_len=1, total_seq_len=1, hidden_dim=128)
        print(f"Attention (1x128) 驗證首4數值: {attn_out[:4]}")

    print("=== 測試結束，記憶體乾淨銷毀 ===")