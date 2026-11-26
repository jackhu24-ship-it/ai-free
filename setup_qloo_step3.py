# -*- coding: utf-8 -*-
"""
PHANToM GRID // Qloo CultuRa Agent :: Step 3 Atomic Closure Test Harness Deployer
Ratified by: COMMANDER JACK HU x SEC XIAOMI
Dual Sapper Squad: SAPPER XIAO-AN x SAPPER XIAO-FENG
Standard: 100% Pure ASCII English, 4-Gate Closure Enforcement, Zero Syntax Errors.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent
TARGET_FILE = ROOT / "01_賽事專區" / "202610_Qloo_Agentic_AI_Hackathon" / "02_SourceCode" / "test_qloo_agent.py"

TEST_CLOSURE_CONTENT = '''# -*- coding: utf-8 -*-
"""
PHANToM GRID // PG-MOD-QLOO-CULTURA :: Step 3 Atomic Closure Unit Tests
Test Target: main.py & qloo_client.py
Ratified by: Commander Jack Hu x Sec Xiaomi
4-Gate Security Enforcement:
  Gate 1: Latency Boundary Verification (< 120ms SLA)
  Gate 2: Noise Damping & Confidence Thresholding (>= 0.65)
  Gate 3: Hard-Trip Boundary Guard (Schema Validation > 512 chars)
  Gate 4: Zero Data Residue (ZDR) Memory Scrubbing (0.000000 MB)
"""

import sys
import pytest
from pathlib import Path

# Ensure 02_SourceCode is in module path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from main import CultuRaAgentRunner, CulturalQueryPayload

@pytest.fixture
def agent():
    return CultuRaAgentRunner()

def test_gate1_latency_boundary(agent):
    """Gate 1: Verify execution terminates well within sub-120ms budget."""
    payload = CulturalQueryPayload(
        user_intent="Cyberpunk Cinema and Electronic Synthwave",
        categories=["movies"],
        confidence_threshold=0.65
    )
    res = agent.run_pipeline(payload)
    assert res["status"] == "SUCCESS"
    assert res["latency_ms"] < 120.0, f"Latency breached SLA: {res['latency_ms']}ms"

def test_gate2_damping_filter_threshold(agent):
    """Gate 2: Verify all returned entities meet or exceed the damping floor."""
    floor = 0.80
    payload = CulturalQueryPayload(
        user_intent="High-End Minimalist Aesthetics",
        categories=["movies", "dining", "fashion"],
        confidence_threshold=floor
    )
    res = agent.run_pipeline(payload)
    affinities = res["taste_nexus"]["affinities"]
    assert len(affinities) > 0, "No affinity vectors produced"
    for item in affinities:
        assert item["affinity"] >= floor, f"Low confidence leak: {item}"

def test_gate3_hard_trip_ingress_boundary(agent):
    """Gate 3: Verify payload exceeding 512 chars triggers immediate ASIL-D rejection."""
    oversized_intent = "A" * 513
    with pytest.raises(Exception):
        agent._phase1_ingress(CulturalQueryPayload(user_intent=oversized_intent))

def test_gate4_zero_data_residue_memory_scrub(agent):
    """Gate 4: Verify 2-Pass cryptographic scrub leaves exactly 0.000000 MB residual footprint."""
    payload = CulturalQueryPayload(
        user_intent="Private Sensitive Taste Vector",
        categories=["fashion"],
        confidence_threshold=0.70
    )
    res = agent.run_pipeline(payload)
    assert res["zdr_residual_mb"] == 0.000000
    assert "PG-RECEIPT-QLOO-" in res["receipt_id"]

if __name__ == "__main__":
    import pytest
    print("=" * 80)
    print("PHANToM GRID // RUNNING 4-GATE ATOMIC CLOSURE VERIFICATION")
    print("=" * 80)
    sys.exit(pytest.main(["-v", __file__]))
'''

def main():
    print("=" * 80)
    print("PHANToM GRID // DEPLOYING STEP 3 ATOMIC CLOSURE TEST HARNESS")
    print("Ratified by: COMMANDER JACK HU x SEC XIAOMI")
    print("=" * 80)

    TARGET_FILE.parent.mkdir(parents=True, exist_ok=True)
    TARGET_FILE.write_text(TEST_CLOSURE_CONTENT, encoding="utf-8")
    print(f"[+] Atomic Closure Test Harness Deployed: {TARGET_FILE.relative_to(ROOT)}")
    print("=" * 80)

if __name__ == "__main__":
    main()