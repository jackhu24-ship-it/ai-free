"""M320 SS tier: multimodal cues + persistent cross-episode memory + syllable lock + human delta feedback.

Honest scope: visual distance, F0 and the viseme window are *inputs* supplied by upstream
extractors (no vision/audio model is bundled). "Delta feedback" updates a pinned register
override in the persistent graph and recomputes affected lines; it is NOT DPO/LoRA training.
"""
from __future__ import annotations
import json
import os
import re
import sys
import tempfile
from dataclasses import dataclass
from typing import Dict, List, Optional

sys.path.insert(0, os.path.dirname(__file__))
from m320_runner import M320ChloeContextRunner, SubtitleSegment  # noqa: E402

MODULE_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DEFAULT_MEMORY = os.path.join(MODULE_ROOT, "assets", "persistent_graph.json")
IRONY_F0_HZ = 260.0
IRONY_DISTANCE_M = 2.0
VOWEL_GROUP = re.compile(r"[aeiouyAEIOUY]+")


def count_syllables(text: str) -> int:
    """Rough English syllable estimate (vowel groups, min 1 per word)."""
    return sum(max(1, len(VOWEL_GROUP.findall(w))) for w in re.findall(r"[A-Za-z']+", text))


@dataclass
class SSSegment(SubtitleSegment):
    visual_distance_m: float = 1.5
    acoustic_f0_hz: float = 180.0
    max_syllables: int = 14
    irony_score: float = 0.0
    syllable_overrun: int = 0
    gate_reason: str = ""


class PersistentContextMemory:
    """Cross-episode relation graph. Per pair: pinned override, and per-episode power_delta history."""

    def __init__(self, path: str = DEFAULT_MEMORY):
        self.path = path
        self.data: Dict = {"relations": {}, "locked_glossary": {}}
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                self.data = json.load(f)

    def save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)
        os.replace(tmp, self.path)  # atomic

    def rel(self, pair: str) -> Dict:
        return self.data["relations"].setdefault(pair, {"history": [], "pinned_register": None, "observed": 0})

    def record(self, pair: str, episode: str, power_delta: float):
        r = self.rel(pair)
        r["observed"] += 1
        if not r["history"] or r["history"][-1]["episode"] != episode:
            r["history"].append({"episode": episode, "power_delta": power_delta})
        else:
            r["history"][-1]["power_delta"] = power_delta

    def latest_delta(self, pair: str) -> Optional[float]:
        h = self.data["relations"].get(pair, {}).get("history")
        return h[-1]["power_delta"] if h else None


def _mode(delta: float) -> str:
    return "HONORIFIC_STRICT" if delta > 0 else "CASUAL_BANMAL" if delta < 0 else "NEUTRAL"


class M320SSContextEngine(M320ChloeContextRunner):
    ZDR_PASSES = (b"\xAA", b"\x55", b"\x00")
    VRAM_HARD_CAP_GB = 42.0

    def __init__(self, memory: Optional[PersistentContextMemory] = None, episode: str = "ep01", **kw):
        super().__init__(**kw)
        self.memory = memory or PersistentContextMemory()
        self.episode = episode
        self.damping_ratio = 1.50
        self.confirmed_pairs = set()

    def _check_vram(self):
        used = self.vram_probe()
        if used > self.VRAM_HARD_CAP_GB:
            from m320_runner import VramFuseTripped
            raise VramFuseTripped(f"VRAM {used:.1f} GB > SS cap {self.VRAM_HARD_CAP_GB} GB")

    def _phase1_ingress(self, payload):
        os.makedirs(self.work_dir, exist_ok=True)
        segs = []
        for i, it in enumerate(payload):
            text = "".join(c for c in it["text"] if c.isprintable() or c in "\n\t")
            segs.append(SSSegment(i, it["start_ms"], it["end_ms"], it["speaker"], it["listener"], text,
                                  visual_distance_m=it.get("visual_distance_m", 1.5),
                                  acoustic_f0_hz=it.get("acoustic_f0_hz", 180.0),
                                  max_syllables=it.get("max_syllables", 14)))
        return segs

    def _phase2_pass1_global(self, segs, ranks=None, glossary=None):
        self._check_vram()
        ranks = dict(ranks or {})
        entities: Dict[str, Dict] = {}
        for s in segs:
            for role in (s.speaker, s.listener):
                entities.setdefault(role, {"rank": ranks.get(role, 1), "lines": 0})
            entities[s.speaker]["lines"] += 1
        pairs: Dict[str, str] = {}
        for s in segs:
            pair = f"{s.speaker}->{s.listener}"
            if pair in pairs:
                continue
            rel = self.memory.rel(pair)
            if s.speaker in ranks and s.listener in ranks:      # this episode's explicit hierarchy wins ...
                delta = float(ranks[s.listener] - ranks[s.speaker])
                self.memory.record(pair, self.episode, delta)
            else:                                               # ... else fall back to remembered relation
                delta = self.memory.latest_delta(pair) or 0.0
            pairs[pair] = rel["pinned_register"] or _mode(delta)  # human pin beats everything
        for s in segs:  # multimodal irony cue (inputs come from upstream extractors)
            if s.acoustic_f0_hz > IRONY_F0_HZ and s.visual_distance_m > IRONY_DISTANCE_M:
                s.irony_score = 0.82
        self.context_graph = {"entities": entities, "pair_register": pairs,
                              "glossary_locks": {**self.memory.data["locked_glossary"], **(glossary or {})},
                              "total_segments": len(segs)}
        return self.context_graph

    def _score(self, s: SSSegment) -> float:
        c = super()._score(s)
        s.syllable_overrun = max(0, count_syllables(s.translated_text) - s.max_syllables)
        if s.syllable_overrun:
            c -= 0.15
        if s.irony_score > 0.75:
            c -= 0.15
        if f"{s.speaker}->{s.listener}" in self.confirmed_pairs:
            c = max(c, 0.9) if s.irony_score <= 0.75 else c
        return round(max(c, 0.0), 3)

    def _assign_gate(self, segs):
        super()._assign_gate(segs)
        for s in segs:
            if s.needs_human_gate:
                s.gate_reason = ("SARCASM_OR_POWER_SHIFT" if s.irony_score > 0.75 else
                                 "VISEME_OVERRUN" if s.syllable_overrun else "LOW_CONFIDENCE")

    def apply_human_delta_feedback(self, speaker: str, listener: str, corrected_mode: str,
                                   segs: List[SSSegment]) -> List[SSSegment]:
        """One human correction -> pin the pair's register, persist, recompute every line of that pair."""
        if corrected_mode not in ("HONORIFIC_STRICT", "CASUAL_BANMAL", "NEUTRAL"):
            raise ValueError("corrected_mode must be HONORIFIC_STRICT / CASUAL_BANMAL / NEUTRAL")
        pair = f"{speaker}->{listener}"
        self.memory.rel(pair)["pinned_register"] = corrected_mode
        self.memory.save()
        self.context_graph["pair_register"][pair] = corrected_mode
        self.confirmed_pairs.add(pair)
        for s in segs:
            s.needs_human_gate = False
            s.gate_reason = ""
        return self._phase3_pass2_translate(segs)

    def run(self, payload, audit_dir, ranks=None, glossary=None, overrides=None):
        res = super().run(payload, audit_dir, ranks, glossary, overrides)
        self.memory.save()
        return res
