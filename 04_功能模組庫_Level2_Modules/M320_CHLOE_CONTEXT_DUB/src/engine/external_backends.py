"""M320 External Voiceprint & Voice-Cloning TTS Backends (PG-MOD-48).

Provides pluggable adapters conforming to M320 SS+ callables:
  - Voiceprint Embedders:
      1. ECAPATDNNEmbedder  : speechbrain/spkrec-ecapa-voxceleb (fail-closed if speechbrain missing)
      2. PyAnnoteEmbedder   : pyannote/embedding (fail-closed if pyannote.audio missing)
      3. MFCCDeltaEmbedder  : CPU-native MFCC + Delta-MFCC voiceprint embedder (scipy + numpy)
  - Voice-Cloning / Neural TTS Backends:
      1. CosyVoiceTTSBackend: local CosyVoice SDK or HTTP API (/inference_zero_shot)
      2. F5TTSBackend       : F5-TTS Python API wrapper with 3s ref audio + prosody speed
      3. EdgeTTSBackend     : Microsoft Edge Neural TTS (edge_tts) with prosody rate/pitch control

All unavailable optional backends raise BackendUnavailable (fail-closed, zero fake output).
"""
from __future__ import annotations

import asyncio
import importlib.util
import io
import os
import subprocess
import sys
import tempfile
import urllib.request
from typing import Any, Callable, Dict, Optional, Tuple

import numpy as np
import soundfile as sf
from scipy.fft import dct

sys.path.insert(0, os.path.dirname(__file__))
from m320_ss_plus import BackendUnavailable  # noqa: E402


# ------------------------------------------------------------------ Discovery
def probe_external_backends() -> Dict[str, Dict[str, Any]]:
    """Return live availability status for all M320 external voiceprint & TTS backends."""
    def _has(mod: str) -> bool:
        try:
            return importlib.util.find_spec(mod) is not None
        except (ModuleNotFoundError, ValueError):
            return False

    return {
        "voiceprint": {
            "ecapa_tdnn": {
                "available": _has("speechbrain") and _has("torchaudio"),
                "install_hint": "pip install speechbrain torchaudio",
            },
            "pyannote": {
                "available": _has("pyannote.audio"),
                "install_hint": "pip install pyannote.audio (requires HF_TOKEN)",
            },
            "mfcc_delta": {
                "available": True,
                "install_hint": "bundled (scipy + numpy)",
            },
        },
        "tts": {
            "cosyvoice": {
                "available": _has("cosyvoice"),
                "install_hint": "install CosyVoice SDK or run CosyVoice HTTP server on :50000",
            },
            "f5_tts": {
                "available": _has("f5_tts"),
                "install_hint": "pip install f5-tts",
            },
            "edge_tts": {
                "available": _has("edge_tts"),
                "install_hint": "pip install edge-tts",
            },
        },
    }


# ------------------------------------------------------- Voiceprint Embedders
class MFCCDeltaEmbedder:
    """CPU-native MFCC + Delta-MFCC voiceprint embedder (52-dim L2-normalized).

    Significantly stronger than the 64-band SpectralEmbedder stand-in while running
    purely on CPU with scipy + numpy (no external weight download required).
    """

    def __init__(self, n_mfcc: int = 26, n_mels: int = 40, fmin: float = 80.0, fmax: float = 7600.0):
        self.n_mfcc = n_mfcc
        self.n_mels = n_mels
        self.fmin = fmin
        self.fmax = fmax

    @staticmethod
    def _hz_to_mel(hz: np.ndarray) -> np.ndarray:
        return 2595.0 * np.log10(1.0 + hz / 700.0)

    @staticmethod
    def _mel_to_hz(mel: np.ndarray) -> np.ndarray:
        return 700.0 * (10.0 ** (mel / 2595.0) - 1.0)

    def _mel_filterbank(self, n_fft: int, sr: int) -> np.ndarray:
        fmax = min(self.fmax, sr / 2.0)
        mels = np.linspace(self._hz_to_mel(np.array(self.fmin)), self._hz_to_mel(np.array(fmax)), self.n_mels + 2)
        hz = self._mel_to_hz(mels)
        bins = np.floor((n_fft + 1) * hz / sr).astype(int)
        fb = np.zeros((self.n_mels, n_fft // 2 + 1), dtype=np.float64)
        for m in range(1, self.n_mels + 1):
            left, center, right = bins[m - 1], bins[m], bins[m + 1]
            if center > left:
                fb[m - 1, left:center] = (np.arange(left, center) - left) / (center - left)
            if right > center:
                fb[m - 1, center:right] = (right - np.arange(center, right)) / (right - center)
        return fb

    def __call__(self, samples: np.ndarray, sr: int) -> np.ndarray:
        x = np.asarray(samples, dtype=np.float64)
        if x.ndim > 1:
            x = x.mean(axis=1)
        # Pre-emphasis
        x = np.append(x[:1], x[1:] - 0.97 * x[:-1]) if len(x) > 1 else x
        n_fft = 512
        hop = 160
        if len(x) < n_fft:
            x = np.pad(x, (0, n_fft - len(x)))
        win = np.hanning(n_fft)
        frames = np.stack([x[i:i + n_fft] * win for i in range(0, len(x) - n_fft + 1, hop)])
        power = (np.abs(np.fft.rfft(frames, axis=1)) ** 2) / n_fft
        fb = self._mel_filterbank(n_fft, sr)
        mel_e = np.log(np.maximum(power @ fb.T, 1e-10))
        # Drop c0 (overall energy) so speaker timbre / formants dominate cosine similarity
        mfcc = dct(mel_e, type=2, axis=1, norm="ortho")[:, 1:self.n_mfcc + 1]
        delta = np.diff(mfcc, axis=0, prepend=mfcc[:1])
        feat = np.concatenate([mfcc.mean(axis=0), mfcc.std(axis=0), delta.mean(axis=0)])
        feat = feat - feat.mean()
        norm = np.linalg.norm(feat)
        return feat / norm if norm > 0 else feat


class ECAPATDNNEmbedder:
    """SpeechBrain ECAPA-TDNN voiceprint embedder (fail-closed when speechbrain is absent)."""

    def __init__(self, source: str = "speechbrain/spkrec-ecapa-voxceleb", device: str = "cpu"):
        self.source = source
        self.device = device
        self._classifier = None

    def _ensure_loaded(self) -> None:
        if self._classifier is not None:
            return
        try:
            from speechbrain.inference.speaker import EncoderClassifier
        except ImportError as exc:
            raise BackendUnavailable(
                "ECAPA-TDNN backend unavailable: install `speechbrain` and `torchaudio` first."
            ) from exc
        self._classifier = EncoderClassifier.from_hparams(
            source=self.source, run_opts={"device": self.device}
        )

    def __call__(self, samples: np.ndarray, sr: int) -> np.ndarray:
        self._ensure_loaded()
        import torch
        wav = torch.tensor(np.asarray(samples, dtype=np.float32)).unsqueeze(0)
        emb = self._classifier.encode_batch(wav).squeeze().detach().cpu().numpy().astype(np.float64)
        nrm = np.linalg.norm(emb)
        return emb / nrm if nrm > 0 else emb


class PyAnnoteEmbedder:
    """PyAnnote speaker embedding adapter (fail-closed when pyannote.audio is absent)."""

    def __init__(self, model_id: str = "pyannote/embedding", hf_token: Optional[str] = None):
        self.model_id = model_id
        self.hf_token = hf_token or os.environ.get("HF_TOKEN")
        self._inference = None

    def _ensure_loaded(self) -> None:
        if self._inference is not None:
            return
        try:
            from pyannote.audio import Inference, Model
        except ImportError as exc:
            raise BackendUnavailable(
                "PyAnnote backend unavailable: install `pyannote.audio` and set HF_TOKEN."
            ) from exc
        model = Model.from_pretrained(self.model_id, use_auth_token=self.hf_token)
        self._inference = Inference(model, window="whole")

    def __call__(self, samples: np.ndarray, sr: int) -> np.ndarray:
        self._ensure_loaded()
        import torch
        wav = torch.tensor(np.asarray(samples, dtype=np.float32)).unsqueeze(0)
        emb = np.asarray(self._inference({"waveform": wav, "sample_rate": sr}), dtype=np.float64).reshape(-1)
        nrm = np.linalg.norm(emb)
        return emb / nrm if nrm > 0 else emb


# ---------------------------------------------- Voice-Cloning / TTS Backends
class CosyVoiceTTSBackend:
    """CosyVoice zero-shot voice-cloning TTS backend (local SDK or HTTP server)."""

    def __init__(self, api_url: str = "http://127.0.0.1:50000/inference_zero_shot",
                 model_dir: Optional[str] = None, timeout: float = 30.0):
        self.api_url = api_url
        self.model_dir = model_dir
        self.timeout = timeout
        self._sdk_model = None

    def _try_sdk(self, text: str, ref_wav_path: str, prosody: Dict[str, Any]) -> Optional[Tuple[np.ndarray, int]]:
        if importlib.util.find_spec("cosyvoice") is None or not self.model_dir:
            return None
        from cosyvoice.cli.cosyvoice import CosyVoice  # type: ignore
        if self._sdk_model is None:
            self._sdk_model = CosyVoice(self.model_dir)
        chunks = [out["tts_speech"].squeeze().cpu().numpy()
                  for out in self._sdk_model.inference_zero_shot(text, "", ref_wav_path)]
        return np.concatenate(chunks).astype(np.float32), 22050

    def __call__(self, text: str, ref_samples: np.ndarray, ref_sr: int, prosody: Dict[str, Any]) -> Tuple[np.ndarray, int]:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
            ref_path = tf.name
        try:
            sf.write(ref_path, np.asarray(ref_samples, dtype=np.float32), ref_sr)
            sdk_res = self._try_sdk(text, ref_path, prosody)
            if sdk_res is not None:
                return sdk_res
            # Fallback to local CosyVoice HTTP service
            boundary = "----M320CosyVoiceBoundary"
            with open(ref_path, "rb") as rf:
                ref_bytes = rf.read()
            parts = [
                f"--{boundary}\r\nContent-Disposition: form-data; name=\"tts_text\"\r\n\r\n{text}\r\n".encode(),
                f"--{boundary}\r\nContent-Disposition: form-data; name=\"prompt_text\"\r\n\r\n\r\n".encode(),
                (
                    f"--{boundary}\r\nContent-Disposition: form-data; name=\"prompt_wav\"; "
                    f"filename=\"ref.wav\"\r\nContent-Type: audio/wav\r\n\r\n"
                ).encode() + ref_bytes + f"\r\n--{boundary}--\r\n".encode(),
            ]
            req = urllib.request.Request(
                self.api_url,
                data=b"".join(parts),
                headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
            )
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    wav_data, sr = sf.read(io.BytesIO(resp.read()), dtype="float32")
                    return wav_data, int(sr)
            except Exception as exc:
                raise BackendUnavailable(
                    f"CosyVoice backend unavailable (SDK not installed & HTTP {self.api_url} unreachable): {exc}"
                ) from exc
        finally:
            if os.path.exists(ref_path):
                os.unlink(ref_path)


class F5TTSBackend:
    """F5-TTS zero-shot voice-cloning backend (fail-closed when f5_tts is absent)."""

    def __init__(self, model_name: str = "F5-TTS"):
        self.model_name = model_name
        self._api = None

    def _ensure_loaded(self) -> None:
        if self._api is not None:
            return
        try:
            from f5_tts.api import F5TTS  # type: ignore
        except ImportError as exc:
            raise BackendUnavailable(
                "F5-TTS backend unavailable: install `f5-tts` first (pip install f5-tts)."
            ) from exc
        self._api = F5TTS(model_type=self.model_name)

    def __call__(self, text: str, ref_samples: np.ndarray, ref_sr: int, prosody: Dict[str, Any]) -> Tuple[np.ndarray, int]:
        self._ensure_loaded()
        speed = float(np.clip(prosody.get("target_rate_syl_per_s", 4.0) / 4.0, 0.75, 1.35))
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
            ref_path = tf.name
        try:
            sf.write(ref_path, np.asarray(ref_samples, dtype=np.float32), ref_sr)
            wav, sr, _ = self._api.infer(ref_file=ref_path, ref_text="", gen_text=text, speed=speed)
            return np.asarray(wav, dtype=np.float32), int(sr)
        finally:
            if os.path.exists(ref_path):
                os.unlink(ref_path)


class EdgeTTSBackend:
    """Microsoft Edge Neural TTS backend (edge_tts) with prosody rate/pitch mapping."""

    def __init__(self, voice: str = "zh-TW-HsiaoYuNeural",
                 transport: Optional[Callable[[str, str, str, str], bytes]] = None):
        self.voice = voice
        self._transport = transport

    @staticmethod
    def format_prosody(prosody: Dict[str, Any]) -> Tuple[str, str]:
        rate_syl = float(prosody.get("target_rate_syl_per_s", 4.0))
        rate_pct = int(np.clip(round((rate_syl / 4.0 - 1.0) * 100), -30, 35))
        f0_scale = float(prosody.get("f0_scale", 1.0))
        pitch_hz = int(np.clip(round((f0_scale - 1.0) * 40), -25, 25))
        return f"{rate_pct:+d}%", f"{pitch_hz:+d}Hz"

    def _synthesize_bytes(self, text: str, rate: str, pitch: str) -> bytes:
        if self._transport is not None:
            return self._transport(text, self.voice, rate, pitch)
        try:
            import edge_tts
        except ImportError as exc:
            raise BackendUnavailable("edge-tts not installed (pip install edge-tts)") from exc

        async def _run() -> bytes:
            comm = edge_tts.Communicate(text, voice=self.voice, rate=rate, pitch=pitch)
            chunks = []
            async for chunk in comm.stream():
                if chunk.get("type") == "audio":
                    chunks.append(chunk["data"])
            return b"".join(chunks)

        try:
            return asyncio.run(_run())
        except Exception as exc:
            raise BackendUnavailable(f"EdgeTTS synthesis failed: {exc}") from exc

    def __call__(self, text: str, ref_samples: np.ndarray, ref_sr: int, prosody: Dict[str, Any]) -> Tuple[np.ndarray, int]:
        rate, pitch = self.format_prosody(prosody)
        raw_audio = self._synthesize_bytes(text, rate, pitch)
        if not raw_audio:
            raise BackendUnavailable("EdgeTTS returned empty audio stream")
        # Try direct decode via soundfile (handles WAV/OGG/FLAC/MP3 if libsndfile supports it)
        try:
            data, sr = sf.read(io.BytesIO(raw_audio), dtype="float32")
            if data.ndim > 1:
                data = data.mean(axis=1)
            return data.astype(np.float32), int(sr)
        except Exception:
            # Decode MP3 via ffmpeg to WAV in memory
            proc = subprocess.run(
                ["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", "pipe:0", "-f", "wav", "pipe:1"],
                input=raw_audio,
                capture_output=True,
                timeout=30,
            )
            if proc.returncode != 0 or not proc.stdout:
                raise BackendUnavailable(f"Failed to decode EdgeTTS audio stream: {proc.stderr.decode(errors='replace')}")
            data, sr = sf.read(io.BytesIO(proc.stdout), dtype="float32")
            if data.ndim > 1:
                data = data.mean(axis=1)
            return data.astype(np.float32), int(sr)


# ------------------------------------------------------------------ Factories
def create_voiceprint_backend(name: str = "mfcc_delta") -> Callable[[np.ndarray, int], np.ndarray]:
    key = name.lower().strip()
    if key == "ecapa_tdnn":
        return ECAPATDNNEmbedder()
    if key == "pyannote":
        return PyAnnoteEmbedder()
    if key == "mfcc_delta":
        return MFCCDeltaEmbedder()
    raise ValueError(f"Unknown voiceprint backend: {name}")


def create_tts_backend(name: str = "edge_tts", **kwargs: Any) -> Callable:
    key = name.lower().strip()
    if key == "cosyvoice":
        return CosyVoiceTTSBackend(**kwargs)
    if key == "f5_tts":
        return F5TTSBackend(**kwargs)
    if key == "edge_tts":
        return EdgeTTSBackend(**kwargs)
    raise ValueError(f"Unknown TTS backend: {name}")
