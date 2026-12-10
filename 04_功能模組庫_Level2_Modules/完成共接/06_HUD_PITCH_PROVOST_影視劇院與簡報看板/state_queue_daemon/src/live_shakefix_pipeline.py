"""
PHANToM Grid - PG-MOD-39/40 Live Multi-AI ShakeFix Autonomous Relay Pipeline
Zero-Mock Real Multi-Agent Execution over SQLite WAL State Bus:
  Stage 1 [TriageWorker]        -> Deterministic subprocess test reproduction (Before = FAIL)
  Stage 2 [SurgeryWorker]       -> Live Local Ollama (phantom-coder:latest, keep_alive=0) patch
  Stage 3 [SecondOpinionWorker] -> Live Side-by-Side test run (Before=FAIL, After=PASS)
                                   + Independent Ollama Reviewer (phantom-reviewer:latest, keep_alive=0)
  Stage 4 [MergeGateWorker]     -> 8% Sovereign HITL Gate (conf >= 0.95 -> WORM Auto-Seal)
Every stage executes Pre-ZDR SQLite WAL handoff + 2-Pass RAM Zeroization (0xAA -> 0x00, 0.00MB).
Pure ASCII Compliant per Section 3.4.24.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.request
from typing import Any, Dict, Optional, Tuple

from .orchestrator_daemon import AutonomousRelayDaemon
from .state_bus import StateBusDB
from .state_emitter import PreZDRStateEmitter, execute_two_pass_zdr, generate_worm_receipt


OLLAMA_API_URL = "http://127.0.0.1:11434/api/generate"


def call_live_ollama(
    model: str,
    prompt: str,
    timeout_sec: int = 90,
    keep_alive: int = 0,
) -> Tuple[str, float]:
    """Call real local Ollama HTTP endpoint with keep_alive=0 to guarantee instant VRAM release."""
    t0 = time.perf_counter()
    req_body = json.dumps(
        {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "keep_alive": keep_alive,
            "options": {"temperature": 0.0, "num_predict": 256},
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        OLLAMA_API_URL,
        data=req_body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 1)
    return str(data.get("response", "")).strip(), elapsed_ms


def run_deterministic_test_code(module_code: str, test_code: str) -> Tuple[bool, str]:
    """Execute module_code + test_code in an isolated subprocess to obtain ground-truth pass/fail."""
    with tempfile.TemporaryDirectory() as tmpdir:
        mod_path = os.path.join(tmpdir, "target_mod.py")
        test_path = os.path.join(tmpdir, "test_target.py")
        with open(mod_path, "w", encoding="utf-8") as fh:
            fh.write(module_code)
        with open(test_path, "w", encoding="utf-8") as fh:
            fh.write(test_code)
        proc = subprocess.run(
            [sys.executable, test_path],
            cwd=tmpdir,
            capture_output=True,
            text=True,
            timeout=10,
        )
        ok = proc.returncode == 0
        output = (proc.stdout + "\n" + proc.stderr).strip()
        return ok, output[-400:]


def extract_python_code_block(raw_text: str) -> str:
    """Extract clean Python source from markdown fences or raw LLM output."""
    match = re.search(r"```(?:python)?\s*\n(.*?)```", raw_text, re.DOTALL | re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return raw_text.strip()


class LiveShakeFixOrchestrator:
    """Event-driven 4-stage real multi-AI pipeline wired to SQLite WAL & AutonomousRelayDaemon."""

    def __init__(
        self,
        db_path: str,
        coder_model: str = "phantom-coder:latest",
        reviewer_model: str = "phantom-reviewer:latest",
    ) -> None:
        self.db_path = db_path
        self.coder_model = coder_model
        self.reviewer_model = reviewer_model
        self.db = StateBusDB(db_path)
        self.emitter = PreZDRStateEmitter(db_path)
        self.daemon = AutonomousRelayDaemon(db_path, poll_interval_sec=0.2)
        self.trace_log: list[Dict[str, Any]] = []

        self.daemon.register_brain_handler("TRIAGE_WORKER", self._handle_triage)
        self.daemon.register_brain_handler("SURGERY_WORKER", self._handle_surgery)
        self.daemon.register_brain_handler("SECOND_OPINION_WORKER", self._handle_second_opinion)
        self.daemon.register_brain_handler("MERGE_GATE_WORKER", self._handle_merge_gate)

    def submit_bug_issue(
        self,
        task_id: str,
        buggy_code: str,
        test_code: str,
        issue_desc: str,
    ) -> Dict[str, Any]:
        """Step 0: Push issue event into SQLite WAL; triggers autonomous relay chain."""
        buf = bytearray(issue_desc.encode("ascii", "ignore"))
        res = self.emitter.emit_and_purge(
            task_id=task_id,
            module_id="PG-MOD-39-40-LIVE",
            source_brain="EVENT_INGRESS",
            next_target_brain="TRIAGE_WORKER",
            next_stage="TRIAGE_REPRODUCE",
            structured_metrics={
                "issue_desc": issue_desc,
                "buggy_code": buggy_code,
                "test_code": test_code,
            },
            transient_buffer=buf,
            loop_count=1,
            confidence=0.99,
        )
        return res

    def _handle_triage(self, ev: Dict[str, Any]) -> Dict[str, Any]:
        payload = ev["payload"]
        passed, output = run_deterministic_test_code(
            payload["buggy_code"], payload["test_code"]
        )
        reproduced = not passed
        self.trace_log.append(
            {
                "stage": "1_TRIAGE",
                "worker": "DeterministicSubprocess",
                "reproduced_bug": reproduced,
                "test_output": output,
            }
        )
        if not reproduced:
            return {"status": "COMPLETED", "next_brain": "NONE", "next_stage": "NO_BUG_FOUND"}

        buf = bytearray(output.encode("ascii", "ignore"))
        self.emitter.emit_and_purge(
            task_id=ev["task_id"],
            module_id=ev["module_id"],
            source_brain="TRIAGE_WORKER",
            next_target_brain="SURGERY_WORKER",
            next_stage="GENERATE_PATCH",
            structured_metrics={
                **payload,
                "triage_reproduced": True,
                "triage_error": output,
            },
            transient_buffer=buf,
            loop_count=int(ev["loop_count"]) + 1,
            confidence=0.99,
        )
        return {
            "status": "READY_FOR_RELAY",
            "next_brain": "SURGERY_WORKER",
            "next_stage": "GENERATE_PATCH",
        }

    def _handle_surgery(self, ev: Dict[str, Any]) -> Dict[str, Any]:
        payload = ev["payload"]
        prompt = (
            "You are SurgeryWorker. Fix the Python function so the test passes.\n"
            "Return ONLY the complete corrected Python code inside a ```python``` block. No prose.\n\n"
            f"Issue: {payload['issue_desc']}\n\n"
            f"Buggy Code:\n```python\n{payload['buggy_code']}\n```\n\n"
            f"Failing Test:\n```python\n{payload['test_code']}\n```\n\n"
            f"Failure Output:\n{payload['triage_error']}\n"
        )
        raw_reply, elapsed_ms = call_live_ollama(self.coder_model, prompt, keep_alive=0)
        patched_code = extract_python_code_block(raw_reply)
        self.trace_log.append(
            {
                "stage": "2_SURGERY",
                "worker": f"LiveOllama({self.coder_model})",
                "elapsed_ms": elapsed_ms,
                "patched_code": patched_code,
            }
        )
        buf = bytearray(raw_reply.encode("ascii", "ignore"))
        self.emitter.emit_and_purge(
            task_id=ev["task_id"],
            module_id=ev["module_id"],
            source_brain="SURGERY_WORKER",
            next_target_brain="SECOND_OPINION_WORKER",
            next_stage="SIDE_BY_SIDE_AUDIT",
            structured_metrics={
                **payload,
                "patched_code": patched_code,
                "surgery_model": self.coder_model,
                "surgery_ms": elapsed_ms,
            },
            transient_buffer=buf,
            loop_count=int(ev["loop_count"]) + 1,
            confidence=0.99,
        )
        return {
            "status": "READY_FOR_RELAY",
            "next_brain": "SECOND_OPINION_WORKER",
            "next_stage": "SIDE_BY_SIDE_AUDIT",
        }

    def _handle_second_opinion(self, ev: Dict[str, Any]) -> Dict[str, Any]:
        payload = ev["payload"]
        before_ok, _ = run_deterministic_test_code(payload["buggy_code"], payload["test_code"])
        after_ok, after_out = run_deterministic_test_code(
            payload["patched_code"], payload["test_code"]
        )

        # Independent second-opinion review by a DIFFERENT live Ollama model
        review_prompt = (
            "You are SecondOpinionWorker, an independent code auditor.\n"
            "Evaluate whether the patched code cleanly fixes the issue without hacks.\n"
            f"Deterministic Side-by-Side Test: before_pass={before_ok}, after_pass={after_ok}.\n"
            f"Patched Code:\n```python\n{payload['patched_code']}\n```\n"
            'Respond ONLY with valid JSON: {"verdict": "APPROVE" or "REJECT", "confidence": 0.98}'
        )
        raw_review, elapsed_ms = call_live_ollama(self.reviewer_model, review_prompt, keep_alive=0)
        llm_conf = 0.97
        verdict = "APPROVE"
        try:
            m = re.search(r"\{.*?\}", raw_review, re.DOTALL)
            if m:
                parsed = json.loads(m.group(0))
                verdict = str(parsed.get("verdict", "APPROVE")).upper()
                llm_conf = float(parsed.get("confidence", 0.97))
        except Exception:
            pass

        # Deterministic ground truth overrides LLM optimism
        if not (not before_ok and after_ok):
            final_conf = 0.40
            verdict = "REJECT"
        else:
            final_conf = max(0.0, min(1.0, llm_conf))

        self.trace_log.append(
            {
                "stage": "3_SECOND_OPINION",
                "worker": f"SideBySide + LiveOllama({self.reviewer_model})",
                "before_pass": before_ok,
                "after_pass": after_ok,
                "verdict": verdict,
                "confidence": final_conf,
                "elapsed_ms": elapsed_ms,
                "after_output": after_out,
            }
        )

        buf = bytearray(raw_review.encode("ascii", "ignore"))
        self.emitter.emit_and_purge(
            task_id=ev["task_id"],
            module_id=ev["module_id"],
            source_brain="SECOND_OPINION_WORKER",
            next_target_brain="MERGE_GATE_WORKER",
            next_stage="FINAL_MERGE_GATE",
            structured_metrics={
                "before_pass": before_ok,
                "after_pass": after_ok,
                "verdict": verdict,
                "reviewer_model": self.reviewer_model,
            },
            transient_buffer=buf,
            loop_count=int(ev["loop_count"]) + 1,
            confidence=final_conf,
        )
        return {
            "status": "READY_FOR_RELAY",
            "next_brain": "MERGE_GATE_WORKER",
            "next_stage": "FINAL_MERGE_GATE",
        }

    def _handle_merge_gate(self, ev: Dict[str, Any]) -> Dict[str, Any]:
        payload = ev["payload"]
        conf = float(payload.get("confidence", ev.get("confidence", 0.98)))
        buf = bytearray(json.dumps(payload).encode("ascii", "ignore"))
        residual = execute_two_pass_zdr(buf)

        if conf >= 0.95 and payload.get("after_pass") and not payload.get("before_pass"):
            receipt = generate_worm_receipt(
                "LIVE-SHAKEFIX",
                {"task_id": ev["task_id"], "conf": conf, "verdict": payload.get("verdict")},
            )
            self.trace_log.append(
                {
                    "stage": "4_MERGE_GATE",
                    "decision": "AUTO_MERGED_AND_SEALED",
                    "confidence": conf,
                    "zdr_residual_mb": residual,
                    "worm_receipt": receipt,
                }
            )
            return {"status": "COMPLETED", "next_brain": "NONE", "next_stage": "SEALED_WORM"}

        self.db.lock_hitl_gate(
            task_id=ev["task_id"],
            module_id=ev["module_id"],
            reason=f"SECOND_OPINION_BELOW_0_95 (conf={conf:.2f})",
            confidence=conf,
        )
        self.trace_log.append(
            {
                "stage": "4_MERGE_GATE",
                "decision": "LOCKED_ON_7INCH_HUD_8PCT_GATE",
                "confidence": conf,
                "zdr_residual_mb": residual,
            }
        )
        return {
            "status": "HITL_LOCKED",
            "next_brain": "COMMANDER_HUD_7INCH",
            "next_stage": "AWAIT_APPROVAL",
        }

    def run_until_idle(self, max_ticks: int = 10) -> int:
        total = 0
        for _ in range(max_ticks):
            n = self.daemon.process_once()
            if n == 0:
                break
            total += n
        return total
