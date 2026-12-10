# -- coding: utf-8 --
"""
PHANToM Grid :: knowledge_ingestion_pipeline Atomic Closure Verification
Verifies AI-slop blocking, 1.35x short-text damping, and 2-Pass ZDR (0.00 MB residual).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.engine.provenance_ingress_hook import inspect_knowledge_chunk


def test_knowledge_ingress_closure() -> None:
    # Gate 1: Authentic human technical prose (high semantic curvature) passes
    buf1 = bytearray(b"AUTHENTIC_HUMAN_ENGINEERING_NOTES_PAYLOAD" * 4)
    r1 = inspect_knowledge_chunk(
        text_tokens_len=256,
        semantic_curvature=2.1,
        raw_ai_prob=0.22,
        staging_buf=buf1,
    )
    assert r1["verdict"] == "PASS_TO_VECTOR_INDEX"
    assert r1["is_ai_generated"] is False
    assert r1["zdr_residual_mb"] == 0.0
    assert all(b == 0x00 for b in buf1)

    # Gate 2: Low-curvature AI slop is blocked before vector indexing
    buf2 = bytearray(b"GENERIC_AI_SLOP_FILLER_TEXT_PAYLOAD" * 4)
    r2 = inspect_knowledge_chunk(
        text_tokens_len=300,
        semantic_curvature=0.4,
        raw_ai_prob=0.88,
        staging_buf=buf2,
    )
    assert r2["verdict"] == "BLOCK_AI_SLOP"
    assert r2["is_ai_generated"] is True
    assert r2["zdr_residual_mb"] == 0.0
    assert all(b == 0x00 for b in buf2)

    # Gate 3: Short text (<128 tokens) receives 1.35x rigid damping to prevent false positive
    buf3 = bytearray(b"SHORT_CONCISE_HUMAN_SPEC_NOTE" * 4)
    r3 = inspect_knowledge_chunk(
        text_tokens_len=48,
        semantic_curvature=1.8,
        raw_ai_prob=0.72,
        staging_buf=buf3,
    )
    assert r3["damping_applied"] is True
    assert r3["calibrated_prob"] < 0.65
    assert r3["verdict"] == "PASS_TO_VECTOR_INDEX"
    assert all(b == 0x00 for b in buf3)
    assert len(r3["zdr_sha3_512_receipt"]) == 128

    print("[ALL 3 GATES PASSED] knowledge_ingestion_pipeline SEALED (0.00 MB ZDR).")


if __name__ == "__main__":
    test_knowledge_ingress_closure()
