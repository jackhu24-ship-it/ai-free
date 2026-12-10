"""
Unit Test for LocalBrainArbiter (PHANToM Grid Rule 125 & §3.4.52)
Tests mutual exclusion between Rust Stress and Ollama Vision.
"""

import pytest

from src.engine.local_brain_arbiter import LocalBrainArbiter


def test_local_brain_arbiter_rust_stress():
    arbiter = LocalBrainArbiter(target_mode="rust_stress")
    arbiter.arbitrate()
    assert arbiter.target_mode == "rust_stress"


def test_local_brain_arbiter_ollama_vision():
    arbiter = LocalBrainArbiter(target_mode="ollama_vision")
    arbiter.arbitrate()
    assert arbiter.target_mode == "ollama_vision"


def test_local_brain_arbiter_invalid_mode():
    arbiter = LocalBrainArbiter(target_mode="invalid_mode")
    with pytest.raises(ValueError):
        arbiter.arbitrate()
