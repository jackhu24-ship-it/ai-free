import ctypes
import os

dll_path = os.path.abspath("target/release/phantom_grid_aria_titan.dll")
lib = ctypes.CDLL(dll_path)

lib.phantom_rust_inference_init.argtypes = [ctypes.c_char_p, ctypes.POINTER(ctypes.c_size_t)]
lib.phantom_rust_inference_init.restype = ctypes.c_int

lib.phantom_rust_rmsnorm.argtypes = [
    ctypes.c_size_t,
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.c_size_t,
    ctypes.c_float
]
lib.phantom_rust_rmsnorm.restype = ctypes.c_int

lib.phantom_rust_rope.argtypes = [
    ctypes.c_size_t,
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_size_t if False else ctypes.c_size_t),
    ctypes.c_size_t,
    ctypes.c_float
]
# Correct rope argtypes
lib.phantom_rust_rope.argtypes = [
    ctypes.c_size_t,
    ctypes.POINTER(ctypes.c_float),
    ctypes.c_size_t,
    ctypes.c_size_t,
    ctypes.c_float
]
lib.phantom_rust_rope.restype = ctypes.c_int

lib.phantom_rust_matmul.argtypes = [
    ctypes.c_size_t,
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.POINTER(ctypes.c_float),
    ctypes.c_size_t,
    ctypes.c_size_t,
    ctypes.c_size_t
]
lib.phantom_rust_matmul.restype = ctypes.c_int

lib.phantom_rust_attention.argtypes = [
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
lib.phantom_rust_attention.restype = ctypes.c_int

lib.phantom_rust_zdr_destroy.argtypes = [ctypes.c_size_t]
lib.phantom_rust_zdr_destroy.restype = ctypes.c_int

ctx_handle = ctypes.c_size_t(0)
lib.phantom_rust_inference_init(b"aria_titan_weights.bin", ctypes.byref(ctx_handle))

print("=== 驗證 1: RMSNorm 算子 ===")
dim = 4
in_arr = (ctypes.c_float * dim)(1.0, 2.0, 3.0, 4.0)
w_arr = (ctypes.c_float * dim)(1.0, 1.0, 1.0, 1.0)
out_arr = (ctypes.c_float * dim)()
ret_rms = lib.phantom_rust_rmsnorm(ctx_handle.value, in_arr, w_arr, out_arr, dim, 1e-5)
print(f"RMSNorm 回傳: {ret_rms}, 輸出數值: {[round(out_arr[i], 4) for i in range(dim)]}")
assert ret_rms == 0

print("\n=== 驗證 2: RoPE 旋轉位置算子 ===")
vec_arr = (ctypes.c_float * dim)(1.0, 1.0, 0.0, 0.0)
ret_rope = lib.phantom_rust_rope(ctx_handle.value, vec_arr, dim, 1, 10000.0)
print(f"RoPE 回傳: {ret_rope}, 旋轉後向量: {[round(vec_arr[i], 4) for i in range(dim)]}")
assert ret_rope == 0

print("\n=== 驗證 3: MatMul 矩陣乘法算子 (phantom_rust_matmul) ===")
# A: 2x3, B: 3x2 -> Out: 2x2
# A = [[1, 2, 3], [4, 5, 6]]
# B = [[7, 8], [9, 1], [2, 3]]
# Out = [[1*7+2*9+3*2, 1*8+2*1+3*3], [4*7+5*9+6*2, 4*8+5*1+6*3]] = [[31, 19], [85, 55]]
a_mat = (ctypes.c_float * 6)(1.0, 2.0, 3.0, 4.0, 5.0, 6.0)
b_mat = (ctypes.c_float * 6)(7.0, 8.0, 9.0, 1.0, 2.0, 3.0)
out_mat = (ctypes.c_float * 4)()
ret_mm = lib.phantom_rust_matmul(ctx_handle.value, a_mat, b_mat, out_mat, 2, 3, 2)
res_mm = [round(out_mat[i], 2) for i in range(4)]
print(f"MatMul 回傳: {ret_mm}, 輸出矩陣 (2x2): {res_mm}")
assert ret_mm == 0
assert res_mm == [31.0, 19.0, 85.0, 55.0], f"MatMul 數值計算有誤: {res_mm}"

print("\n=== 驗證 4: Scaled Dot-Product Attention 算子 (phantom_rust_attention) ===")
h_dim = 4
q_attn = (ctypes.c_float * 4)(1.0, 0.0, 1.0, 0.0)
k_attn = (ctypes.c_float * 8)(1.0, 0.0, 1.0, 0.0, 0.0, 1.0, 0.0, 1.0)
v_attn = (ctypes.c_float * 8)(10.0, 20.0, 30.0, 40.0, 5.0, 6.0, 7.0, 8.0)
out_attn = (ctypes.c_float * 4)()
ret_attn = lib.phantom_rust_attention(ctx_handle.value, q_attn, k_attn, v_attn, out_attn, 1, 2, h_dim, 0.5)
res_attn = [round(out_attn[i], 4) for i in range(4)]
print(f"Attention 回傳: {ret_attn}, 輸出向量 (1x4): {res_attn}")
assert ret_attn == 0
assert all(not (x != x) for x in res_attn), "Attention 出現 NaN"

lib.phantom_rust_zdr_destroy(ctx_handle.value)
print("\n[OK] 算子驗證成功，記憶體安全釋放！")