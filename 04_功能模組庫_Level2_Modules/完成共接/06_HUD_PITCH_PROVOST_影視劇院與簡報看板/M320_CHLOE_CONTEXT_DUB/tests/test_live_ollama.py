"""Live integration test against local Ollama (qwen2.5:3b + nomic-embed-text).

Runs real context-locked translation, real back-translation, and real embedding cosine similarity
through M320SSContextEngine + run_plus(), then verifies 3-Pass ZDR wipe.
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src", "engine"))
sys.path.insert(0, os.path.join(HERE, "..", "src"))

from m320_ss_runner import M320SSContextEngine, PersistentContextMemory  # noqa: E402
from m320_ss_plus import OllamaClient, ShadowCritic, run_plus, cosine  # noqa: E402

CHAT_MODEL = os.environ.get("M320_CHAT_MODEL", "qwen2.5:3b")
EMBED_MODEL = os.environ.get("M320_EMBED_MODEL", "nomic-embed-text")


def main() -> int:
    client = OllamaClient(model=CHAT_MODEL, embed_model=EMBED_MODEL, timeout=90.0)

    # 1. Verify embedding separation on known pairs
    a = "We should postpone this discussion until next week."
    sim_para = cosine(client.embed(a), client.embed("Let us delay this talk to next week."))
    sim_bad = cosine(client.embed(a), client.embed("We should put this on the wooden furniture next week."))
    sim_unrel = cosine(client.embed(a), client.embed("The orange cat slept on the warm windowsill."))
    print(f"[embed] paraphrase={sim_para:.4f} mistranslation={sim_bad:.4f} unrelated={sim_unrel:.4f}")
    assert sim_para > sim_bad > sim_unrel, "Embedding model failed semantic ordering check"

    # 2. Live end-to-end translation + Shadow Critic through M320SSContextEngine
    tmp = tempfile.mkdtemp(prefix="m320_live_")
    eng = M320SSContextEngine(
        memory=PersistentContextMemory(os.path.join(tmp, "graph.json")),
        work_dir=os.path.join(tmp, "work"),
        official_ascii_only=False,
        translator=client.make_translator(target_lang="Traditional Chinese"),
    )
    ranks = {"Daughter_10yo": 1, "Father_40yo": 5}
    glossary = {"ASIL-D": "ASIL-D"}
    payload = [
        {"start_ms": 0, "end_ms": 2500, "speaker": "Daughter_10yo", "listener": "Father_40yo",
         "text": "Good morning Dad, did the ASIL-D telemetry check pass?"},
        {"start_ms": 2500, "end_ms": 5000, "speaker": "Father_40yo", "listener": "Daughter_10yo",
         "text": "Yes, everything looks clean. Grab your jacket, let's go."},
        {"start_ms": 5000, "end_ms": 8000, "speaker": "Daughter_10yo", "listener": "Father_40yo",
         "text": "Oh great, another flat tire right before the race!",
         "acoustic_f0_hz": 285.0, "visual_distance_m": 2.8},
    ]
    critic = ShadowCritic(client.back_translate, client.embed, threshold=0.82)
    rep = run_plus(
        eng,
        payload,
        audit_dir=os.path.join(tmp, "audit"),
        out_dir=os.path.join(tmp, "out"),
        ranks=ranks,
        glossary=glossary,
        critic=critic,
    )

    print("=== LIVE TRANSLATION & SHADOW CRITIC REPORT ===")
    print("SRT:\n" + rep["srt"])
    print("Gate ratio:", rep["gate_ratio"], "Reasons:", rep["reasons"])
    print("ZDR:", json.dumps(rep["zdr"]))
    assert rep["zdr"]["status"] == "ZDR_VERIFIED" and rep["zdr"]["residual_bytes"] == 0
    assert 2 in rep["gated_ids"], "Sarcasm line (seg 2) should be flagged for human gate"
    print("LIVE OLLAMA INTEGRATION PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
