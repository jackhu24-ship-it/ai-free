"""
PHANToM Grid - Test Suite: Ollama to Rust Zero-Copy FFI Integration
Module: PG-MOD-26 / PG-MOD-FFI-TENSOR
Compliance: ASIL-D / 64-Byte Alignment / 2-Pass ZDR (0.00MB)
"""

import json
import os
import sys

# Ensure repository root is on sys.path (Pitfall 03 Armor)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

from src.engine.ffi_tensor_bridge import RustFFITensorBridge
from src.engine.ollama_to_rust_contract import OllamaToRustBridge
from src.engine.three_brain_procedure_router import ThreeBrainProcedureRouter


def test_pydantic_to_rust_ffi_roundtrip():
    # 1. 模擬 Ollama 視覺推論輸出的未經校驗 JSON
    simulated_raw = json.dumps(
        {
            "action": "INFER_TENSOR",
            "confidence_score": 0.992,
            "bounding_box": [0.05, 0.15, 0.85, 0.95],
            "tensor_weights": [10.5, -2.3, 0.0, 7.85, 42.195],
        }
    )

    # 2. 透過 Pydantic v2 強型別轉譯
    validated_json = OllamaToRustBridge.translate_and_validate(simulated_raw)
    assert validated_json is not None
    assert "INFER_TENSOR" in validated_json

    # 3. 注入 Rust FFI 零拷貝解析器
    bridge = RustFFITensorBridge()
    extracted = bridge.process_and_extract_tensor(validated_json)

    # 4. 斷言數值與指針
    assert abs(extracted["confidence_score"] - 0.992) < 1e-5
    assert len(extracted["bounding_box"]) == 4
    assert len(extracted["tensor_weights"]) == 5
    assert extracted["weights_raw_ptr"] > 0
    assert extracted["tensor_weights"][0] == 10.5
    assert extracted["tensor_weights"][4] == 42.195

    # 5. 執行 2-Pass ZDR 清零
    bridge.release_payload(extracted["payload_handle"])


def test_three_brain_router_bridge_integration():
    router = ThreeBrainProcedureRouter()
    simulated_raw = json.dumps(
        {
            "action": "DAMPING_ADJUST",
            "confidence_score": 0.975,
            "bounding_box": [0.1, 0.2, 0.3, 0.4],
            "tensor_weights": [1.35, 1.35, 0.5, 0.0],
        }
    )

    result = router.bridge_ollama_to_rust_tensor(simulated_raw)
    assert result["status"] == "ZERO_COPY_BRIDGE_SUCCESS"
    assert result["confidence_score"] == 0.975
    assert result["weights_dimension"] == 4
    assert result["zdr_residual_mb"] == 0.00


def test_pydantic_invalid_schema_rejection():
    # 測試異常輸入：缺少 tensor_weights，必須被 Pydantic 硬攔截
    invalid_raw = json.dumps(
        {
            "action": "INFER_TENSOR",
            "confidence_score": 1.5,  # 違規：超標 (ge=0.0, le=1.0)
        }
    )
    with pytest.raises(ValueError):
        OllamaToRustBridge.translate_and_validate(invalid_raw)


if __name__ == "__main__":
    test_pydantic_to_rust_ffi_roundtrip()
    test_three_brain_router_bridge_integration()
    test_pydantic_invalid_schema_rejection()
    print("\n[ALL-GREEN] All 3 integration tests passed successfully!")
