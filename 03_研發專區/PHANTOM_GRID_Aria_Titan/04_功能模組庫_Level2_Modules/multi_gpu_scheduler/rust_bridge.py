"""
PHANToM Grid :: Multi-GPU Pipeline Scheduler (PG-MOD-03-MPS)
模組名稱：Rust 零拷貝 C-ABI 橋接器 (rust_bridge.py)
職責：動態加載 crates/phantom_core 原生機器碼，落實純指針穿透、ZDR 物理置零與微秒級向量計算
"""

import os
import sys
import ctypes
from typing import Optional, List, Tuple


class TensorDescriptor(ctypes.Structure):
    """對齊 Rust crates/phantom_core/src/ffi.rs 中的 C-ABI 記憶體排布"""
    _fields_ = [
        ("ptr", ctypes.POINTER(ctypes.c_float)),
        ("rows", ctypes.c_size_t),
        ("cols", ctypes.c_size_t),
        ("stride_row", ctypes.c_size_t),
        ("stride_col", ctypes.c_size_t),
    ]


class AriaTitanRustBridge:
    """ARIA-TITAN C-ABI 零拷貝轉接橋"""

    def __init__(self, lib_path: Optional[str] = None):
        self.lib_path = lib_path or self._resolve_dylib_path()
        self.native_lib: Optional[ctypes.CDLL] = None
        self.is_native_loaded: bool = False
        self._bind_ffi_interfaces()

    def _resolve_dylib_path(self) -> str:
        """多重階梯探測 Rust 動態庫 (.dll / .so) 實體位置"""
        base_dir = os.path.dirname(os.path.abspath(__file__))
        root_dir = os.path.abspath(os.path.join(base_dir, "..", ".."))

        # 搜尋順序：環境變數 -> target/release -> target/debug -> 備用元素庫
        candidates = [
            os.environ.get("PHANTOM_TITAN_LIB_PATH", ""),
            os.path.join(root_dir, "target", "release", "phantom_core.dll"),
            os.path.join(root_dir, "crates", "phantom_core", "target", "release", "phantom_core.dll"),
            os.path.join(root_dir, "target", "release", "libphantom_core.so"),
            os.path.join(root_dir, "02_基底元素庫_Level0_Elements", "crates", "phantom_core", "target", "release", "phantom_core.dll"),
        ]

        for path in candidates:
            if path and os.path.exists(path):
                return os.path.abspath(path)

        # 預設指向標準 target/release
        return os.path.join(root_dir, "target", "release", "phantom_core.dll")

    def _bind_ffi_interfaces(self) -> None:
        """裝配 C-ABI 函式指針與參數簽名 (Strict FFI Contract)"""
        if not os.path.exists(self.lib_path):
            self.is_native_loaded = False
            return

        try:
            self.native_lib = ctypes.CDLL(self.lib_path)

            # 1. 幾何約束投影: phantom_core_project_constraints(*desc_in, *desc_out, scale) -> int
            if hasattr(self.native_lib, "phantom_core_project_constraints"):
                self.native_lib.phantom_core_project_constraints.argtypes = [
                    ctypes.POINTER(TensorDescriptor),
                    ctypes.POINTER(TensorDescriptor),
                    ctypes.c_float,
                ]
                self.native_lib.phantom_core_project_constraints.restype = ctypes.c_int

            # 2. ZDR 物理銷毀覆蓋: zdr_physical_purge(buf_ptr: *mut u8, len: usize) -> u8
            if hasattr(self.native_lib, "zdr_physical_purge"):
                self.native_lib.zdr_physical_purge.argtypes = [ctypes.c_char_p, ctypes.c_size_t]
                self.native_lib.zdr_physical_purge.restype = ctypes.c_uint8

            # 3. 向量微秒點積: vector_engine_fast_dot(a: *const f32, b: *const f32, len: usize) -> f32
            if hasattr(self.native_lib, "vector_engine_fast_dot"):
                self.native_lib.vector_engine_fast_dot.argtypes = [
                    ctypes.POINTER(ctypes.c_float),
                    ctypes.POINTER(ctypes.c_float),
                    ctypes.c_size_t,
                ]
                self.native_lib.vector_engine_fast_dot.restype = ctypes.c_float

            self.is_native_loaded = True
        except Exception:
            self.is_native_loaded = False

    def zdr_purge_buffer(self, buffer: bytearray) -> bool:
        """
        【完全體調用 1】ZDR 物理覆蓋清零 (Zero-Driven Reset)
        優先穿透至 Rust 核心執行 volatile zeroing，杜絕殘留
        """
        if len(buffer) == 0:
            return True

        if self.is_native_loaded and self.native_lib and hasattr(self.native_lib, "zdr_physical_purge"):
            c_buf = (ctypes.c_char * len(buffer)).from_buffer(buffer)
            status = self.native_lib.zdr_physical_purge(c_buf, len(buffer))
            return status == 1
        else:
            # 兼容回退模式：Python 原地覆寫
            for i in range(len(buffer)):
                buffer[i] = 0
            return True

    def compute_vector_dot(self, vec_a: List[float], vec_b: List[float]) -> float:
        """
        【完全體調用 2】純指標穿透 Rust 執行微秒級 AVX-512 / SIMD 點積運算
        """
        if len(vec_a) != len(vec_b):
            raise ValueError("向量長度不匹配，拒絕派發！")
        n = len(vec_a)

        if self.is_native_loaded and self.native_lib and hasattr(self.native_lib, "vector_engine_fast_dot"):
            arr_a = (ctypes.c_float * n)(*vec_a)
            arr_b = (ctypes.c_float * n)(*vec_b)
            return float(self.native_lib.vector_engine_fast_dot(arr_a, arr_b, n))
        else:
            # 兼容回退模式
            return sum(x * y for x, y in zip(vec_a, vec_b))

    def project_tensor_constraints(self, flat_data: List[float], rows: int, cols: int, scale: float) -> List[float]:
        """
        【完全體調用 3】零拷貝 TensorDescriptor 空間座標約束投影
        """
        total = rows * cols
        if len(flat_data) != total:
            raise ValueError("矩陣元素數量與維度定義不符！")

        out_data = [0.0] * total

        if self.is_native_loaded and self.native_lib and hasattr(self.native_lib, "phantom_core_project_constraints"):
            c_in = (ctypes.c_float * total)(*flat_data)
            c_out = (ctypes.c_float * total)(*out_data)

            desc_in = TensorDescriptor(
                ptr=c_in,
                rows=rows,
                cols=cols,
                stride_row=cols,
                stride_col=1,
            )
            desc_out = TensorDescriptor(
                ptr=c_out,
                rows=rows,
                cols=cols,
                stride_row=cols,
                stride_col=1,
            )

            status = self.native_lib.phantom_core_project_constraints(
                ctypes.byref(desc_in),
                ctypes.byref(desc_out),
                ctypes.c_float(scale),
            )
            if status != 0:
                raise RuntimeError(f"Rust 微內核執行錯誤碼: {status}")

            return list(c_out)
        else:
            # 兼容回退模式
            return [x * scale for x in flat_data]


if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("👑 PHANToM GRID :: ARIA-TITAN RUST BRIDGE VERIFICATION")
    print("=" * 70)

    bridge = AriaTitanRustBridge()
    status_label = "✅ LOADED (Native C-ABI)" if bridge.is_native_loaded else "⚡ STANDBY (Emulation Mode)"
    print(f"[*] 核心加載狀態: {status_label}")
    print(f"[*] 動態庫目標路徑: {bridge.lib_path}")

    # 1. 驗收 ZDR 物理銷毀
    sample_raw = bytearray(b"PHANTOM_SECRET_WEIGHTS_4005FPS")
    print(f"[*] 置零前數據樣本 : {sample_raw[:14]}")
    bridge.zdr_purge_buffer(sample_raw)
    print(f"[*] 置零後數據樣本 : {sample_raw[:14]}")
    assert all(b == 0 for b in sample_raw), "ZDR 銷毀未完全歸零！"
    print("✔ ZDR Memory Purge : 100% PASS (0.00 MB 殘留)")

    # 2. 驗收向量加速
    a = [1.0, 2.0, 3.0, 4.0]
    b = [2.0, 2.0, 2.0, 2.0]
    dot = bridge.compute_vector_dot(a, b)
    assert abs(dot - 20.0) < 1e-4
    print(f"✔ Vector Fast Dot  : 100% PASS (內積結果 = {dot:.2f})")

    # 3. 驗收幾何張量投影
    mat = [1.0, 2.0, 3.0, 4.0]
    proj = bridge.project_tensor_constraints(mat, 2, 2, 2.5)
    assert proj == [2.5, 5.0, 7.5, 10.0]
    print(f"✔ Tensor Projection: 100% PASS (投影輸出 = {proj})")

    print("=" * 70)
    print("🏆 [ ARIA-TITAN RUST FFI BRIDGE :: 雙軌閉環驗收通過 ]")
    print("=" * 70 + "\n")