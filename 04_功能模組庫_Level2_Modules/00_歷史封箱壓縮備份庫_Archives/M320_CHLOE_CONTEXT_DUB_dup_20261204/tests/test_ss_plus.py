import os, sys, tempfile, unittest
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src", "engine"))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
from m320_ss_plus import (SpectralEmbedder, SpeakerResolver, SpeakerCue, extract_reference, TTSDubber,  # noqa: E402
                          BackendUnavailable, choose_subtitle_zone, ShadowCritic, run_plus, cosine, prosody_plan)
from m320_ss_runner import M320SSContextEngine, PersistentContextMemory  # noqa: E402

SR = 16000


def voice(f0, secs=1.5, seed=0):
    t = np.arange(int(SR * secs)) / SR
    rng = np.random.default_rng(seed)
    x = sum(np.sin(2 * np.pi * f0 * k * t) / k for k in range(1, 12))
    return (0.2 * x / np.abs(x).max() + 0.005 * rng.standard_normal(len(t))).astype(np.float32)


def bow(text):  # test-only embedding: hashed bag of words
    v = np.zeros(64)
    for w in text.lower().replace(",", "").replace(".", "").split():
        v[hash(w) % 64] += 1
    return v


class Gears(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        emb = SpectralEmbedder()
        self.emb = emb
        self.enr = {"Father": emb(voice(110), SR), "Daughter": emb(voice(300, seed=1), SR)}
        self.res = SpeakerResolver(self.enr, {"f1": "Father", "f2": "Daughter"})

    def test1_speaker_resolution(self):
        fv = self.emb(voice(110, seed=5), SR)
        dv = self.emb(voice(300, seed=6), SR)
        self.assertLess(cosine(self.enr["Father"], self.enr["Daughter"]), 0.5)
        r = self.res.resolve(SpeakerCue(fv, {"f1"}))
        self.assertEqual((r["speaker"], r["source"], r["needs_review"]), ("Father", "voiceprint+face", False))
        r = self.res.resolve(SpeakerCue(dv, set()))                      # off-screen voice
        self.assertEqual((r["speaker"], r["source"], r["needs_review"]), ("Daughter", "voiceprint_offscreen", False))
        r = self.res.resolve(SpeakerCue(fv, {"f2"}))                     # voice and mouth disagree
        self.assertEqual((r["source"], r["needs_review"]), ("CONFLICT", True))
        r = self.res.resolve(SpeakerCue(self.emb(voice(700, seed=9), SR), set()))
        self.assertEqual((r["speaker"], r["needs_review"]), ("UNKNOWN", True))
        r = self.res.resolve(SpeakerCue(fv, {"f1", "f2"}))               # two moving mouths: face is ambiguous
        self.assertEqual(r["source"], "voiceprint_offscreen")

    def test2_reference_extraction_avoids_silence_and_clipping(self):
        sil = np.zeros(SR * 4, dtype=np.float32)
        clip = np.clip(voice(150, 3) * 10, -1, 1)
        good = voice(150, 3.2)
        x = np.concatenate([sil, clip, sil, good, sil])
        ref = extract_reference(x, SR, 3.0)
        start = ref["start_s"]
        self.assertGreaterEqual(start, 4 + 3 + 4 - 0.3)                  # inside the clean segment
        self.assertAlmostEqual(len(ref["samples"]) / SR, 3.0, places=1)

    def test3_dubbing_timeline_and_flags(self):
        eng = M320SSContextEngine(memory=PersistentContextMemory(os.path.join(self.tmp, "g.json")),
                                  work_dir=os.path.join(self.tmp, "w"))
        data = [{"start_ms": 0, "end_ms": 2000, "speaker": "Father", "listener": "Daughter", "text": "Good morning."},
                {"start_ms": 3000, "end_ms": 4000, "speaker": "Daughter", "listener": "Father", "text": "Hi there dad."}]
        segs = eng._phase1_ingress(data)
        eng._phase2_pass1_global(segs, {"Father": 5, "Daughter": 1})
        eng._phase3_pass2_translate(segs)
        durs = {"Good morning.": 2.0, "Hi there dad.": 2.0}                # second clip is 2x too long
        backend = lambda text, ref, rsr, pros: (np.full(int(durs[text] * SR), 0.1, np.float32), SR)  # noqa: E731
        ref = extract_reference(voice(150, 4), SR)
        out = TTSDubber(backend).dub(segs, ref, SR, os.path.join(self.tmp, "mix.wav"))
        self.assertEqual(out["timing_failures"], [1])
        import soundfile as sf
        mix, sr = sf.read(out["wav"])
        self.assertGreater(abs(mix[int(0.5 * sr)]), 0.05)
        self.assertEqual(mix[int(2.5 * sr)], 0.0)                          # gap preserved
        self.assertGreater(abs(mix[int(3.5 * sr)]), 0.05)
        with self.assertRaises(BackendUnavailable):
            TTSDubber(None).dub(segs, ref, SR, os.path.join(self.tmp, "x.wav"))
        self.assertGreater(prosody_plan(segs[0])["target_rate_syl_per_s"], 0)

    def test4_safe_zone(self):
        rng = np.random.default_rng(0)
        clean = np.full((1080, 1920), 40, np.uint8)
        busy = clean.copy()
        busy[920:, :] = rng.integers(0, 255, (160, 1920), dtype=np.uint8)   # dense dashboard at the bottom
        both = busy.copy()
        both[:160, :] = rng.integers(0, 255, (160, 1920), dtype=np.uint8)
        self.assertEqual(choose_subtitle_zone(clean)["zone"], "BOTTOM")
        self.assertEqual(choose_subtitle_zone(busy)["zone"], "TOP")
        self.assertEqual(choose_subtitle_zone(both)["zone"], "BUSY_BOTH")

    def test5_shadow_critic_threshold(self):
        bt = {"Meet me at noon.": "Meet me at noon.", "Let's table this.": "Let's put this on the furniture."}
        c = ShadowCritic(lambda t: bt[t], bow, 0.90)
        self.assertFalse(c.review("Meet me at noon.", "Meet me at noon.")["disagree"])
        self.assertTrue(c.review("Let's postpone this discussion.", "Let's table this.")["disagree"])

    def test6_pipeline_end_to_end(self):
        eng = M320SSContextEngine(memory=PersistentContextMemory(os.path.join(self.tmp, "g.json")),
                                  work_dir=os.path.join(self.tmp, "w"))
        n = 50
        data = [{"start_ms": i * 2000, "end_ms": i * 2000 + 1800, "speaker": "?", "listener": "Boss",
                 "text": "Status is nominal."} for i in range(n)]
        fv = self.emb(voice(110, seed=2), SR)
        cues = [SpeakerCue(fv, {"f1"}) for _ in range(n)]
        cues[5] = SpeakerCue(fv, {"f2"})                                   # conflict -> must be gated
        data[9]["text"] = "Let's table this."
        bt = {"Status is nominal.": "Status is nominal.", "Let's table this.": "Put it on the furniture."}
        critic = ShadowCritic(lambda t: bt[t], bow, 0.90)
        frames = lambda s: np.full((1080, 1920), 40, np.uint8)  # noqa: E731
        rep = run_plus(eng, data, os.path.join(self.tmp, "a"), os.path.join(self.tmp, "out"),
                       ranks={"Father": 5, "Boss": 3}, resolver=self.res, cues=cues,
                       frame_provider=frames, critic=critic)
        # data[9] source text equals translated text in the identity stub; critic compares source vs back-translation
        self.assertIn(5, rep["gated_ids"])
        self.assertIn(9, rep["gated_ids"])
        self.assertEqual(rep["reasons"][5], "SPEAKER_CONFLICT")
        self.assertEqual(rep["reasons"][9], "SHADOW_DISAGREE")
        self.assertFalse(rep["over_cap"])
        self.assertEqual(rep["zdr"]["residual_bytes"], 0)
        self.assertTrue(os.path.exists(os.path.join(self.tmp, "out", "out.srt")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
