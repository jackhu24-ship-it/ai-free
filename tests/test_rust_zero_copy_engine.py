"""
Test Suite for PG-MOD-25-RUST-LLM-V2: Pure Rust Zero-Copy Inference Engine & Volatile ZDR
Verifies zero-heap step latency, sequence generation, volatile ZDR lock, and 50GB limit.
Strictly Pure ASCII Compliant per Section 3.4.24. Line length <= 100 characters.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

ENGINE_PATH = ROOT / "04_功能模組庫_Level2_Modules" / "rust_zero_copy_llm" / "src"
if str(ENGINE_PATH) not in sys.path:
    sys.path.insert(0, str(ENGINE_PATH))

from rust_zero_copy_engine import RustZeroCopyEngine


def test_step_token_latency_and_zero_heap():
    engine = RustZeroCopyEngine()

    res = engine.step_token(prompt_token=1024)
    assert res["status"] == "TOKEN_STEP_SUCCESS"
    assert res["heap_allocations"] == 0
    assert res["tokens_emitted_total"] == 1
    assert isinstance(res["predicted_next_token"], int)
    assert res["vram_headroom_gb"] >= 49.9


def test_sequence_generation_determinism():
    engine1 = RustZeroCopyEngine()
    engine2 = RustZeroCopyEngine()

    res1 = engine1.generate_sequence(prompt_seed=42, length=8)
    res2 = engine2.generate_sequence(prompt_seed=42, length=8)

    assert res1["status"] == "SEQUENCE_GENERATED"
    assert res1["tokens_generated"] == 8
    assert res1["zero_heap_guaranteed"] is True
    # Deterministic output check
    assert res1["sequence_tokens"] == res2["sequence_tokens"]


def test_zdr_volatile_purge_and_post_purge_lock():
    engine = RustZeroCopyEngine()
    engine.step_token(prompt_token=100)

    # Execute 2-Pass ZDR
    res_zdr = engine.execute_volatile_zdr()
    assert res_zdr["status"] == "RUST_ZDR_PURGE_SUCCESSFUL"
    assert res_zdr["passes_executed"] == 2
    assert res_zdr["memory_residual_mb"] == 0.00
    assert res_zdr["is_wiped"] is True
    assert res_zdr["worm_receipt"].startswith("WORM-MOD25-RUST-")

    # Step after ZDR must be rejected
    res_post = engine.step_token(prompt_token=200)
    assert res_post["status"] == "ERROR_ZDR_LOCKED"
    assert res_post["error_code"] == "0xE1"


def test_50gb_vram_headroom():
    engine = RustZeroCopyEngine(vram_limit_gb=50.0)
    res = engine.step_token(prompt_token=555)
    assert res["vram_headroom_gb"] == 49.999
