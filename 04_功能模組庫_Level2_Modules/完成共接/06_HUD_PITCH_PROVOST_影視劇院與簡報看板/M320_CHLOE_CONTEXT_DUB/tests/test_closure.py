import os, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src", "engine"))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
from m320_runner import M320ChloeContextRunner, VramFuseTripped, wrap_lines  # noqa: E402
from kernels.triton_register_damping import (register_damping, measure_latency_us,  # noqa: E402
                                              backend_name, HAS_TRITON)


def script(n=50):
    rows = []
    for i in range(n):
        rows.append({"start_ms": i * 2000, "end_ms": i * 2000 + 1800,
                     "speaker": "Intern" if i % 2 else "Captain",
                     "listener": "Captain" if i % 2 else "Engineer",
                     "text": "The ASIL-D Rust kernel passes."})
    return rows


class Closure(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.audit = os.path.join(self.tmp, "audit")
        self.work = os.path.join(self.tmp, "work")

    def test1_damping_direction(self):
        out = register_damping([[0.0, 0.0]], [1], [5], [1.0, 0.0])      # honorific
        self.assertAlmostEqual(out[0][0], 1.35)
        out = register_damping([[0.0, 0.0]], [5], [1], [1.0, 0.0])      # casual
        self.assertAlmostEqual(out[0][0], -1.35)

    def test2_latency_reported_and_gated_on_triton(self):
        us = measure_latency_us(500)
        print(f"[latency] backend={backend_name()} {us:.2f} us/row")
        if HAS_TRITON:
            self.assertLessEqual(us, 1.85)

    def test3_vram_fuse(self):
        r = M320ChloeContextRunner(self.work, vram_probe=lambda: 51.0)
        with self.assertRaises(VramFuseTripped):
            r.run(script(5), self.audit, ranks={"Captain": 5, "Engineer": 2, "Intern": 1})
        self.assertFalse(os.path.exists(self.work))  # ZDR ran even on fuse trip

    def test4_zdr_zero_residual(self):
        r = M320ChloeContextRunner(self.work)
        res = r.run(script(10), self.audit)
        self.assertEqual(res["zdr"]["status"], "ZDR_VERIFIED")
        self.assertEqual(res["zdr"]["residual_bytes"], 0)
        self.assertFalse(os.path.exists(self.work))

    def test5_human_gate_cap_and_ascii_and_width(self):
        data = script(50)
        for i in (3, 9, 17, 25, 33, 41, 47):
            data[i]["text"] = "Is that a pun, sir?"
        r = M320ChloeContextRunner(self.work, official_ascii_only=True)
        res = r.run(data, self.audit, ranks={"Captain": 5, "Engineer": 2, "Intern": 1})
        self.assertLessEqual(len(res["gated_ids"]), int(50 * 0.08))
        for s in res["segments"]:
            s["translated_text"].encode("ascii")
        for line in res["srt"].splitlines():
            if "-->" not in line and not line.strip().isdigit():
                self.assertLessEqual(len(line), 28)
        self.assertEqual(wrap_lines("a" * 60)[0], "a" * 28)


class RouteAndScenarios(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def _run(self, name, segs, **kw):
        sys.path.insert(0, os.path.join(HERE, "..", "src", "engine"))
        from hud_m320_route import run_one_click
        return run_one_click(name, segs, audit_dir=os.path.join(self.tmp, "a"),
                             work_dir=os.path.join(self.tmp, "w"), **kw)

    def _fd(self, n=25, text="Are we testing the board today?"):
        return [{"start_ms": i * 2500, "end_ms": i * 2500 + 2000,
                 "speaker": "Daughter_10yo" if i % 2 == 0 else "Father_40yo",
                 "listener": "Father_40yo" if i % 2 == 0 else "Daughter_10yo",
                 "text": text} for i in range(n)]

    def test6_hierarchy_registers(self):
        r = M320ChloeContextRunner(os.path.join(self.tmp, "w"))
        r.run(self._fd(4), os.path.join(self.tmp, "a"), ranks={"Father_40yo": 5, "Daughter_10yo": 1})
        pr = r.context_graph["pair_register"]
        self.assertEqual(pr["Daughter_10yo->Father_40yo"], "HONORIFIC_STRICT")
        self.assertEqual(pr["Father_40yo->Daughter_10yo"], "CASUAL_BANMAL")

    def test7_hud_route_green_and_ascii(self):
        segs = self._fd(25, "System ready \u7cfb\u7d71\u6e96\u5099\u5c31\u7dd2")
        out = self._run("demo_01", segs, ranks={"Father_40yo": 5, "Daughter_10yo": 1})
        self.assertEqual(out["hud_border_led"], "GREEN_SOLID")
        out["srt"].encode("ascii")
        self.assertEqual(out["zdr_status"], "ZDR_VERIFIED")

    def test8_overflow_is_surfaced_not_hidden(self):
        segs = self._fd(25, "Is that a pun, sir?")        # every line risky, quota = 2
        out = self._run("demo_02", segs)
        self.assertLessEqual(len(out["human_gate_amber_queue"]), 2)
        self.assertGreater(out["unreviewed_overflow"], 0)
        self.assertEqual(out["hud_border_led"], "AMBER_PULSE")

    def test9_project_name_traversal_rejected(self):
        with self.assertRaises(ValueError):
            self._run("..\\..\\evil", self._fd(2))


class ContextInvariant(unittest.TestCase):
    def test10_no_translation_without_pass1(self):
        from m320_runner import ContextMissing
        tmp = tempfile.mkdtemp()
        r = M320ChloeContextRunner(os.path.join(tmp, "w"))
        segs = r._phase1_ingress(script(3))
        with self.assertRaises(ContextMissing):
            r._phase3_pass2_translate(segs)          # Pass-1 skipped
        with self.assertRaises(ContextMissing):
            r.run(script(1), os.path.join(tmp, "a"))  # lone sentence, no context

if __name__ == "__main__":
    unittest.main(verbosity=2)


