"""Tests for M320 External Voiceprint & Voice-Cloning TTS Backends."""
from __future__ import annotations

import io
import os
import sys
import tempfile
import unittest

import numpy as np
import soundfile as sf

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src", "engine"))
from external_backends import (  # noqa: E402
    CosyVoiceTTSBackend,
    ECAPATDNNEmbedder,
    EdgeTTSBackend,
    F5TTSBackend,
    MFCCDeltaEmbedder,
    PyAnnoteEmbedder,
    create_tts_backend,
    create_voiceprint_backend,
    probe_external_backends,
)
from m320_ss_plus import BackendUnavailable, SpeakerCue, SpeakerResolver, TTSDubber, cosine, extract_reference  # noqa: E402
from m320_ss_runner import SSSegment  # noqa: E402


def _synth_voice(f0: float, sr: int = 16000, dur: float = 2.0) -> np.ndarray:
    t = np.linspace(0, dur, int(sr * dur), endpoint=False)
    sig = (
        0.5 * np.sin(2 * np.pi * f0 * t)
        + 0.3 * np.sin(2 * np.pi * (2.0 * f0) * t)
        + 0.15 * np.sin(2 * np.pi * (3.5 * f0) * t)
    )
    return (sig * 0.4).astype(np.float32)


class TestExternalBackends(unittest.TestCase):
    def test_probe_reports_all_backends(self):
        info = probe_external_backends()
        self.assertIn("ecapa_tdnn", info["voiceprint"])
        self.assertIn("pyannote", info["voiceprint"])
        self.assertTrue(info["voiceprint"]["mfcc_delta"]["available"])
        self.assertIn("cosyvoice", info["tts"])
        self.assertIn("f5_tts", info["tts"])
        self.assertIn("edge_tts", info["tts"])

    def test_uninstalled_backends_fail_closed(self):
        wav = _synth_voice(180.0, dur=0.5)
        with self.assertRaises(BackendUnavailable):
            ECAPATDNNEmbedder()(wav, 16000)
        with self.assertRaises(BackendUnavailable):
            PyAnnoteEmbedder()(wav, 16000)
        with self.assertRaises(BackendUnavailable):
            F5TTSBackend()("hello", wav, 16000, {"target_rate_syl_per_s": 4.0})
        with self.assertRaises(BackendUnavailable):
            CosyVoiceTTSBackend(api_url="http://127.0.0.1:59999/unreachable", timeout=0.5)(
                "hello", wav, 16000, {"target_rate_syl_per_s": 4.0}
            )

    def test_mfcc_delta_embedder_discriminates_speakers_and_resolves_offscreen(self):
        emb_fn = create_voiceprint_backend("mfcc_delta")
        alice_a = emb_fn(_synth_voice(240.0, dur=2.0), 16000)
        alice_b = emb_fn(_synth_voice(242.0, dur=2.0), 16000)
        bob = emb_fn(_synth_voice(110.0, dur=2.0), 16000)
        self.assertGreater(cosine(alice_a, alice_b), 0.90)
        self.assertLess(cosine(alice_a, bob), 0.80)

        resolver = SpeakerResolver({"Alice": alice_a, "Bob": bob}, {"f1": "Alice", "f2": "Bob"})
        res_off = resolver.resolve(SpeakerCue(embedding=alice_b, active_faces=set()))
        self.assertEqual(res_off["speaker"], "Alice")
        self.assertEqual(res_off["source"], "voiceprint_offscreen")
        self.assertFalse(res_off["needs_review"])

    def test_edge_tts_backend_with_dubber_produces_mixed_wav(self):
        rate, pitch = EdgeTTSBackend.format_prosody({"target_rate_syl_per_s": 4.8, "f0_scale": 1.1})
        self.assertEqual(rate, "+20%")
        self.assertEqual(pitch, "+4Hz")

        def _mock_transport(text: str, voice: str, r: str, p: str) -> bytes:
            buf = io.BytesIO()
            sf.write(buf, _synth_voice(220.0, sr=16000, dur=1.0), 16000, format="WAV")
            return buf.getvalue()

        backend = create_tts_backend("edge_tts", voice="zh-TW-HsiaoYuNeural", transport=_mock_transport)
        dubber = TTSDubber(backend=backend, tolerance=0.20)
        seg = SSSegment(seg_id=1, start_ms=0, end_ms=1000, speaker="Alice", listener="Bob",
                        source_text="Hello there", translated_text="你好呀")
        ref = extract_reference(_synth_voice(220.0, sr=16000, dur=3.5), 16000)
        with tempfile.TemporaryDirectory() as td:
            out_wav = os.path.join(td, "dub_mix.wav")
            res = dubber.dub([seg], ref, 16000, out_wav)
            self.assertTrue(os.path.exists(out_wav))
            self.assertEqual(res["timing_failures"], [])
            mix, sr = sf.read(out_wav)
            self.assertEqual(sr, 16000)
            self.assertGreater(float(np.abs(mix).max()), 0.05)


if __name__ == "__main__":
    unittest.main()
