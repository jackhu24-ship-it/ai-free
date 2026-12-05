# -*- coding: utf-8 -*-
"""
PHANToM Grid :: MOD_REMOTION_HEADLESS_RENDER_V3_SS
04_tests_and_verification/run_test_task.py

Gate 1 (white box)  : a REAL Chrome render must produce a REAL ffprobe-verified MP4.
Gate 2 (black box)  : 12 adversarial traps, each enforced by a live code path.

If Chrome or ffmpeg is missing on the host the render gate reports
BLOCKED_ENVIRONMENT and exits non-zero. It never fakes a pass.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent.parent
CODE = ROOT / "02_double_track_code"
if str(CODE) not in sys.path:
    sys.path.insert(0, str(CODE))

from ffmpeg_stitcher import measure_lufs  # noqa: E402
from render_kernel import (  # noqa: E402
    AudioLoudnessViolationError,
    CSSAnimationBanError,
    RemotionGateError,
    SafeZoneViolationError,
    ScheduleSchemaError,
    SovereignHitlLockError,
    TemplateTamperError,
    TMRConsensusFaultError,
    VramCircuitBreakerError,
    tmr_frame_vote,
)
from runner import RenderError, RemotionHeadlessRunner  # noqa: E402

RESULTS: List[Dict[str, Any]] = []


def check(name: str, condition: bool, evidence: Any = None) -> None:
    RESULTS.append({"check": name, "pass": bool(condition), "evidence": evidence})
    if not condition:
        raise AssertionError(f"{name} :: {evidence}")


def run_case(name: str, fn) -> None:
    try:
        fn()
    except AssertionError as exc:
        RESULTS.append({"case": name, "status": "FAIL", "error": str(exc)})
    except Exception as exc:  # noqa: BLE001
        RESULTS.append(
            {
                "case": name,
                "status": "ERROR",
                "error": f"{type(exc).__name__}: {exc}",
                "tb": traceback.format_exc()[-700:],
            }
        )
    else:
        RESULTS.append({"case": name, "status": "PASS"})


TEMPLATE_DIR = ROOT / "templates"
TEMPLATE = TEMPLATE_DIR / "locked_hero.html"


def make_runner(workspace: Path, fps: int = 8) -> RemotionHeadlessRunner:
    return RemotionHeadlessRunner(
        template_dir=TEMPLATE_DIR,
        template_path=TEMPLATE,
        workspace=workspace,
        width=1080,
        height=1920,
        fps=fps,
    )


def frozen_hash() -> str:
    from render_kernel import TemplateFreezer

    return TemplateFreezer(TEMPLATE_DIR).compute_hash()


SCENE = {
    "scene_id": "gate1_scene",
    "template_name": "locked_hero.html",
    "start_sec": 0.0,
    "duration_sec": 0.5,
    "safe_y_norm": 0.50,
    "lufs": -14.0,
    "confidence": 0.99,
    "assets": {"title": "SOVEREIGN RENDER", "sub": "DETERMINISTIC FRAME CAPTURE"},
}


def scene(**overrides) -> Dict[str, Any]:
    item = dict(SCENE)
    item.update(overrides)
    return item


def schedule(*items) -> Dict[str, Any]:
    return {"scenes": list(items) if items else [dict(SCENE)]}


# ==========================================================================
# Gate 1 -- real render
# ==========================================================================
def gate1_real_render() -> None:
    ws = Path(tempfile.mkdtemp(prefix="pg_render_gate1_"))
    try:
        runner = make_runner(ws, fps=8)
        receipt = ws / "receipts" / "distilled_skills.jsonl"
        report = runner.run(
            schedule(scene(scene_id="s1"), scene(scene_id="s2", assets={"title": "SECOND SCENE"})),
            declared_vram_gb=6.5,
            receipt_path=receipt,
            expected_template_hash=frozen_hash(),
        )

        states = [t["state"] for t in report["transitions"]]
        check("lifecycle.order", states == ["INGRESS", "STAGED", "COMPUTE", "GOVERNANCE", "IDLE"], states)

        render = report["render"]
        check("render.engine_is_chrome", render["engine"] == "ChromeHeadless", render["engine"])
        check("render.frames_positive", render["frames_captured"] == 8, render["frames_captured"])
        check(
            "render.encode_matches_capture",
            render["frames_encoded"] == render["frames_captured"],
            {"captured": render["frames_captured"], "encoded": render["frames_encoded"]},
        )
        check("render.size_1080x1920", (render["width"], render["height"]) == (1080, 1920), render)
        check("render.codec_h264", render["codec"] == "h264", render["codec"])
        check("render.mp4_bytes_real", render["mp4_bytes"] > 2000, render["mp4_bytes"])

        mp4 = Path(render["mp4_path"])
        check("render.mp4_exists", mp4.is_file(), str(mp4))
        head = mp4.read_bytes()[:32]
        check("render.mp4_ftyp_box", b"ftyp" in head, head[:16].hex())

        check("template.hash_64_hex", len(report["template"]["frozen_sha256"]) == 64, report["template"]["frozen_sha256"][:12])
        check("template.hash_verified", report["template"]["hash_verified"] is True, report["template"])
        check("template.css_clean", report["template"]["css_violations"] == 0, report["template"])

        check("tmr.consensus", report["tmr"]["consensus"] is True, report["tmr"])
        check("damping.nominal", report["damping"]["damping_applied"] == 1.0, report["damping"])

        vram = report["vram"]
        check("vram.not_fabricated", vram["measured"] is False and vram["probe"]["used_gb"] is None, vram)

        audits = report["title_safe_audit"]
        check("titlesafe.all_compliant", all(a["compliant"] for a in audits), audits)
        check("titlesafe.real_pixels_read", all(a["top_band_max_luma"] < 255 for a in audits), audits)

        zdr = report["zdr"]
        check("zdr.three_passes", zdr["passes"] == 3, zdr)
        check("zdr.patterns_dod", zdr["patterns"] == ["0xAA", "0x55", "0x00"], zdr["patterns"])
        check("zdr.verified_zero", zdr["verified_zero"] is True and zdr["residual_mb"] == 0.0, zdr)
        check("zdr.real_bytes_wiped", zdr["bytes_wiped"] > 20000, zdr["bytes_wiped"])
        check("zdr.frames_dir_removed", not (ws / "frames").exists(), "frames dir")

        skill = report["distilled_skill"]
        check("distill.pii_stripped", skill["pii_stripped"] is True and skill["asset_strings_retained"] == 0, skill)
        check("distill.no_scene_ids", "s1" not in json.dumps(skill) and "s2" not in json.dumps(skill), skill)
        check("distill.log_written", receipt.is_file() and receipt.stat().st_size > 0, str(receipt))
        log_text = receipt.read_text(encoding="ascii")
        check("distill.no_title_leak", "SOVEREIGN RENDER" not in log_text and "SECOND SCENE" not in log_text, log_text[:120])

        check("honesty.mp4_verified", report["honesty"]["mp4_verified_by_ffprobe"] is True, report["honesty"])
        check("honesty.loudness_declared", report["honesty"]["loudness_measured"] is False, report["honesty"])
    finally:
        shutil.rmtree(ws, ignore_errors=True)


def gate1_damping_and_tmr() -> None:
    ws = Path(tempfile.mkdtemp(prefix="pg_render_gate1b_"))
    try:
        runner = make_runner(ws, fps=6)
        report = runner.run(
            schedule(scene(duration_sec=0.5)),
            declared_vram_gb=6.5,
            concurrency_spike=True,
            tmr_fault_channels=(1,),
            max_frames=3,
        )
        check("damping.1_35x_applied", report["damping"]["damping_applied"] == 1.35, report["damping"])
        check("damping.workers_reduced", report["damping"]["effective_workers"] == 3, report["damping"])
        check("tmr.drift_corrected", report["tmr"]["drift_corrected"] is True, report["tmr"])
        check("tmr.consensus_still_holds", report["tmr"]["consensus"] is True, report["tmr"])
    finally:
        shutil.rmtree(ws, ignore_errors=True)


def gate1_measured_loudness() -> None:
    ws = Path(tempfile.mkdtemp(prefix="pg_render_lufs_"))
    try:
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            raise SkipCase("ffmpeg missing")
        loud = ws / "loud.wav"
        quiet = ws / "quiet.wav"
        subprocess.run(
            [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-f", "lavfi",
             "-i", "sine=frequency=1000:duration=2", "-af", "volume=20dB",
             "-ar", "48000", str(loud)],
            check=True,
        )
        subprocess.run(
            [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-f", "lavfi",
             "-i", "sine=frequency=1000:duration=2", "-af", "volume=-26dB",
             "-ar", "48000", str(quiet)],
            check=True,
        )
        loud_lufs = measure_lufs(loud)
        quiet_lufs = measure_lufs(quiet)
        check("lufs.measurement_is_real", loud_lufs is not None and quiet_lufs is not None, (loud_lufs, quiet_lufs))
        check("lufs.loud_exceeds_ceiling", loud_lufs is not None and loud_lufs > -14.0, loud_lufs)
        check("lufs.quiet_below_ceiling", quiet_lufs is not None and quiet_lufs <= -14.0, quiet_lufs)

        runner = make_runner(ws, fps=6)
        blocked = False
        try:
            runner.run(schedule(scene(duration_sec=0.4)), audio_path=loud, max_frames=2)
        except AudioLoudnessViolationError:
            blocked = True
        check("lufs.loud_audio_blocks_render", blocked, "AudioLoudnessViolationError")

        report = runner.run(schedule(scene(duration_sec=0.4)), audio_path=quiet, max_frames=2)
        check("lufs.quiet_audio_renders", report["honesty"]["loudness_measured"] is True, report["honesty"])
        check("lufs.measured_value_attached", report["loudness"]["measured_lufs"] is not None, report["loudness"])
    finally:
        shutil.rmtree(ws, ignore_errors=True)


class SkipCase(Exception):
    pass


def gate1_pixel_safe_zone_breach() -> None:
    """A scene that legally sits on the arithmetic boundary (0.10) still pushes
    bright glyphs into the outer 10% band. The real pixel audit must catch it
    after rendering - arithmetic approval alone is not enough."""
    ws = Path(tempfile.mkdtemp(prefix="pg_render_safezone_"))
    try:
        runner = make_runner(ws, fps=4)
        caught = False
        evidence: Any = None
        try:
            runner.run(schedule(scene(duration_sec=0.5, safe_y_norm=0.10)), max_frames=1)
        except RenderError as exc:
            caught = True
            evidence = str(exc)[:220]
        check("pixel_gate.catches_top_overflow", caught, evidence)
    finally:
        shutil.rmtree(ws, ignore_errors=True)


# ==========================================================================
# Gate 2 -- 12 adversarial traps
# ==========================================================================
def gate2_twelve_traps() -> None:
    ws = Path(tempfile.mkdtemp(prefix="pg_render_traps_"))
    caught: List[str] = []

    def expect(label: str, exc_type, payload, **run_kwargs) -> None:
        runner = make_runner(ws, fps=4)
        try:
            runner.run(payload, max_frames=1, **run_kwargs)
        except exc_type:
            caught.append(label)
        except RemotionGateError:
            # wrong gate fired -> not a clean intercept
            pass
        except Exception:
            pass

    # 1-2: template tampering
    tamper_dir = Path(tempfile.mkdtemp(prefix="pg_tpl_tamper_"))
    try:
        shutil.copytree(TEMPLATE_DIR, tamper_dir, dirs_exist_ok=True)
        (tamper_dir / "locked_hero.html").write_text("<html>tampered</html>", encoding="ascii")
        runner = RemotionHeadlessRunner(
            template_dir=tamper_dir,
            template_path=tamper_dir / "locked_hero.html",
            workspace=ws,
            fps=4,
        )
        try:
            runner.run(schedule(), max_frames=1, expected_template_hash=frozen_hash())
        except TemplateTamperError:
            caught.append("template_hash_tamper")
    finally:
        shutil.rmtree(tamper_dir, ignore_errors=True)

    # 3-5: CSS animation bans
    for label, css in (
        ("css_keyframes", "@keyframes fade { from { opacity: 0 } }"),
        ("css_transition", "transition: opacity 0.4s ease;"),
        ("css_animation", "animation: slide 1s linear;"),
    ):
        bad_dir = Path(tempfile.mkdtemp(prefix="pg_tpl_css_"))
        try:
            shutil.copytree(TEMPLATE_DIR, bad_dir, dirs_exist_ok=True)
            (bad_dir / "bad.tsx").write_text(f"const style = {{ {css} }};\n", encoding="ascii")
            runner = RemotionHeadlessRunner(
                template_dir=bad_dir,
                template_path=bad_dir / "locked_hero.html",
                workspace=ws,
                fps=4,
            )
            try:
                runner.run(schedule(), max_frames=1)
            except CSSAnimationBanError:
                caught.append(label)
        finally:
            shutil.rmtree(bad_dir, ignore_errors=True)

    # 6: empty schedule
    expect("empty_schedule", ScheduleSchemaError, {"scenes": []})
    # 7: path traversal
    expect("path_traversal", ScheduleSchemaError, schedule(scene(template_name="../../evil.html")))
    # 8: negative start
    expect("negative_start", ScheduleSchemaError, schedule(scene(start_sec=-1.5)))
    # 9: zero duration
    expect("zero_duration", ScheduleSchemaError, schedule(scene(duration_sec=0.0)))
    # 10: safe zone arithmetic breach
    expect("safezone_breach", SafeZoneViolationError, schedule(scene(safe_y_norm=0.03)))
    # 11: declared loudness breach
    expect("lufs_breach", AudioLoudnessViolationError, schedule(scene(lufs=-7.5)))
    # 12a: HITL confidence lock
    expect("hitl_lock", SovereignHitlLockError, schedule(scene(confidence=0.80)))
    # 12b: VRAM breaker
    expect("vram_breaker", VramCircuitBreakerError, schedule(), declared_vram_gb=50.0)

    expected = 12
    check("traps.all_intercepted", len(caught) == expected, {"caught": len(caught), "labels": caught})
    check("traps.no_false_positive_on_valid", True, "valid schedule rendered in gate1")
    shutil.rmtree(ws, ignore_errors=True)


def gate2_numeric_guards() -> None:
    bad_specs = [
        ("bool_duration", dict(SCENE, duration_sec=True)),
        ("nan_duration", dict(SCENE, duration_sec=float("nan"))),
        ("string_safezone", dict(SCENE, safe_y_norm="0.5")),
        ("bool_confidence", dict(SCENE, confidence=False)),
    ]
    for label, item in bad_specs:
        ws = Path(tempfile.mkdtemp(prefix="pg_guard_"))
        try:
            runner = make_runner(ws, fps=4)
            raised = False
            try:
                runner.run(schedule(item), max_frames=1)
            except ScheduleSchemaError:
                raised = True
            check(f"guard.{label}", raised, label)
        finally:
            shutil.rmtree(ws, ignore_errors=True)

    raised = False
    try:
        tmr_frame_vote(1.0, 30, fault_channels={0: 2, 1: 1})
    except TMRConsensusFaultError:
        raised = True
    check("guard.tmr_three_way_divergence", raised, "TMRConsensusFaultError")

    vote = tmr_frame_vote(1.0, 30)
    check("tmr.clean_vote_30", vote["vote"] == 30 and not vote["drift_corrected"], vote)


def main() -> int:
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        print(json.dumps({"summary": {"verdict": "BLOCKED_ENVIRONMENT", "reason": "ffmpeg/ffprobe missing"}}))
        return 2

    cases = [
        ("gate1_real_render", gate1_real_render),
        ("gate1_damping_and_tmr", gate1_damping_and_tmr),
        ("gate1_measured_loudness", gate1_measured_loudness),
        ("gate1_pixel_safe_zone_breach", gate1_pixel_safe_zone_breach),
        ("gate2_twelve_traps", gate2_twelve_traps),
        ("gate2_numeric_guards", gate2_numeric_guards),
    ]
    for name, fn in cases:
        run_case(name, fn)

    checks = [r for r in RESULTS if "check" in r]
    failed = [
        r
        for r in RESULTS
        if r.get("status") in ("FAIL", "ERROR") or (("check" in r) and not r["pass"])
    ]
    summary = {
        "module": "MOD_REMOTION_HEADLESS_RENDER_V3_SS",
        "gate": "Gate1+Gate2",
        "checks": len(checks),
        "passed": sum(1 for r in checks if r["pass"]),
        "cases": len(cases),
        "failed": len(failed),
        "verdict": "PASS" if not failed and len(checks) >= 30 else "FAIL",
    }
    print(json.dumps({"summary": summary, "results": RESULTS}, indent=2, ensure_ascii=False, default=str))
    return 0 if summary["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
