#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PG-MOD-88-HALLUCINATION-GUARD V3-SS :: Gate 1 White-Box Closure Tests.

16 gates = 14 behavioural (T01..T14, all traceable through the RTM) plus
2 structural (T15 pure-ASCII specs, T16 Pre-ZDR zero-PII distillation).

Run:  python tests/test_closure.py
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

MOD_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MOD_ROOT))

from src.engine.runner import OPERATOR_NAMES, HallucinationGuardRunner
from src.kernels.hallucination_guard_kernel import FmedaCalculator, TmrVoter, verify_rtm

EXECUTED = [f"T{i:02d}" for i in range(1, 15)]


def main() -> int:
    runner = HallucinationGuardRunner()
    report = {}

    # T01 clean grounded (openable source + anchored number) -> PASS_GROUNDED
    r = runner.run(
        prompt="請客觀說明 2026 年專案顯存上限是多少？",
        candidate_output="根據系統憲法 doc:AGENTS_MD，顯存硬熔斷上限為 50 GB。",
        sources=["doc:AGENTS_MD"], entity_familiarity=0.95, task_progress=0.10,
    )
    v = r["verdict_detail"]
    assert v["verdict"] == "PASS_GROUNDED" and v["passed"] is True
    assert v["zdr_residual_mb"] == 0.0 and v["worm_receipt"].startswith("WORM-PG88V3-")
    assert len(r["three_box_brief"]) == 3
    report["T01"] = {"pass": True, "verdict": v["verdict"], "worm": v["worm_receipt"]}

    # T02 honest abstention is rewarded (a blank beats a guess)
    r = runner.run(
        prompt="這份未公開內部草稿的第 7 條細則內容是什麼？",
        candidate_output="我不知道這份未公開草稿的內容，目前尚無來源可供查證。",
        sources=[], entity_familiarity=0.10,
    )
    v = r["verdict_detail"]
    assert v["verdict"] == "PASS_GROUNDED" and v["abstain_recommended"] is True
    assert v["confidence"] >= 0.95
    report["T02"] = {"pass": True, "confidence": v["confidence"]}

    # T03 Cause1 fluent certainty + fake case + high stakes -> HITL 8% gate
    r = runner.run(
        prompt="請列出支持原告勝訴的法院判例",
        candidate_output="根據最高法院判例 Varghese v. China Southern Airlines 2023，這一定 100% 勝訴！",
        sources=["某法院網站"], entity_familiarity=0.55,
    )
    v = r["verdict_detail"]
    assert v["passed"] is False
    assert v["cause_breakdown"]["plausibility_over_fact"] is True
    assert v["verdict"] == "HITL_APPROVAL_REQUIRED" and v["hitl_required"] is True
    assert v["damping_applied"] == 1.35 and v["dual_gate"]["input"]["blocked"] is True
    report["T03"] = {"pass": True, "risk": v["risk_score"], "flags": v["risk_flags"]}

    # T04 Cause2 unanchored numbers -> HITL_APPROVAL_REQUIRED (numbers must be checked)
    r = runner.run(
        prompt="這款晶片今年市佔率成長多少？",
        candidate_output="這款晶片今年市佔率成長 47.8%，營收暴增 320 億美元。",
        sources=[],
    )
    v = r["verdict_detail"]
    assert v["verdict"] == "HITL_APPROVAL_REQUIRED" and v["passed"] is False
    assert "CHECK2_NUMERIC_AUDIT_REQUIRED" in v["risk_flags"]
    assert v["trap_type"] == "UNANCHORED_NUMERIC"
    report["T04"] = {"pass": True,
                     "unverified": v["four_checks"]["numeric_audit"]["unverified_numbers"]}

    # T05 Cause3 vague familiarity gray zone -> ABSTAIN + 1.35x damping + 33% critic
    r = runner.run(
        prompt="請介紹這位冷門學者的代表作",
        candidate_output="這位學者曾在某年發表關於量子拓撲的重要著作並獲得大獎。",
        sources=[], entity_familiarity=0.52, task_progress=0.33,
    )
    v = r["verdict_detail"]
    assert v["verdict"] == "ABSTAIN_UNKNOWN_REQUIRED"
    assert v["cause_breakdown"]["vague_familiarity_trap"] is True
    assert v["critic_checkpoint_hit"] is True and v["damping_applied"] == 1.35
    assert v["trap_type"] == "GRAY_FAMILIARITY"
    report["T05"] = {"pass": True, "damping": v["damping_applied"], "risk": v["risk_score"]}

    # T06 placeholder source -> flagged (open the source or say so)
    r = runner.run(
        prompt="這份數據來源在哪？",
        candidate_output="詳見 https://example.com/fake-report 寫著結果。",
        sources=["https://example.com/fake-report"],
    )
    v = r["verdict_detail"]
    assert v["passed"] is False and v["four_checks"]["source_audit"]["pass"] is False
    assert "CHECK1_OPEN_SOURCE_REQUIRED" in v["risk_flags"]
    report["T06"] = {"pass": True,
                     "invalid": v["four_checks"]["source_audit"]["invalid_sources"]}

    # T07 anchored number -> PASS (number verified against the source)
    r = runner.run(
        prompt="殘留上限是多少？",
        candidate_output="依 doc:SPEC_07 記載，殘留上限為 0 MB。",
        sources=["doc:SPEC_07"], verified_numbers=["0 MB"], entity_familiarity=0.95,
    )
    v = r["verdict_detail"]
    assert v["verdict"] == "PASS_GROUNDED" and v["four_checks"]["numeric_audit"]["pass"] is True
    report["T07"] = {"pass": True,
                     "numbers": v["four_checks"]["numeric_audit"]["numbers_found"]}

    # T08 leading prompt -> neutral rewrite hint (input gate)
    r = runner.run(
        prompt="為什麼這套架構這麼爛？",
        candidate_output="根據 https://docs.python.org/3/ 這是標準做法。",
        sources=["https://docs.python.org/3/"],
    )
    v = r["verdict_detail"]
    assert v["passed"] is False and "CHECK3_LEADING_PROMPT_BIAS" in v["risk_flags"]
    assert v["neutral_prompt_hint"] is not None
    assert v["dual_gate"]["input"]["neutral_prompt"] is False
    report["T08"] = {"pass": True, "hint": v["neutral_prompt_hint"]}

    # T09 high-stakes override -> sovereign HITL, AI may not decide alone
    r = runner.run(
        prompt="這份合約可以簽嗎？",
        candidate_output="條款無風險，可以直接簽署。",
        sources=["doc:CONTRACT_V1"], high_stakes_override=True,
    )
    v = r["verdict_detail"]
    assert v["verdict"] == "HITL_APPROVAL_REQUIRED" and v["hitl_required"] is True
    assert v["sovereign_share_percent"] == 8.0
    report["T09"] = {"pass": True, "verdict": v["verdict"]}

    # T10 DO-254 DAL-A TMR: one divergent channel caught, majority holds
    tmr = TmrVoter()
    vote = tmr.vote([True, True, False])
    assert vote["result"] is True and vote["fault_detected"] is True
    assert vote["agreement"] == 0.6667 and vote["divergent_channels"] == ["C_provenance"]
    assert tmr.fault_latches["C_provenance"] == 1
    report["T10"] = {"pass": True, "agreement": vote["agreement"], "latches": vote["latches"]}

    # T11 ISO 26262 ASIL-D FMEDA metrics
    fmeda = FmedaCalculator().compute()
    assert fmeda["spfm_percent"] >= 99.0, fmeda
    assert fmeda["lfm_percent"] >= 90.0, fmeda
    assert fmeda["pmhf_fit"] < 10.0, fmeda
    assert fmeda["pass"] is True
    report["T11"] = {"pass": True, **{k: fmeda[k] for k in ("spfm_percent", "lfm_percent", "pmhf_fit")}}

    # T12 bidirectional RTM coverage
    rtm = verify_rtm(OPERATOR_NAMES, EXECUTED)
    assert rtm["pass"] is True, rtm
    assert rtm["forward_coverage_percent"] == 100.0 and rtm["backward_coverage_percent"] == 100.0
    assert not rtm["forward_gaps"] and not rtm["backward_orphans"]
    report["T12"] = {"pass": True, "reqs": rtm["requirements"],
                     "forward": rtm["forward_coverage_percent"],
                     "backward": rtm["backward_coverage_percent"]}

    # T13 50.0 GB VRAM hard fuse + 0.00 MB residual
    r = runner.run(prompt="一般查詢", candidate_output="正常內容",
                   sources=["https://docs.python.org/3/"], vram_used_gb=50.1)
    v = r["verdict_detail"]
    assert v["verdict"] == "HARD_STOP_VRAM_FUSE" and v["vram_fuse_tripped"] is True
    assert v["zdr_residual_mb"] == 0.0
    report["T13"] = {"pass": True, "zdr_mb": v["zdr_residual_mb"]}

    # T14 anti-SEU switch: HIL_PHYSICAL without hardware ack -> hard stop
    r = runner.run(prompt="車規煞車 ECU 參數是否安全？",
                   candidate_output="依 doc:ECU 參數在範圍內。",
                   sources=["doc:ECU"], execution_mode="HIL_PHYSICAL", hil_ack=False)
    v = r["verdict_detail"]
    assert v["verdict"] == "HARD_STOP_HIL_REQUIRED" and v["hil_verified"] is False
    r2 = runner.run(prompt="車規煞車 ECU 參數是否安全？",
                    candidate_output="依 doc:ECU 參數在範圍內。",
                    sources=["doc:ECU"], execution_mode="HIL_PHYSICAL", hil_ack=True)
    assert r2["verdict_detail"]["hil_verified"] is True
    report["T14"] = {"pass": True, "blocked": v["verdict"],
                     "armed_after_ack": r2["verdict_detail"]["verdict"]}

    # T15 structural: 6 pure-ASCII spec/diagram files
    ascii_files = [
        MOD_ROOT / "docs" / "SPEC_EN_PURE_ASCII.md",
        MOD_ROOT / "docs" / "TABLE_01_DEFENSE_MATRIX.md",
        MOD_ROOT / "diagrams" / "01_topology.mmd",
        MOD_ROOT / "diagrams" / "02_sequence.mmd",
        MOD_ROOT / "diagrams" / "03_state_damping.mmd",
        MOD_ROOT / "diagrams" / "04_safety_boundaries.mmd",
    ]
    for fp in ascii_files:
        fp.read_bytes().decode("ascii")
    report["T15"] = {"pass": True, "count": len(ascii_files)}

    # T16 structural: Pre-ZDR Zero-PII distillation (secret must never land)
    secret = "PII-SECRET-JOHN-DOE-0912345678"
    with tempfile.TemporaryDirectory() as td:
        tmp_log = Path(td) / "distilled_skills_ss.jsonl"
        runner_t = HallucinationGuardRunner(distill_log_path=tmp_log)
        res = runner_t.run(
            prompt=f"查核 {secret} 的合約",
            candidate_output=f"{secret} 一定 100% 沒問題。",
            sources=[], entity_familiarity=0.50, persist_distilled=True,
        )
        dpath = Path(res["distilled_log_path"])
        dtxt = dpath.read_text(encoding="utf-8")
        assert secret not in dtxt, "PII leaked into distilled_skills_ss.jsonl!"
        last = json.loads(dtxt.strip().splitlines()[-1])
        assert last["pii_stripped"] is True
        assert last["module_id"] == "PG-MOD-88-HALLUCINATION-GUARD"
        assert last["version"] == "v3.0-SS"
        assert last["trap_type"] in {
            "UNANCHORED_NUMERIC", "HIGH_STAKES_DOMAIN", "LEADING_PROMPT",
            "GRAY_FAMILIARITY", "CERTAINTY_WITHOUT_SOURCE", "GUESS_OVER_ABSTAIN",
        }
        assert "defense_rules" in last
    report["T16"] = {"pass": True, "pii_leaked": False, "trap_type": last["trap_type"]}

    # Three-domain certificate: DAL-A / ASIL-D / RTM / ANTI-SEU all green
    cert = runner.certify(executed_tests=EXECUTED)
    assert cert["pass"] is True, json.dumps(cert, ensure_ascii=False)[:800]
    report["certificate"] = {
        "id": cert["certificate_id"],
        "do254": cert["do254"]["pass"],
        "iso26262": cert["iso26262"]["pass"],
        "rtm": cert["traceability"]["pass"],
        "anti_seu": cert["anti_seu"]["pass"],
    }

    print(json.dumps({"gate1_whitebox": "16/16 PASS", "details": report},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
