"""
test_closure.py
White-Box 5-Gate Acceptance Suite for PG-MOD-47-AUTO-SUBMISSION-MATRIX.
"""
import sys
import os
import time
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.kernels.submission_kernel import SubmissionCustomsKernel
from src.engine.submission_engine import SubmissionDispatchEngine
from src.runner import AutoSubmissionMatrixRunner

def test_gate_1_cjk_zero_leak():
    """Gate 1: Strict 0% CJK Leak enforcement."""
    kernel = SubmissionCustomsKernel()

    # Pure English compliant text
    clean_text = "PHANToM Grid is an autonomous multi-agent operating system for hardware-in-the-loop control."
    ok, matches = kernel.scan_cjk_leak(clean_text)
    assert ok is True
    assert len(matches) == 0

    # Text contaminated with Chinese characters
    dirty_text = "This is our awesome project 這是中文測試。"
    ok, matches = kernel.scan_cjk_leak(dirty_text)
    assert ok is False
    assert len(matches) > 0

    # Text contaminated with full-width punctuation
    punct_text = "English text with full-width colon：and comma，here."
    ok, matches = kernel.scan_cjk_leak(punct_text)
    assert ok is False

def test_gate_2_prize_money_zero_leak():
    """Gate 2: Strict 0% Prize Money Leak enforcement (Rule 203)."""
    kernel = SubmissionCustomsKernel()

    # Clean text
    clean_text = "We competed in the global developer hackathon."
    ok, matches = kernel.scan_prize_leak(clean_text)
    assert ok is True

    # Leaked prize money amounts
    for leak in ["Won $20,000 in grand prize!", "Competing for the 30K USD track", "Targeting the prize pool of 50000 dollars"]:
        ok, matches = kernel.scan_prize_leak(leak)
        assert ok is False, f"Failed to catch leak: {leak}"

def test_gate_3_secret_zero_leak():
    """Gate 3: Cloud API key & token sanitization."""
    kernel = SubmissionCustomsKernel()

    clean_text = "Using standard environment variables for authentication."
    ok, matches = kernel.scan_secret_leak(clean_text)
    assert ok is True

    # Leaked secrets
    for key in ["AIzaSyD-fakeKey1234567890abcdefghijklm", "ghp_1234567890abcdefghijklmnopqrstuvwxyz", "sk-1234567890abcdefghijklmnopqrstuvwxyz1234"]:
        ok, matches = kernel.scan_secret_leak(f"My token is {key}")
        assert ok is False, f"Failed to catch secret: {key}"

def test_gate_4_kernel_latency():
    """Gate 4: Customs scanner execution latency budget <= 1.85 us."""
    kernel = SubmissionCustomsKernel()
    sample = "Autonomous sovereign edge agent swarm with zero residual memory."
    iterations = 20000

    # Warmup
    for _ in range(1000):
        kernel.scan_cjk_leak(sample)

    t0 = time.perf_counter_ns()
    for _ in range(iterations):
        kernel.scan_cjk_leak(sample)
    t1 = time.perf_counter_ns()

    latency_us = ((t1 - t0) / iterations) / 1000.0
    print(f"\n[GATE 4] Customs Kernel Latency: {latency_us:.4f} us (Budget <= 1.85 us)")
    assert latency_us <= 1.85, f"Latency violation: {latency_us:.4f} us > 1.85 us"

def test_gate_5_zdr_cleansing():
    """Gate 5: 2-Pass ZDR memory destruction achieves exactly 0.00 MB residual."""
    kernel = SubmissionCustomsKernel()
    kernel.load_payload(b"\xFF" * 1024)
    residual_mb = kernel.zdr_zeroize()
    assert residual_mb == 0.00
    assert sum(kernel._scratch_buffer) == 0

def test_full_lifecycle_submission():
    """Verify complete end-to-end dispatch and WORM receipt generation."""
    runner = AutoSubmissionMatrixRunner()
    res = runner.execute_full_lifecycle()
    assert res["dispatch"]["devpost"]["http_code"] == 201
    assert res["dispatch"]["github"]["http_code"] == 200
    assert res["dispatch"]["live_probe"]["http_code"] == 200
    assert res["governance"]["status"] == "SEALED"
    assert res["governance"]["residual_mb"] == 0.00
