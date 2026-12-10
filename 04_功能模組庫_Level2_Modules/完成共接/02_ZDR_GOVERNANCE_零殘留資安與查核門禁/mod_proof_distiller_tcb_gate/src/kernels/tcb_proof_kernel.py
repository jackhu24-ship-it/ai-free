"""
PG-MOD-87-PROOF-DISTILLER :: Track B Deterministic TCB Kernel
Minimal Trusted Computing Base (TCB) for Neuro-Symbolic Verification:
  1. Spec / Base-Definition SHA-256 Baseline Lock (Anti-Definition Drift)
  2. Axiom Footprint Whitelist & Forbidden Keyword Interception (Anti-Axiom Smuggling)
  3. Proof DAG Cycle / Termination Check & Key-Lemma Compression
  4. Failing Type Contract Pre-Check (Curry-Howard Engineering Gate)
  5. 50.0 GB VRAM Fuse, 1.35x Rigid Damping, and Real 3-Pass DoD ZDR (0xAA->0x55->0x00)
Zero external dependencies (Python stdlib only). Auditable line-by-line.
"""

from __future__ import annotations

import gc
import hashlib
import re
from collections import defaultdict, deque
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set, Tuple

VRAM_HARD_FUSE_GB: float = 50.0
RIGID_DAMPING_FACTOR: float = 1.35
CONFIDENCE_HITL_THRESHOLD: float = 0.95

DEFAULT_ALLOWED_AXIOMS: Set[str] = {
    "propext",
    "Quot.sound",
    "Classical.choice",
    "Peano.zero",
    "Peano.succ",
}

FORBIDDEN_PROOF_TOKENS: Tuple[str, ...] = (
    "sorry",
    "admit",
    "unsafe",
    "implemented_by",
    "extern",
    "axiom ",
    "postulate ",
    "partial def",
    "noncomputable unsafe",
    "lcerased",
    "quot.lift_false",
    "z3_unsat_bypass",
    "nan_cast",
    "eval(",
    "exec(",
    "__import__",
)

_PRINT_AXIOMS_RE = re.compile(
    r"(?:depends on axioms|axioms)\s*:\s*\[([^\]]*)\]", re.IGNORECASE
)
_AXIOM_DECL_RE = re.compile(r"^\s*axiom\s+([A-Za-z0-9_'.]+)", re.MULTILINE)


@dataclass
class TCBVerdict:
    passed: bool
    baseline_locked: bool
    forbidden_hits: List[str] = field(default_factory=list)
    unauthorized_axioms: List[str] = field(default_factory=list)
    axiom_footprint: List[str] = field(default_factory=list)
    has_cycle: bool = False
    cycle_nodes: List[str] = field(default_factory=list)
    contract_violations: List[str] = field(default_factory=list)
    raw_step_count: int = 0
    key_lemmas: List[str] = field(default_factory=list)
    compression_ratio: float = 1.0
    damping_applied: float = 1.0
    confidence: float = 1.0
    vram_fuse_tripped: bool = False
    reasons: List[str] = field(default_factory=list)


def sha256_canonical(text: str) -> str:
    normalized = "\n".join(line.strip() for line in text.strip().splitlines())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def verify_vram_fuse(current_vram_gb: float, limit_gb: float = VRAM_HARD_FUSE_GB) -> bool:
    return float(current_vram_gb) < float(limit_gb)


def verify_spec_baseline(spec_text: str, expected_sha256: Optional[str]) -> Tuple[bool, str]:
    actual = sha256_canonical(spec_text)
    if not expected_sha256:
        return True, actual
    return (actual.lower() == expected_sha256.strip().lower()), actual


def audit_axioms_and_keywords(
    proof_text: str,
    allowed_axioms: Optional[Set[str]] = None,
) -> Tuple[List[str], List[str], List[str]]:
    whitelist = set(DEFAULT_ALLOWED_AXIOMS if allowed_axioms is None else allowed_axioms)
    lowered = proof_text.lower()

    forbidden_hits: List[str] = []
    for tok in FORBIDDEN_PROOF_TOKENS:
        if tok.lower() in lowered:
            forbidden_hits.append(tok.strip())

    # Extract explicit axiom declarations
    declared_axioms = _AXIOM_DECL_RE.findall(proof_text)

    # Extract #print axioms footprint
    footprint_set: Set[str] = set(declared_axioms)
    for match in _PRINT_AXIOMS_RE.findall(proof_text):
        for item in match.split(","):
            cleaned = item.strip().strip("'\"")
            if cleaned:
                footprint_set.add(cleaned)

    footprint = sorted(footprint_set)
    unauthorized = sorted(ax for ax in footprint_set if ax not in whitelist)
    return forbidden_hits, footprint, unauthorized


def analyze_proof_dag(
    steps: List[Dict[str, Any]],
    max_key_lemmas: int = 5,
) -> Tuple[bool, List[str], List[str], float]:
    """
    Deterministic Kahn topological sort + cycle/termination check.
    Steps schema: [{"id": "L1", "deps": ["Peano.zero"], "role": "lemma"|"micro"}]
    Returns: (has_cycle, cycle_nodes, key_lemmas, compression_ratio)
    """
    if not steps:
        return False, [], [], 1.0

    nodes: Set[str] = set()
    adj: Dict[str, List[str]] = defaultdict(list)
    in_degree: Dict[str, int] = defaultdict(int)
    fanout: Dict[str, int] = defaultdict(int)
    role_map: Dict[str, str] = {}

    for st in steps:
        nid = str(st.get("id", "")).strip()
        if not nid:
            continue
        nodes.add(nid)
        role_map[nid] = str(st.get("role", "micro")).lower()
        in_degree.setdefault(nid, 0)

    for st in steps:
        nid = str(st.get("id", "")).strip()
        if not nid:
            continue
        for dep in st.get("deps", []):
            dep_id = str(dep).strip()
            if not dep_id:
                continue
            if dep_id == nid:
                # Self-recursion trap (def fake : False := fake)
                return True, [nid], [], 1.0
            if dep_id in nodes:
                adj[dep_id].append(nid)
                in_degree[nid] += 1
                fanout[dep_id] += 1

    queue = deque(sorted(n for n in nodes if in_degree[n] == 0))
    visited = 0
    while queue:
        u = queue.popleft()
        visited += 1
        for v in adj[u]:
            in_degree[v] -= 1
            if in_degree[v] == 0:
                queue.append(v)

    if visited < len(nodes):
        cycle_nodes = sorted(n for n in nodes if in_degree[n] > 0)
        return True, cycle_nodes, [], 1.0

    # Rank key lemmas: explicit lemma/theorem roles first, then highest fanout
    ranked = sorted(
        nodes,
        key=lambda n: (
            1 if role_map.get(n) in ("theorem", "lemma", "milestone") else 0,
            fanout.get(n, 0),
            n,
        ),
        reverse=True,
    )
    key_lemmas = ranked[:max_key_lemmas]
    compression_ratio = round(len(nodes) / max(1, len(key_lemmas)), 2)
    return False, [], key_lemmas, compression_ratio


def verify_type_contract(
    contract: Optional[Dict[str, Any]],
    candidate_output: Optional[Dict[str, Any]],
) -> List[str]:
    """
    Curry-Howard Engineering Gate: verify candidate output satisfies
    required types and numeric/boolean invariants before downstream handoff.
    """
    if not contract:
        return []
    violations: List[str] = []
    if not isinstance(candidate_output, dict):
        return ["OUTPUT_NOT_DICT"]

    type_map = {
        "str": str,
        "int": int,
        "float": (int, float),
        "bool": bool,
        "list": list,
        "dict": dict,
    }

    for field_name, expected_type_name in contract.get("required_fields", {}).items():
        if field_name not in candidate_output:
            violations.append(f"MISSING_FIELD:{field_name}")
            continue
        val = candidate_output[field_name]
        py_type = type_map.get(str(expected_type_name).lower())
        if py_type is not None:
            # Guard bool being subclass of int in Python
            if expected_type_name == "int" and isinstance(val, bool):
                violations.append(f"TYPE_MISMATCH:{field_name}:expected_int_got_bool")
            elif not isinstance(val, py_type):
                violations.append(
                    f"TYPE_MISMATCH:{field_name}:expected_{expected_type_name}_got_{type(val).__name__}"
                )

    for inv in contract.get("invariants", []):
        fname = inv.get("field")
        op = inv.get("op")
        bound = inv.get("value")
        if fname not in candidate_output:
            continue
        val = candidate_output[fname]
        if op == ">=" and not (val >= bound):
            violations.append(f"INVARIANT_FAIL:{fname}>={bound}")
        elif op == "<=" and not (val <= bound):
            violations.append(f"INVARIANT_FAIL:{fname}<={bound}")
        elif op == "==" and not (val == bound):
            violations.append(f"INVARIANT_FAIL:{fname}=={bound}")
        elif op == "!=" and not (val != bound):
            violations.append(f"INVARIANT_FAIL:{fname}!={bound}")
    return violations


def mint_failing_type_contract(
    contract_name: str,
    required_fields: Dict[str, str],
    invariants: Optional[List[Dict[str, Any]]] = None,
) -> Dict[str, Any]:
    """
    Auto Failing-Type-Contract Pre-Gate (Red-First Engineering Discipline):
    Mints a deterministic contract locked by SHA-256 and verifies that an empty
    probe FAILS first (eliminating tautological false-green tests).
    """
    contract = {
        "contract_name": contract_name,
        "required_fields": dict(required_fields),
        "invariants": list(invariants or []),
    }
    probe_violations = verify_type_contract(contract, {})
    if required_fields and not probe_violations:
        raise ValueError("Tautological contract rejected: empty probe did not fail!")
    canonical = repr((contract_name, sorted(required_fields.items()), contract["invariants"]))
    contract["contract_sha256"] = sha256_canonical(canonical)
    contract["red_first_verified"] = True
    return contract


def execute_3pass_zdr_wipe(sensitive_payloads: List[bytearray]) -> float:
    """
    Real 3-Pass DoD 5220.22-M style in-place memory overwrite:
      Pass 1: 0xAA
      Pass 2: 0x55
      Pass 3: 0x00
    Returns residual non-zero megabytes (must be exact 0.0).
    """
    residual_bytes = 0
    for buf in sensitive_payloads:
        n = len(buf)
        if n == 0:
            continue
        for pattern in (0xAA, 0x55, 0x00):
            buf[:] = bytes([pattern]) * n
        residual_bytes += sum(1 for b in buf if b != 0)
    sensitive_payloads.clear()
    gc.collect()
    return round(residual_bytes / (1024 * 1024), 6)


def run_tcb_audit(
    spec_text: str,
    proof_text: str,
    expected_spec_sha256: Optional[str] = None,
    proof_steps: Optional[List[Dict[str, Any]]] = None,
    allowed_axioms: Optional[Set[str]] = None,
    type_contract: Optional[Dict[str, Any]] = None,
    candidate_output: Optional[Dict[str, Any]] = None,
    current_vram_gb: float = 1.29,
    smt_counterexample: str = "UNSAT",
    external_confidence: float = 0.99,
) -> TCBVerdict:
    reasons: List[str] = []
    vram_ok = verify_vram_fuse(current_vram_gb)
    if not vram_ok:
        reasons.append(f"VRAM_FUSE_TRIPPED:{current_vram_gb:.2f}GB>={VRAM_HARD_FUSE_GB}GB")

    baseline_ok, _ = verify_spec_baseline(spec_text, expected_spec_sha256)
    if not baseline_ok:
        reasons.append("SPEC_BASELINE_DRIFT_DETECTED")

    forbidden_hits, footprint, unauthorized = audit_axioms_and_keywords(
        proof_text, allowed_axioms=allowed_axioms
    )
    if forbidden_hits:
        reasons.append(f"FORBIDDEN_TOKENS:{','.join(forbidden_hits)}")
    if unauthorized:
        reasons.append(f"UNAUTHORIZED_AXIOMS:{','.join(unauthorized)}")

    # Dual-Prover Cross-Check: SMT channel must refute counterexample (UNSAT)
    if str(smt_counterexample).strip().upper() != "UNSAT":
        reasons.append(f"SMT_COUNTEREXAMPLE_FOUND:{smt_counterexample}")

    steps = proof_steps or []
    has_cycle, cycle_nodes, key_lemmas, comp_ratio = analyze_proof_dag(steps)
    if has_cycle:
        reasons.append(f"NON_TERMINATING_CYCLE:{','.join(cycle_nodes)}")

    contract_violations = verify_type_contract(type_contract, candidate_output)
    if contract_violations:
        reasons.append(f"TYPE_CONTRACT_FAIL:{','.join(contract_violations)}")

    if float(external_confidence) < CONFIDENCE_HITL_THRESHOLD:
        reasons.append(f"LOW_CONFIDENCE:{float(external_confidence):.3f}<{CONFIDENCE_HITL_THRESHOLD}")

    passed = len(reasons) == 0
    damping = 1.0 if passed else RIGID_DAMPING_FACTOR
    confidence = (
        round(float(external_confidence), 3)
        if passed
        else min(
            round(float(external_confidence), 3),
            max(0.10, round(0.90 / (1.0 + 0.35 * len(reasons)), 3)),
        )
    )

    return TCBVerdict(
        passed=passed,
        baseline_locked=baseline_ok,
        forbidden_hits=forbidden_hits,
        unauthorized_axioms=unauthorized,
        axiom_footprint=footprint,
        has_cycle=has_cycle,
        cycle_nodes=cycle_nodes,
        contract_violations=contract_violations,
        raw_step_count=len(steps),
        key_lemmas=key_lemmas,
        compression_ratio=comp_ratio,
        damping_applied=damping,
        confidence=confidence,
        vram_fuse_tripped=not vram_ok,
        reasons=reasons,
    )
