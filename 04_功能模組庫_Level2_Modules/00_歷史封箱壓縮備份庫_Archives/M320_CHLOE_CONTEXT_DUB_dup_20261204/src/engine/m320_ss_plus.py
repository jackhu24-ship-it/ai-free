"""M320 SS+ : the four closing gears, each with an injectable backend.

1. Speaker resolution  : voiceprint match + active-speaker (mouth box) fusion, incl. off-screen voice.
2. Voice-cloned dubbing: 3 s clean reference extraction, prosody plan, pluggable TTS, timeline mix.
3. Subtitle safe zone  : edge-density occupancy map -> BOTTOM / TOP / BUSY_BOTH.
4. Shadow critic       : back-translation + embedding cosine with a second model (Ollama client included).

Bundled defaults are deliberately simple stand-ins (SpectralEmbedder is NOT ECAPA-TDNN; there is no TTS
model here). Real models plug in through the Protocol-style callables; unavailable backends raise
BackendUnavailable instead of returning fake output.
"""
from __future__ import annotations
import json
import os
import sys
import urllib.request
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Sequence, Set

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.dirname(__file__))
from m320_ss_runner import M320SSContextEngine, SSSegment  # noqa: E402


class BackendUnavailable(RuntimeError):
    pass


def cosine(a, b) -> float:
    a, b = np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64)
    d = np.linalg.norm(a) * np.linalg.norm(b)
    return float(a @ b / d) if d > 0 else 0.0


# ---------------------------------------------------------------- 1. speakers
class SpectralEmbedder:
    """Crude centered log-spectrum embedding. Stand-in for ECAPA-TDNN / pyannote (inject those for real use)."""

    def __init__(self, bands: int = 64, fmax: float = 4000.0):
        self.bands, self.fmax = bands, fmax

    def __call__(self, samples: np.ndarray, sr: int) -> np.ndarray:
        x = np.asarray(samples, dtype=np.float64)
        n = 1024
        if len(x) < n:
            x = np.pad(x, (0, n - len(x)))
        frames = np.stack([x[i:i + n] * np.hanning(n) for i in range(0, len(x) - n + 1, n // 2)])
        spec = np.log1p(np.abs(np.fft.rfft(frames, axis=1)).mean(axis=0))
        freqs = np.fft.rfftfreq(n, 1.0 / sr)
        edges = np.linspace(0, self.fmax, self.bands + 1)
        v = np.array([spec[(freqs >= lo) & (freqs < hi)].mean() if ((freqs >= lo) & (freqs < hi)).any() else 0.0
                      for lo, hi in zip(edges[:-1], edges[1:])])
        v -= v.mean()
        nrm = np.linalg.norm(v)
        return v / nrm if nrm else v


@dataclass
class SpeakerCue:
    embedding: Optional[Sequence[float]] = None        # voiceprint of this segment's audio
    active_faces: Set[str] = field(default_factory=set)  # face-track ids whose mouth moves in the window


class SpeakerResolver:
    def __init__(self, enrolled: Dict[str, Sequence[float]], face_to_name: Dict[str, str],
                 threshold: float = 0.80, margin: float = 0.05):
        self.enrolled, self.face_to_name = enrolled, face_to_name
        self.threshold, self.margin = threshold, margin

    def _voice(self, emb):
        if emb is None:
            return None, 0.0
        sims = sorted(((cosine(emb, v), n) for n, v in self.enrolled.items()), reverse=True)
        if not sims or sims[0][0] < self.threshold:
            return None, sims[0][0] if sims else 0.0
        if len(sims) > 1 and sims[0][0] - sims[1][0] < self.margin:
            return None, sims[0][0]                     # ambiguous voiceprint is not trusted
        return sims[0][1], sims[0][0]

    def resolve(self, cue: SpeakerCue) -> Dict:
        voice, vsim = self._voice(cue.embedding)
        faces = {self.face_to_name[f] for f in cue.active_faces if f in self.face_to_name}
        face = next(iter(faces)) if len(faces) == 1 else None
        if voice and face:
            return {"speaker": voice, "source": "voiceprint+face" if voice == face else "CONFLICT",
                    "needs_review": voice != face, "voice_sim": round(vsim, 3)}
        if voice:   # no usable mouth -> off-screen / back-to-camera voice, locked by voiceprint alone
            return {"speaker": voice, "source": "voiceprint_offscreen", "needs_review": False,
                    "voice_sim": round(vsim, 3)}
        if face:
            return {"speaker": face, "source": "face_only", "needs_review": True, "voice_sim": round(vsim, 3)}
        return {"speaker": "UNKNOWN", "source": "UNKNOWN", "needs_review": True, "voice_sim": round(vsim, 3)}


# ---------------------------------------------------------------- 2. dubbing
def extract_reference(samples: np.ndarray, sr: int, seconds: float = 3.0) -> Dict:
    """Pick the steadiest loud `seconds` window (10th-percentile frame RMS), rejecting clipped windows."""
    x = np.asarray(samples, dtype=np.float64)
    fl = int(0.02 * sr)
    n_frames = len(x) // fl
    rms = np.sqrt((x[:n_frames * fl].reshape(n_frames, fl) ** 2).mean(axis=1)) if n_frames else np.zeros(1)
    win = int(seconds / 0.02)
    if n_frames <= win:
        return {"samples": x, "start_s": 0.0, "short": True}
    best, best_i = -1.0, 0
    for i in range(0, n_frames - win + 1, 5):
        seg = x[i * fl:(i + win) * fl]
        score = float(np.percentile(rms[i:i + win], 10))
        if np.abs(seg).max() >= 0.999:
            score *= 0.1
        if score > best:
            best, best_i = score, i
    return {"samples": x[best_i * fl:(best_i + win) * fl], "start_s": best_i * 0.02, "short": False}


def prosody_plan(seg, ref_f0_hz: float = 180.0, syllables: Optional[int] = None) -> Dict:
    window_s = max((seg.end_ms - seg.start_ms) / 1000.0, 0.05)
    syl = syllables if syllables is not None else max(1, len(seg.translated_text.split()))
    return {"f0_scale": round(seg.acoustic_f0_hz / ref_f0_hz, 3), "target_rate_syl_per_s": round(syl / window_s, 2),
            "window_s": window_s, "irony": seg.irony_score, "register": seg.register}


class TTSDubber:
    """backend(text, ref_samples, ref_sr, prosody) -> (samples, sr). Inject CosyVoice / F5-TTS wrappers here."""

    def __init__(self, backend: Optional[Callable] = None, tolerance: float = 0.15):
        self.backend, self.tolerance = backend, tolerance

    def dub(self, segs, ref: Dict, ref_sr: int, out_wav: str) -> Dict:
        if self.backend is None:
            raise BackendUnavailable("no zero-shot TTS backend configured (CosyVoice / F5-TTS not bundled)")
        clips, sr = [], None
        for s in segs:
            wav, sr = self.backend(s.translated_text, ref["samples"], ref_sr, prosody_plan(s))
            dur = len(wav) / sr
            win = (s.end_ms - s.start_ms) / 1000.0
            s.dub_duration_s = dur
            s.dub_timing_ok = abs(dur - win) <= self.tolerance * win
            clips.append((s, np.asarray(wav, dtype=np.float32)))
        total = max(int(s.end_ms / 1000 * sr) for s, _ in clips) + sr
        track = np.zeros(total, dtype=np.float32)
        for s, w in clips:
            o = int(s.start_ms / 1000 * sr)
            track[o:o + len(w)] += w[:max(0, total - o)]
        os.makedirs(os.path.dirname(out_wav) or ".", exist_ok=True)
        sf.write(out_wav, np.clip(track, -1, 1), sr)
        return {"wav": out_wav, "sr": sr, "timing_failures": [s.seg_id for s, _ in clips if not s.dub_timing_ok]}


# ---------------------------------------------------------------- 3. safe zone
def edge_density(gray: np.ndarray, y0: float, y1: float, thr: float = 30.0) -> float:
    g = np.asarray(gray, dtype=np.float32)
    g = g[::max(1, g.shape[0] // 540), ::max(1, g.shape[1] // 960)]  # cheap downscale for 4K frames
    h = g.shape[0]
    reg = g[int(h * y0):max(int(h * y1), int(h * y0) + 2)]
    gx = np.abs(np.diff(reg, axis=1))[:-1]
    gy = np.abs(np.diff(reg, axis=0))[:, :-1]
    return float(((gx + gy) > thr).mean())


def choose_subtitle_zone(gray: np.ndarray, band: float = 0.15, busy: float = 0.04) -> Dict:
    bottom = edge_density(gray, 1.0 - band, 1.0)
    top = edge_density(gray, 0.0, band)
    zone = "BOTTOM" if bottom < busy else "TOP" if top < busy else "BUSY_BOTH"
    return {"zone": zone, "bottom_density": round(bottom, 4), "top_density": round(top, 4)}


# ---------------------------------------------------------------- 4. shadow critic
class OllamaClient:
    def __init__(self, model: str, embed_model: Optional[str] = None, host: str = "http://127.0.0.1:11434",
                 timeout: float = 60.0, retries: int = 2, backoff_s: float = 0.5,
                 breaker_threshold: int = 3, breaker_cooldown_s: float = 30.0):
        self.model, self.embed_model, self.host, self.timeout = model, embed_model or model, host, timeout
        self.retries, self.backoff_s = retries, backoff_s
        self.breaker_threshold, self.breaker_cooldown_s = breaker_threshold, breaker_cooldown_s
        self._fails, self._open_until = 0, 0.0

    def _post(self, path: str, body: Dict) -> Dict:
        """Retry with backoff; after repeated failures the breaker opens and calls fail fast.
        Failure always raises BackendUnavailable (fail-closed): callers must never treat it as a pass."""
        import time
        if time.monotonic() < self._open_until:
            raise BackendUnavailable("Ollama circuit breaker open")
        last = None
        for attempt in range(self.retries + 1):
            req = urllib.request.Request(self.host + path, json.dumps(body).encode(),
                                         {"Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    out = json.loads(r.read())
                self._fails = 0
                return out
            except Exception as e:
                last = e
                if attempt < self.retries:
                    time.sleep(self.backoff_s * (2 ** attempt))
        self._fails += 1
        if self._fails >= self.breaker_threshold:
            self._open_until = time.monotonic() + self.breaker_cooldown_s
        raise BackendUnavailable(f"Ollama call failed after {self.retries + 1} attempts: {last}") from last

    def generate(self, prompt: str) -> str:
        return self._post("/api/generate", {"model": self.model, "prompt": prompt, "stream": False,
                                            "options": {"temperature": 0}})["response"].strip()

    def embed(self, text: str) -> List[float]:
        return self._post("/api/embeddings", {"model": self.embed_model, "prompt": text})["embedding"]

    def back_translate(self, text: str) -> str:
        return self.generate("Translate the following subtitle into English, keeping idioms and puns literal "
                             "enough to expose any meaning change. Output only the translation.\n\n" + text)

    def make_translator(self, target_lang: str = "Traditional Chinese"):
        """Return a translator(seg, context_graph) callable for M320ChloeContextRunner / M320SSContextEngine."""
        def _translate(seg, graph: Dict) -> str:
            gl = graph.get("glossary_locks") or {}
            gl_hint = f" Keep these terms exact: {json.dumps(gl, ensure_ascii=False)}." if gl else ""
            reg = getattr(seg, "register", "NEUTRAL")
            style = {
                "HONORIFIC_STRICT": "Use polite/honorific register (junior speaking to senior or official tone).",
                "CASUAL_BANMAL": "Use natural casual register (senior speaking to junior or close peer).",
                "NEUTRAL": "Use clear neutral register.",
            }.get(reg, "Use clear neutral register.")
            prompt = (
                f"Translate the following line into {target_lang}. {style}{gl_hint} "
                f"Speaker: {seg.speaker}, Listener: {seg.listener}. "
                f"Output ONLY the translated subtitle text with no quotes or explanation.\n\n{seg.source_text}"
            )
            return self.generate(prompt).splitlines()[0].strip()
        return _translate


class ShadowCritic:
    def __init__(self, back_translate: Callable[[str], str], embed: Callable[[str], Sequence[float]],
                 threshold: float = 0.90):
        self.back_translate, self.embed, self.threshold = back_translate, embed, threshold

    def review(self, source: str, translated: str) -> Dict:
        back = self.back_translate(translated)
        sim = cosine(self.embed(source), self.embed(back))
        return {"back_translation": back, "similarity": round(sim, 4), "disagree": sim < self.threshold}


# ---------------------------------------------------------------- orchestration
def run_plus(engine: M320SSContextEngine, payload: List[Dict], audit_dir: str, out_dir: str,
             ranks: Optional[Dict[str, int]] = None, glossary: Optional[Dict[str, str]] = None,
             resolver: Optional[SpeakerResolver] = None, cues: Optional[List[SpeakerCue]] = None,
             frame_provider: Optional[Callable[[SSSegment], np.ndarray]] = None,
             critic: Optional[ShadowCritic] = None, dubber: Optional[TTSDubber] = None,
             ref_by_speaker: Optional[Dict[str, tuple]] = None, gate_cap: float = 0.08) -> Dict:
    os.makedirs(out_dir, exist_ok=True)
    try:
        segs = engine._phase1_ingress(payload)
        for s, p in zip(segs, payload):  # keep any pre-labelled data intact
            s.speaker_source, s.subtitle_zone, s.shadow = "labelled", "BOTTOM", None
        forced: Dict[int, str] = {}
        if resolver and cues:
            for s, cue in zip(segs, cues):
                r = resolver.resolve(cue)
                s.speaker, s.speaker_source = r["speaker"], r["source"]
                if r["needs_review"]:
                    forced[s.seg_id] = "SPEAKER_" + r["source"]
        engine._phase2_pass1_global(segs, ranks, glossary)
        engine._phase3_pass2_translate(segs)
        if frame_provider:
            for s in segs:
                z = choose_subtitle_zone(frame_provider(s))
                s.subtitle_zone = z["zone"]
                if z["zone"] == "BUSY_BOTH":
                    forced[s.seg_id] = "NO_SAFE_ZONE"
        if critic:
            for s in segs:
                s.shadow = critic.review(s.source_text, s.translated_text)
                if s.shadow["disagree"]:
                    forced.setdefault(s.seg_id, "SHADOW_DISAGREE")
        for s in segs:   # hard-rule flags from the S/SS engine stay; forced reasons add to them
            if s.seg_id in forced:
                s.needs_human_gate, s.gate_reason = True, forced[s.seg_id]
        dub = None
        if dubber and ref_by_speaker:
            ref_cache = {k: extract_reference(*v) for k, v in ref_by_speaker.items()}
            dub = dubber.dub(segs, ref_cache[next(iter(ref_cache))], next(iter(ref_by_speaker.values()))[1],
                             os.path.join(out_dir, "dub_mix.wav"))
        gated = [s.seg_id for s in segs if s.needs_human_gate]
        srt = engine.export_srt(segs)
        with open(os.path.join(out_dir, "out.srt"), "w", encoding="utf-8") as f:
            f.write(srt)
        report = {"total": len(segs), "gated_ids": gated, "gate_ratio": round(len(gated) / max(1, len(segs)), 4),
                  "over_cap": len(gated) / max(1, len(segs)) > gate_cap,
                  "reasons": {s.seg_id: s.gate_reason for s in segs if s.needs_human_gate},
                  "zones": {s.seg_id: s.subtitle_zone for s in segs}, "dub": dub, "srt": srt}
    finally:
        zdr = engine._phase4_governance_zdr(audit_dir)
    report["zdr"] = zdr
    return report
