"""RDQ 4-Quadrant Requirement Exploration Spec Gate (Spec-First Phase 1 Upgrade).

Distilled & upgraded from AI Agent Basics EP07 (Requirement Discovery Quadrants):
  - Q1 (Known-Knowns):   Explicit requirements stated by Commander -> Confirm & lock.
  - Q2 (Known-Unknowns): Explicit open uncertainties -> Bounded <=4 architecture options.
  - Q3 (Unknown-Knowns): Tacit domain defaults taken for granted -> Excavate explicitly.
  - Q4 (Unknown-Unknowns): Blind-spot risks -> Domain-specific PHANToM Grid risk banks.

Upgrades over classroom RDQ:
  1. Replaces teacher-only question bank with 6 Sovereign Industrial Domain Banks:
     KERNEL_ASIL_D, CAD_HARNESS, CINEMA_MEDIA, PPT_PITCH, CLOUD_PRIVACY, GENERAL_SW.
  2. Enforces anti-fatigue hard bounds: max 3 rounds, max 4 questions/round.
  3. Outputs a deterministic One-Page Spec Card + SHA-256 baseline hash before coding.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any, Dict, List, Sequence

MAX_ROUNDS = 3
MAX_QUESTIONS_PER_ROUND = 4

SOVEREIGN_DOMAIN_BANKS: Dict[str, Dict[str, List[str]]] = {
    "KERNEL_ASIL_D": {
        "q3_tacit": [
            "Is the <=1.85us SRAM latency budget required on the hot path?",
            "Must the 50GB VRAM hard fuse (E-STOP) trip fail-closed?",
            "Are zero third-party dependencies required for the boot/verification runner?",
        ],
        "q4_risks": [
            "3-Pass DoD ZDR (0xAA->0x55->0x00) physical wipe verified at 0.00 MB residual?",
            "Sandbox path-traversal block enforced against host OS writes?",
            "WORM SHA-256 receipt sealed on both PASS and fail-closed abort?",
        ],
    },
    "CAD_HARNESS": {
        "q3_tacit": [
            "Which project code / connector catalog (e.g. 911976 / HMA series) governs pinouts?",
            "Are anonymous block aliases and wire-color typo maps locked in schema_mapping.json?",
        ],
        "q4_risks": [
            "O-ring ground multi-wire convergence and terminal boundary clearance checked?",
            "4-Layer Industrial BOM cost & part-number traceability synced to Excel/JSON?",
        ],
    },
    "CINEMA_MEDIA": {
        "q3_tacit": [
            "Is output target 1440P/1080P 60FPS with -14 LUFS loudness lock?",
            "Are character anchor sheets and spatial layout tables frozen before batch render?",
        ],
        "q4_risks": [
            "Every AI model audited for the 3-Question License Gate (region, commercial, disclosure)?",
            "Shot duration capped <=12s with 6fps hand/flicker check and blind script read?",
        ],
    },
    "PPT_PITCH": {
        "q3_tacit": [
            "Enforce 80% Title Safe, heading >=40pt, body >=18pt, and WCAG >=4.5:1 contrast?",
            "Are animated slides capped at 2-4 high-value process/physics slides?",
        ],
        "q4_risks": [
            "CJK table font charset/pitchFamily hints stripped (zero PowerPoint tofu boxes)?",
            "Total pitch pacing clamped <=225s with >=15s Q&A buffer?",
        ],
    },
    "CLOUD_PRIVACY": {
        "q3_tacit": [
            "Must raw PII/sensitive files stay strictly inside private/ (Zero-Contact Blind Review)?",
            "Is Taiwan PII (ID, mobile, landline, email) + custom roster scrubbed locally first?",
        ],
        "q4_risks": [
            "Prompt-injection defense: does deterministic Python compute PASS/BLOCK from binary answers?",
            "Daily API token/cost ceiling and offline local Ollama fallback configured?",
        ],
    },
    "GENERAL_SW": {
        "q3_tacit": [
            "What is the exact target OS / Python runtime and offline execution requirement?",
            "Which existing PHANToM module should absorb this (no duplicate twin folders)?",
        ],
        "q4_risks": [
            "What is the fail-closed rollback plan if external network/API is unavailable?",
            "Are Gate 1 (unit closure) and Gate 2 (chaos/batch) acceptance criteria defined?",
        ],
    },
}

_DOMAIN_KEYWORDS: Dict[str, Sequence[str]] = {
    "KERNEL_ASIL_D": ("rust", "kernel", "sram", "vram", "asil", "zdr", "cuda", "triton"),
    "CAD_HARNESS": ("cad", "autocad", "dxf", "harness", "connector", "wire", "911976", "bom"),
    "CINEMA_MEDIA": ("video", "film", "cinema", "lufs", "tts", "voice", "shot", "mp4", "motion"),
    "PPT_PITCH": ("ppt", "pptx", "slide", "deck", "pitch", "wcag", "morph"),
    "CLOUD_PRIVACY": ("privacy", "pii", "blind", "review", "colab", "deid", "secret", "audit"),
}


def detect_domains(brief: str) -> List[str]:
    """Detect relevant PHANToM Grid domains from a raw project brief."""
    low = brief.lower()
    hits = [dom for dom, kws in _DOMAIN_KEYWORDS.items() if any(k in low for k in kws)]
    return hits or ["GENERAL_SW"]


def generate_rdq_interview_round(
    brief: str,
    round_num: int = 1,
    stated_knowns: Sequence[str] = (),
    stated_unknowns: Sequence[str] = (),
    domains: Sequence[str] = (),
) -> Dict[str, Any]:
    """Build one bounded RDQ exploration round (max 3 rounds, max 4 questions/round)."""
    if not (1 <= round_num <= MAX_ROUNDS):
        raise ValueError(f"round_num must be in 1..{MAX_ROUNDS}, got {round_num}")
    active_domains = [d for d in domains if d in SOVEREIGN_DOMAIN_BANKS] or detect_domains(brief)

    q3_pool: List[str] = []
    q4_pool: List[str] = []
    for dom in active_domains:
        q3_pool.extend(SOVEREIGN_DOMAIN_BANKS[dom]["q3_tacit"])
        q4_pool.extend(SOVEREIGN_DOMAIN_BANKS[dom]["q4_risks"])

    # Pick up to MAX_QUESTIONS_PER_ROUND balanced across Q2/Q3/Q4
    questions: List[Dict[str, str]] = []
    for u in stated_unknowns:
        if len(questions) < MAX_QUESTIONS_PER_ROUND:
            questions.append({"quadrant": "Q2_CLARIFY", "question": str(u)})
    for q in q3_pool:
        if len(questions) < MAX_QUESTIONS_PER_ROUND and len(questions) < 2 + len(stated_unknowns):
            questions.append({"quadrant": "Q3_EXCAVATE", "question": q})
    for r in q4_pool:
        if len(questions) < MAX_QUESTIONS_PER_ROUND:
            questions.append({"quadrant": "Q4_RISK_PROBE", "question": r})

    return {
        "round": round_num,
        "max_rounds": MAX_ROUNDS,
        "domains": active_domains,
        "q1_confirmed": list(stated_knowns) or [brief.strip()],
        "questions": questions[:MAX_QUESTIONS_PER_ROUND],
    }


def compile_spec_card(
    project_name: str,
    confirmed: Sequence[str],
    assumptions: Sequence[str],
    adopted: Sequence[str],
    excluded: Sequence[str],
    acceptance_criteria: Sequence[str],
    rounds_completed: int = 1,
) -> Dict[str, Any]:
    """Compile a frozen One-Page Spec Card with WORM SHA-256 baseline hash."""
    if not confirmed or not acceptance_criteria:
        raise ValueError("Spec Card requires non-empty confirmed items and acceptance_criteria")
    if not (1 <= rounds_completed <= MAX_ROUNDS):
        raise ValueError(f"rounds_completed must be in 1..{MAX_ROUNDS}")
    card = {
        "project_name": project_name.strip(),
        "rounds_completed": rounds_completed,
        "q1_confirmed": list(confirmed),
        "q2_q3_assumptions": list(assumptions),
        "q4_adopted_safeguards": list(adopted),
        "explicitly_excluded": list(excluded),
        "acceptance_criteria": list(acceptance_criteria),
    }
    card["spec_sha256"] = hashlib.sha256(
        json.dumps(card, sort_keys=True).encode("utf-8")
    ).hexdigest()
    return card
