"""M320_CHLOE_CONTEXT_DUB runner: four-phase pipeline.

Pass-1 builds a global context graph (hierarchy matrix + glossary locks);
Pass-2 translates per segment under that graph; <=8% of segments go to the Human Gate.
Translation backend is pluggable (`translator`); the default is an identity stub that
only tags register, so real LLM output must be injected for production use.
"""
from __future__ import annotations
import hashlib
import json
import os
import sys
import tempfile
from dataclasses import dataclass, asdict
from typing import Callable, Dict, List, Optional

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from kernels.triton_register_damping import DAMPING_FACTOR, backend_name  # noqa: E402

DEFAULT_WORK_DIR = r"R:\phantom_temp\M320_CHLOE_CONTEXT_DUB"
VRAM_LIMIT_GB = 50.0
HUMAN_GATE_RATIO = 0.08
MAX_LINE_CHARS = 28
AMBIGUITY_MARKERS = ("pun", "double meaning", "lol?", "...?", "sir?", "boss?")


class VramFuseTripped(RuntimeError):
    pass


class ContextMissing(ValueError):
    pass


@dataclass
class SubtitleSegment:
    seg_id: int
    start_ms: int
    end_ms: int
    speaker: str
    listener: str
    source_text: str
    translated_text: str = ""
    register: str = "NEUTRAL"
    confidence: float = 1.0
    needs_human_gate: bool = False


def resolve_work_dir(requested: Optional[str] = None) -> str:
    """Use R:\\ RAM disk when present, otherwise fall back to a sandbox temp dir (never C:\\ project paths)."""
    requested = requested or os.environ.get("M320_WORK_DIR") or DEFAULT_WORK_DIR
    drive = os.path.splitdrive(requested)[0]
    if drive and not os.path.exists(drive + "\\"):
        return os.path.join(tempfile.gettempdir(), "phantom_temp", "M320_CHLOE_CONTEXT_DUB")
    return requested


def wrap_lines(text: str, width: int = MAX_LINE_CHARS) -> List[str]:
    lines, cur = [], ""
    for word in text.split():
        while len(word) > width:
            if cur:
                lines.append(cur); cur = ""
            lines.append(word[:width]); word = word[width:]
        if len(cur) + len(word) + (1 if cur else 0) <= width:
            cur = f"{cur} {word}".strip()
        else:
            lines.append(cur); cur = word
    if cur:
        lines.append(cur)
    return lines


def _fmt_ts(ms: int) -> str:
    h, rem = divmod(ms, 3600000); m, rem = divmod(rem, 60000); s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


class M320ChloeContextRunner:
    ZDR_PASSES = (b"\xAA", b"\x00")  # S tier; SS tier overrides with 3 passes
    def __init__(self, work_dir: Optional[str] = None, official_ascii_only: bool = False,
                 translator: Optional[Callable[[SubtitleSegment, Dict], str]] = None,
                 vram_probe: Optional[Callable[[], float]] = None):
        self.work_dir = resolve_work_dir(work_dir)
        self.official_ascii_only = official_ascii_only
        self.translator = translator or (lambda seg, graph: seg.source_text)
        self.vram_probe = vram_probe or (lambda: 0.0)
        self.context_graph: Dict = {}
        self.backend = backend_name()

    # -- guards -------------------------------------------------------------
    def _check_vram(self):
        used = self.vram_probe()
        if used > VRAM_LIMIT_GB:
            raise VramFuseTripped(f"VRAM {used:.1f} GB > {VRAM_LIMIT_GB} GB fuse")

    # -- phase 1 ------------------------------------------------------------
    def _phase1_ingress(self, payload: List[Dict]) -> List[SubtitleSegment]:
        os.makedirs(self.work_dir, exist_ok=True)
        segs = []
        for i, it in enumerate(payload):
            text = "".join(c for c in it["text"] if c.isprintable() or c in "\n\t")
            segs.append(SubtitleSegment(i, it["start_ms"], it["end_ms"], it["speaker"],
                                        it["listener"], text))
        return segs

    # -- phase 2: global scan (no chunking) -----------------------------------
    def _phase2_pass1_global(self, segs: List[SubtitleSegment], ranks: Optional[Dict[str, int]] = None,
                             glossary: Optional[Dict[str, str]] = None) -> Dict:
        self._check_vram()
        ranks = dict(ranks or {})
        entities: Dict[str, Dict] = {}
        for s in segs:
            for role in (s.speaker, s.listener):
                entities.setdefault(role, {"rank": ranks.get(role, 1), "lines": 0})
            entities[s.speaker]["lines"] += 1
        pairs: Dict[str, str] = {}
        for s in segs:
            d = entities[s.listener]["rank"] - entities[s.speaker]["rank"]
            pairs[f"{s.speaker}->{s.listener}"] = (
                "HONORIFIC_STRICT" if d > 0 else "CASUAL_BANMAL" if d < 0 else "NEUTRAL")
        self.context_graph = {"entities": entities, "pair_register": pairs,
                              "glossary_locks": dict(glossary or {}), "total_segments": len(segs)}
        return self.context_graph

    # -- phase 3 ------------------------------------------------------------
    def _phase3_pass2_translate(self, segs: List[SubtitleSegment]) -> List[SubtitleSegment]:
        if not self.context_graph:  # Context-Before-Translation invariant: no Pass-1 graph, no output
            raise ContextMissing("Pass-1 global context graph not built; refusing sentence-level translation")
        self._check_vram()
        gl = self.context_graph["glossary_locks"]
        for s in segs:
            s.register = self.context_graph["pair_register"][f"{s.speaker}->{s.listener}"]
            out = self.translator(s, self.context_graph)
            if gl and any(k.lower() in s.source_text.lower() for k in gl):
                for k, v in gl.items():  # terminology state machine: locked terms always map the same way
                    out = out.replace(k, v)
            if self.official_ascii_only:
                out = out.encode("ascii", errors="ignore").decode("ascii")
            s.translated_text = out
            s.confidence = self._score(s)
        self._assign_gate(segs)
        return segs

    def _score(self, s: SubtitleSegment) -> float:
        c = 0.97
        low = s.source_text.lower()
        if any(m in low for m in AMBIGUITY_MARKERS):
            c -= 0.15
        rank_gap = abs(self.context_graph["entities"][s.listener]["rank"]
                       - self.context_graph["entities"][s.speaker]["rank"])
        if rank_gap >= 3 and s.register == "HONORIFIC_STRICT":
            c -= 0.05  # junior speaking up to a much senior listener: register errors cost most here
        if not s.translated_text.strip():
            c -= 0.5
        return round(max(c, 0.0), 3)

    def _assign_gate(self, segs: List[SubtitleSegment]):
        quota = int(len(segs) * HUMAN_GATE_RATIO)
        if quota == 0 and any(s.confidence < 0.88 for s in segs):
            quota = 1  # never silently pass a clearly risky segment
        risky = sorted((s for s in segs if s.confidence < 0.88), key=lambda s: s.confidence)
        for s in risky[:quota]:
            s.needs_human_gate = True
        self.overflow_unreviewed = max(0, len(risky) - quota)

    # -- outputs ------------------------------------------------------------
    def export_srt(self, segs: List[SubtitleSegment]) -> str:
        blocks = []
        for n, s in enumerate(segs, 1):
            body = "\n".join(wrap_lines(s.translated_text))
            blocks.append(f"{n}\n{_fmt_ts(s.start_ms)} --> {_fmt_ts(s.end_ms)}\n{body}\n")
        return "\n".join(blocks)

    def apply_human_overrides(self, segs: List[SubtitleSegment], overrides: Dict[int, str]):
        for s in segs:
            if s.needs_human_gate and s.seg_id in overrides:
                s.translated_text = overrides[s.seg_id]
                s.needs_human_gate = False
                s.confidence = 1.0

    # -- phase 4: ZDR ---------------------------------------------------------
    def _phase4_governance_zdr(self, audit_dir: str) -> Dict:
        wiped, residual = 0, 0
        for root, _, files in os.walk(self.work_dir):
            for fn in files:
                p = os.path.join(root, fn)
                size = os.path.getsize(p)
                with open(p, "r+b") as f:
                    for pat in self.ZDR_PASSES:
                        f.seek(0)
                        f.write(pat * size); f.flush(); os.fsync(f.fileno())
                os.remove(p); wiped += 1
        if os.path.isdir(self.work_dir):
            for root, dirs, _ in os.walk(self.work_dir, topdown=False):
                for d in dirs:
                    os.rmdir(os.path.join(root, d))
            os.rmdir(self.work_dir)
        for root, _, files in os.walk(self.work_dir):
            residual += sum(os.path.getsize(os.path.join(root, f)) for f in files)
        os.makedirs(audit_dir, exist_ok=True)
        digest = hashlib.sha256(f"M320_ZDR_{wiped}_{os.urandom(16).hex()}".encode()).hexdigest()
        receipt = {"module": "M320_CHLOE_CONTEXT_DUB", "status": "ZDR_VERIFIED" if residual == 0 else "ZDR_FAILED",
                   "files_wiped": wiped, "residual_bytes": residual, "passes": "->".join("0x%02X" % p[0] for p in self.ZDR_PASSES), "sha256": digest}
        with open(os.path.join(audit_dir, f"zdr_{digest[:12]}.json"), "w", encoding="utf-8") as rf:
            json.dump(receipt, rf, indent=2)
        return receipt

    # -- orchestrator ---------------------------------------------------------
    def run(self, payload: List[Dict], audit_dir: str, ranks: Optional[Dict[str, int]] = None,
            glossary: Optional[Dict[str, str]] = None, overrides: Optional[Dict[int, str]] = None,
            min_segments: int = 2) -> Dict:
        if len(payload) < min_segments:  # a lone sentence carries no context to lock hierarchy on
            raise ContextMissing(f"need >= {min_segments} segments of the full work, got {len(payload)}")
        try:
            segs = self._phase1_ingress(payload)
            self._phase2_pass1_global(segs, ranks, glossary)
            self._phase3_pass2_translate(segs)
            gated = [s.seg_id for s in segs if s.needs_human_gate]
            if overrides:
                self.apply_human_overrides(segs, overrides)
            srt = self.export_srt(segs)
            with open(os.path.join(self.work_dir, "out.srt"), "w", encoding="utf-8") as f:
                f.write(srt)
            result = {"segments": [asdict(s) for s in segs], "srt": srt, "gated_ids": gated,
                      "unreviewed_overflow": self.overflow_unreviewed, "backend": self.backend}
        finally:
            receipt = self._phase4_governance_zdr(audit_dir)
        result["zdr"] = receipt
        return result
