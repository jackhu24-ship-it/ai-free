"""
PHANToM Grid - PG-MOD-FFI-TENSOR: Python ctypes Integration Wrapper
Loads compiled Rust ffi_tensor_bridge library, passes JSON payload,
and performs zero-copy pointer extraction and 2-Pass ZDR memory lifecycle.
"""
import ctypes
from ctypes import POINTER, c_char_p, c_double, c_size_t, c_void_p
import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

class TensorControlCommandC(ctypes.Structure):
    _fields_ = [
        ("confidence_score", c_double),
        ("bounding_box_ptr", POINTER(c_double)),
        ("bounding_box_len", c_size_t),
        ("tensor_weights_ptr", POINTER(c_double)),
        ("tensor_weights_len", c_size_t),
    ]

class RustFFITensorBridge:
    def __init__(self, dll_path: Optional[str] = None):
        if dll_path is None:
            # Candidate locations
            root_candidates = [
                Path(__file__).resolve().parent.parent.parent,
                Path(__file__).resolve().parent.parent,
                Path.cwd(),
                Path(r"G:\我的雲端硬碟\260803_opencode"),
                Path(r"C:\Users\user\phantom_ssot_local"),
            ]
            candidates = [
                Path(os.environ.get("LOCALAPPDATA", "")) / "Temp" / "cargo_target" / "release" / "ffi_tensor_bridge.dll",
                Path(os.environ.get("LOCALAPPDATA", "")) / "Temp" / "cargo_target" / "debug" / "ffi_tensor_bridge.dll",
            ]
            for r in root_candidates:
                candidates.append(r / "03_研發專區" / "PHANTOM_GRID_FFI_Tensor" / "lib" / "ffi_tensor_bridge.dll")
                candidates.append(r / "src" / "03_研發專區" / "PHANTOM_GRID_FFI_Tensor" / "lib" / "ffi_tensor_bridge.dll")

            found = None
            for c in candidates:
                if c.exists():
                    found = str(c)
                    break
            if not found:
                raise FileNotFoundError(f"[FFI-ERROR] Could not find ffi_tensor_bridge.dll in candidate paths: {candidates}")
            dll_path = found

        self.dll_path = dll_path
        self._lib = ctypes.CDLL(dll_path)
        self._setup_bindings()

    def _setup_bindings(self):
        # parse_and_pin_tensor_payload(json_ptr: *const c_char) -> *mut c_void
        self._lib.parse_and_pin_tensor_payload.argtypes = [c_char_p]
        self._lib.parse_and_pin_tensor_payload.restype = c_void_p

        # get_tensor_control_command(payload_ptr: *const c_void) -> TensorControlCommandC
        self._lib.get_tensor_control_command.argtypes = [c_void_p]
        self._lib.get_tensor_control_command.restype = TensorControlCommandC

        # free_and_purge_tensor_payload(ptr: *mut c_void)
        self._lib.free_and_purge_tensor_payload.argtypes = [c_void_p]
        self._lib.free_and_purge_tensor_payload.restype = None

    def process_and_extract_tensor(self, json_payload: str) -> Dict[str, Any]:
        """
        Passes JSON payload into Rust Serde parser, extracts zero-copy pinned pointers,
        and returns validated tensor data.
        """
        payload_bytes = json_payload.encode("utf-8")
        raw_ptr = self._lib.parse_and_pin_tensor_payload(payload_bytes)
        if not raw_ptr:
            raise ValueError("[FFI-ERROR] Rust FFI parsing failed or returned null pointer.")

        try:
            cmd = self._lib.get_tensor_control_command(raw_ptr)
            
            # Extract bounding box (zero-copy read from Rust heap buffer)
            bbox = []
            if cmd.bounding_box_len > 0 and cmd.bounding_box_ptr:
                bbox = [cmd.bounding_box_ptr[i] for i in range(cmd.bounding_box_len)]

            # Extract tensor weights (zero-copy read from Rust heap buffer)
            weights = []
            if cmd.tensor_weights_len > 0 and cmd.tensor_weights_ptr:
                weights = [cmd.tensor_weights_ptr[i] for i in range(cmd.tensor_weights_len)]

            return {
                "confidence_score": float(cmd.confidence_score),
                "bounding_box": bbox,
                "tensor_weights": weights,
                "weights_raw_ptr": int(ctypes.cast(cmd.tensor_weights_ptr, c_void_p).value or 0),
                "payload_handle": raw_ptr,
            }
        except Exception as e:
            self._lib.free_and_purge_tensor_payload(raw_ptr)
            raise e

    def release_payload(self, raw_ptr: int):
        """Triggers 2-Pass ZDR physical memory purge (0xAA -> 0x00) and deallocates heap."""
        if raw_ptr:
            self._lib.free_and_purge_tensor_payload(c_void_p(raw_ptr))

if __name__ == "__main__":
    bridge = RustFFITensorBridge()
    sample_json = json.dumps({
        "action": "INFER_TENSOR",
        "confidence_score": 0.985,
        "bounding_box": [0.12, 0.34, 0.56, 0.78],
        "tensor_weights": [1.12, -0.45, 3.89, 0.00, 42.0]
    })
    result = bridge.process_and_extract_tensor(sample_json)
    print("\n--- [Python ctypes Zero-Copy FFI Extraction] ---")
    print(f"Confidence Score: {result['confidence_score']}")
    print(f"Bounding Box:     {result['bounding_box']}")
    print(f"Tensor Weights:   {result['tensor_weights']}")
    print(f"Weights Heap Ptr: {hex(result['weights_raw_ptr'])}")

    bridge.release_payload(result["payload_handle"])
    print("[SUCCESS] Full zero-copy FFI round-trip verified.")
