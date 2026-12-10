"""
Unit Test for OllamaToRustBridge (PHANToM Grid PG-MOD-26 / §3.4.52)
Tests Pydantic validation between Ollama raw output and strict Rust JSON contract.
"""

import pytest

from src.engine.ollama_to_rust_contract import OllamaToRustBridge


def test_ollama_to_rust_contract_valid():
    valid_raw = """
    {
        "action": "INFER_TENSOR",
        "confidence_score": 0.95,
        "bounding_box": [0.1, 0.2, 0.3, 0.4],
        "tensor_weights": [1.0, 2.0, 3.0]
    }
    """
    res = OllamaToRustBridge.translate_and_validate(valid_raw)
    assert "INFER_TENSOR" in res
    assert "0.95" in res


def test_ollama_to_rust_contract_invalid_json():
    invalid_json = "NOT_A_JSON"
    with pytest.raises(ValueError, match="not valid JSON"):
        OllamaToRustBridge.translate_and_validate(invalid_json)


def test_ollama_to_rust_contract_validation_error():
    # confidence_score out of range > 1.0
    invalid_schema = """
    {
        "action": "INFER_TENSOR",
        "confidence_score": 1.5,
        "tensor_weights": [1.0]
    }
    """
    with pytest.raises(ValueError, match="Contract schema validation failed"):
        OllamaToRustBridge.translate_and_validate(invalid_schema)
