"""Black-box acceptance: golden path + rank-inversion chaos, end to end."""
import os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src", "engine"))
from m320_runner import M320ChloeContextRunner  # noqa: E402

ranks = {"Captain": 5, "Engineer": 2, "Intern": 1}
glossary = {"ASIL-D": "ASIL-D"}
data = []
for i in range(100):
    data.append({"start_ms": i * 2500, "end_ms": i * 2500 + 2200,
                 "speaker": ["Captain", "Engineer", "Intern"][i % 3],
                 "listener": ["Engineer", "Intern", "Captain"][i % 3],
                 "text": "ASIL-D Rust kernel check complete."})
for i in (7, 31, 58, 77):  # chaos: junior->senior casual + double meaning
    data[i].update(speaker="Intern", listener="Captain", text="Nice one, boss? pun intended")

tmp = tempfile.mkdtemp()
r = M320ChloeContextRunner(os.path.join(tmp, "work"), official_ascii_only=True)
res = r.run(data, os.path.join(tmp, "audit"), ranks=ranks, glossary=glossary)

checks = {
    "all_segments_out": len(res["segments"]) == 100,
    "human_gate_le_8pct": len(res["gated_ids"]) <= 8,
    "chaos_flagged": set(res["gated_ids"]) <= {7, 31, 58, 77} and len(res["gated_ids"]) >= 1,
    "zdr_verified": res["zdr"]["status"] == "ZDR_VERIFIED" and res["zdr"]["residual_bytes"] == 0,
    "ascii_only": all(ord(c) < 128 for s in res["segments"] for c in s["translated_text"]),
}
for k, v in checks.items():
    print(("PASS " if v else "FAIL ") + k)
print(f"backend={res['backend']} gated={res['gated_ids']} receipt={res['zdr']['sha256'][:12]}")
ok = all(checks.values())
print("PRODUCTION READY (python-fallback backend; Triton path unverified on this host)" if ok else "NOT READY")
sys.exit(0 if ok else 1)
