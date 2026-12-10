import pytest
import os
import sys

_ROOT = os.path.dirname(os.path.abspath(__file__))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from aria_inference import PhantomInferenceEngine

@pytest.fixture
def engine():
    eng = PhantomInferenceEngine()
    weights_path = os.path.abspath("aria_titan_weights.bin")
    if os.path.exists(weights_path):
        eng.load_model(weights_path)
    yield eng
    eng.close()
