"""
Unit Test for RustFFITensorBridge (PHANToM Grid PG-MOD-FFI-TENSOR)
Verifies Python ctypes to Rust FFI zero-copy pointer extraction and 2-Pass ZDR lifecycle.
"""

import json

import pytest

from src.engine.ffi_tensor_bridge import RustFFITensorBridge


def test_ffi_tensor_round_trip():
    bridge = RustFFITensorBridge()
    payload = json.dumps(
        {
            "action": "INFER_TENSOR",
            "confidence_score": 0.99,
            "bounding_box": [0.1, 0.2, 0.3, 0.4],
            "tensor_weights": [10.5, -2.5, 3.14],
        }
    )
    res = bridge.process_and_extract_tensor(payload)
    assert abs(res["confidence_score"] - 0.99) < 1e-6
    assert len(res["bounding_box"]) == 4
    assert res["tensor_weights"] == [10.5, -2.5, 3.14]
    assert res["weights_raw_ptr"] != 0

    # Test release and ZDR purge
    bridge.release_payload(res["payload_handle"])


def test_ffi_tensor_invalid_json():
    bridge = RustFFITensorBridge()
    with pytest.raises(ValueError, match="parsing failed"):
        bridge.process_and_extract_tensor("INVALID_JSON")
