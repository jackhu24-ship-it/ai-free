import os, sys, tempfile, unittest, json
from unittest import mock
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src", "engine"))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
import m320_runner  # noqa: E402
from m320_runner import VramFuseTripped  # noqa: E402
from m320_ss_runner import M320SSContextEngine, PersistentContextMemory, count_syllables  # noqa: E402
from kernels import triton_ss_viseme_register as K  # noqa: E402

RANKS = {"Junior": 1, "Boss": 5}


def seg(i, sp, li, text="Status is nominal.", **kw):
    d = {"start_ms": i * 2000, "end_ms": i * 2000 + 1800, "speaker": sp, "listener": li, "text": text}
    d.update(kw)
    return d


def script(n=50):
    return [seg(i, "Junior", "Boss") if i % 2 == 0 else seg(i, "Boss", "Junior") for i in range(n)]


class SSClosure(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.audit = os.path.join(self.tmp, "audit")
        self.work = os.path.join(self.tmp, "work")
        self.mem_path = os.path.join(self.tmp, "graph.json")

    def eng(self, **kw):
        return M320SSContextEngine(memory=PersistentContextMemory(self.mem_path), work_dir=self.work, **kw)

    def test1_kernel_math(self):
        row, h = [[0.0, 0.0]], [1.0, 0.0]
        up = K.ss_register_py(row, [1.0], [0.0], [9], [1, 1], h)[0][0]
        self.assertAlmostEqual(up, 1.50)
        down = K.ss_register_py(row, [-1.0], [0.0], [9], [1, 1], h)[0][0]
        self.assertAlmostEqual(down, -1.50)
        irony = K.ss_register_py(row, [1.0], [0.9], [9], [1, 1], h)[0][0]
        self.assertAlmostEqual(irony, 0.60)                       # damping relaxed to 40%
        over = K.ss_register_py(row, [1.0], [0.0], [2], [5, 1], h)[0][0]
        self.assertAlmostEqual(over, 1.50 - K.VISEME_PENALTY * 9)  # (5-2)^2 penalty

    def test2_latency_reported_gated_on_triton(self):
        us = K.measure_latency_us(500)
        print(f"[ss latency] {K.backend_name()} {us:.2f} us/row")
        if K.HAS_TRITON:
            self.assertLessEqual(us, 1.15)

    def test3_irony_flagged_within_quota(self):
        data = script(50)
        for i in (4, 10, 20):
            data[i].update(acoustic_f0_hz=280.0, visual_distance_m=3.0)
        res = self.eng().run(data, self.audit, ranks=RANKS)
        reasons = {s["seg_id"]: s["gate_reason"] for s in res["segments"] if s["needs_human_gate"]}
        self.assertLessEqual(len(reasons), 4)
        self.assertEqual(set(reasons), {4, 10, 20})
        self.assertTrue(all(r == "SARCASM_OR_POWER_SHIFT" for r in reasons.values()))

    def test4_cross_episode_memory_and_evolution(self):
        self.eng(episode="ep01").run(script(4), self.audit, ranks=RANKS)
        e2 = self.eng(episode="ep02")                      # new process, no ranks: relies on memory
        e2.run(script(4), self.audit)
        self.assertEqual(e2.context_graph["pair_register"]["Junior->Boss"], "HONORIFIC_STRICT")
        e3 = self.eng(episode="ep03")                      # relationship evolves to peers
        e3.run(script(4), self.audit, ranks={"Junior": 3, "Boss": 3})
        self.assertEqual(e3.context_graph["pair_register"]["Junior->Boss"], "NEUTRAL")
        hist = PersistentContextMemory(self.mem_path).rel("Junior->Boss")["history"]
        self.assertEqual([h["episode"] for h in hist], ["ep01", "ep03"])

    def test5_human_delta_feedback_pins_and_persists(self):
        e = self.eng()
        e.run(script(10), self.audit, ranks=RANKS)
        # rebuild segs (run wipes work dir only; segments live in result)
        segs = e._phase1_ingress(script(10))
        e._phase2_pass1_global(segs, RANKS)
        e._phase3_pass2_translate(segs)
        out = e.apply_human_delta_feedback("Junior", "Boss", "CASUAL_BANMAL", segs)
        for s in out:
            want = "CASUAL_BANMAL" if s.speaker == "Junior" else "CASUAL_BANMAL"  # Boss->Junior is casual anyway
            self.assertEqual(s.register, want)
        pinned = PersistentContextMemory(self.mem_path).rel("Junior->Boss")["pinned_register"]
        self.assertEqual(pinned, "CASUAL_BANMAL")
        e2 = self.eng(episode="ep09")                       # pin survives, beats ranks
        e2.run(script(4), self.audit, ranks=RANKS)
        self.assertEqual(e2.context_graph["pair_register"]["Junior->Boss"], "CASUAL_BANMAL")
        with self.assertRaises(ValueError):
            e.apply_human_delta_feedback("Junior", "Boss", "bogus", segs)
        m_run = m320_runner.shutil if hasattr(m320_runner, "shutil") else None  # noqa: F841

    def test6_ascii_28_and_syllable_overrun(self):
        data = script(25, ) if False else script(25)
        data[6]["text"] = "Unquestionably extraordinary communication infrastructure"
        data[6]["max_syllables"] = 4
        data[7]["text"] = "Ready \u6e96\u5099\u5c31\u7dd2"
        res = self.eng(official_ascii_only=True).run(data, self.audit, ranks=RANKS)
        self.assertGreater(res["segments"][6]["syllable_overrun"], 0)
        self.assertTrue(res["segments"][6]["needs_human_gate"])
        self.assertEqual(res["segments"][6]["gate_reason"], "VISEME_OVERRUN")
        res["srt"].encode("ascii")
        for line in res["srt"].splitlines():
            if "-->" not in line and not line.strip().isdigit():
                self.assertLessEqual(len(line), 28)
        self.assertGreaterEqual(count_syllables("communication"), 4)

    def test7_three_pass_zdr_really_overwrites(self):
        seen = []
        real_remove = os.remove

        def spy(p):
            with open(p, "rb") as f:
                seen.append(f.read())
            real_remove(p)
        with mock.patch.object(m320_runner.os, "remove", spy):
            res = self.eng().run(script(6), self.audit, ranks=RANKS)
        self.assertTrue(seen and all(set(b) <= {0} for b in seen))   # last pass 0x00 before unlink
        self.assertEqual(res["zdr"]["passes"], "0xAA->0x55->0x00")
        self.assertEqual(res["zdr"]["residual_bytes"], 0)
        self.assertFalse(os.path.exists(self.work))

    def test8_vram_cap_42(self):
        with self.assertRaises(VramFuseTripped):
            self.eng(vram_probe=lambda: 43.0).run(script(4), self.audit, ranks=RANKS)
        self.assertFalse(os.path.exists(self.work))


if __name__ == "__main__":
    unittest.main(verbosity=2)
