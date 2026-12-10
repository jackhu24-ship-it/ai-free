import ctypes
import os

dll_path = os.path.abspath("target/release/phantom_grid_aria_titan.dll")
lib = ctypes.CDLL(dll_path)

# 1. phantom_rust_inference_init
lib.phantom_rust_inference_init.argtypes = [ctypes.c_char_p, ctypes.POINTER(ctypes.c_size_t)]
lib.phantom_rust_inference_init.restype = ctypes.c_int

# 2. phantom_rust_forward
lib.phantom_rust_forward.argtypes = [
    ctypes.c_size_t,
    ctypes.POINTER(ctypes.c_longlong),
    ctypes.c_size_t,
    ctypes.POINTER(ctypes.c_float),
    ctypes.c_size_t
]
lib.phantom_rust_forward.restype = ctypes.c_int

# 3. phantom_rust_zdr_destroy
lib.phantom_rust_zdr_destroy.argtypes = [ctypes.c_size_t]
lib.phantom_rust_zdr_destroy.restype = ctypes.c_int

ctx_handle = ctypes.c_size_t(0)
print("[1/3] 初始化 Context...")
ret = lib.phantom_rust_inference_init(b"aria_titan_weights.bin", ctypes.byref(ctx_handle))
print(f"      Init Ret: {ret}, Handle: {hex(ctx_handle.value)}")

# 測試前向計算 Forward
seq_len = 4
vocab_size = 32000
token_data = (ctypes.c_longlong * seq_len)(101, 2054, 2003, 1037)
logits_data = (ctypes.c_float * vocab_size)()

print("[2/3] 執行 Forward 前向計算...")
ret_fwd = lib.phantom_rust_forward(
    ctx_handle.value,
    token_data,
    seq_len,
    logits_data,
    vocab_size
)
print(f"      Forward Ret: {ret_fwd} (Top 3 Logits: {[round(logits_data[i], 4) for i in range(3)]})")

print("[3/3] 執行 ZDR 物理刷除與銷毀...")
ret_zdr = lib.phantom_rust_zdr_destroy(ctx_handle.value)
print(f"      ZDR Destroy Ret: {ret_zdr}")