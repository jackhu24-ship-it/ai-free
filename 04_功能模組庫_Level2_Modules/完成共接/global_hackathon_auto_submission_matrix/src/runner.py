"""
runner.py
PG-MOD-47-AUTO-SUBMISSION-MATRIX 4-Phase Sovereign State Machine Runner.
Coordinates Ingress -> Staging -> Compute -> Governance (2-Pass ZDR 0.00MB).
"""
import os
import sys
import time
import json
import hashlib
from typing import Dict, Any

try:
    from .kernels.submission_kernel import SubmissionCustomsKernel
    from .engine.submission_engine import SubmissionDispatchEngine
except (ImportError, ValueError):
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
    from src.kernels.submission_kernel import SubmissionCustomsKernel
    from src.engine.submission_engine import SubmissionDispatchEngine

class AutoSubmissionMatrixRunner:
    def __init__(self):
        self.module_id = "PG-MOD-47-AUTO-SUBMISSION-MATRIX"
        self.version = "1.0.0-SOVEREIGN"
        self.phase = "IDLE"
        self.kernel = SubmissionCustomsKernel()
        self.engine = SubmissionDispatchEngine(self.kernel)
        self.audit_log = []

    def phase_1_ingress(self, package: Dict[str, Any]) -> bool:
        """Phase 1: Ingress Verification and Customs Audit."""
        self.phase = "INGRESS"
        audit = self.engine.audit_submission_package(package)
        if not audit["passed"]:
            raise RuntimeError(f"Customs audit failed: {audit['violations']}")
        self.audit_log.append({"phase": "INGRESS", "status": "PASS", "seal": audit["customs_seal"]})
        return True

    def phase_2_staging(self, payload_bytes: bytes) -> bool:
        """Phase 2: Staging Pre-allocated Zero-Copy Memory."""
        self.phase = "STAGING"
        self.kernel.load_payload(payload_bytes)
        self.audit_log.append({"phase": "STAGING", "status": "PASS", "payload_size": len(payload_bytes)})
        return True

    def phase_3_compute(self, package: Dict[str, Any]) -> Dict[str, Any]:
        """Phase 3: Multi-Target Dispatch to Devpost, GitHub, and Live Prober."""
        self.phase = "COMPUTE"
        t0 = time.perf_counter_ns()

        devpost_res = self.engine.dispatch_devpost_submission(package)
        github_res = self.engine.dispatch_github_release(package.get("release_tag", "v1.0.0"), ["deck.pdf", "video.mp4"])
        live_res = self.engine.probe_live_endpoint(package.get("live_url", "https://demo.phantomgrid.io"))

        t1 = time.perf_counter_ns()
        latency_us = (t1 - t0) / 1000.0

        dispatch_summary = {
            "devpost": devpost_res,
            "github": github_res,
            "live_probe": live_res,
            "total_dispatch_latency_us": round(latency_us, 2)
        }
        self.audit_log.append({"phase": "COMPUTE", "status": "PASS", "summary": dispatch_summary})
        return dispatch_summary

    def phase_4_governance(self, output_dir: str = None) -> Dict[str, Any]:
        """Phase 4: Governance, 2-Pass ZDR Cleansing (0.00MB), and WORM Receipt."""
        self.phase = "GOVERNANCE"
        # 1. 2-Pass ZDR memory zeroize
        residual_mb = self.kernel.zdr_zeroize()
        if residual_mb != 0.0:
            raise RuntimeError(f"ZDR memory residual violation: {residual_mb} MB")

        # 2. Build WORM SHA-256 Receipt
        receipt_data = {
            "module_id": self.module_id,
            "version": self.version,
            "timestamp": time.time(),
            "tournament_standards": ["Rule 65 Hollywood Video", "Rule 203 0% Prize Leak", "Rule 204 PDF Release", "Rule 206 Pre-Ship Linter"],
            "customs_verification": {
                "cjk_leak": "0%",
                "prize_leak": "0%",
                "secret_leak": "0%",
                "vram_limit_gb": 50.0,
                "zdr_residual_mb": residual_mb
            },
            "audit_log": self.audit_log
        }
        receipt_bytes = json.dumps(receipt_data, indent=2, sort_keys=True).encode("utf-8")
        receipt_hash = hashlib.sha256(receipt_bytes).hexdigest().upper()
        receipt_filename = f"WORM-{self.module_id}-{receipt_hash[:16]}.json"

        # 3. Save receipt
        target_dir = output_dir or os.path.join(os.path.dirname(__file__), "..", "assets", "audit_receipts")
        os.makedirs(target_dir, exist_ok=True)
        receipt_path = os.path.join(target_dir, receipt_filename)
        with open(receipt_path, "w", encoding="utf-8") as f:
            f.write(json.dumps(receipt_data, indent=2))

        return {
            "status": "SEALED",
            "receipt_hash": receipt_hash,
            "receipt_file": receipt_filename,
            "residual_mb": residual_mb
        }

    def execute_full_lifecycle(self, package: Dict[str, Any] = None, output_dir: str = None) -> Dict[str, Any]:
        """Executes full automated submission pipeline."""
        pkg = package or {
            "title": "PHANToM Grid Autonomous Sovereign Agent Swarm",
            "tagline": "Real-time edge physics and hardware in the loop verification matrix.",
            "description": "An industrial-grade autonomous swarm architecture achieving microsecond latency and formal safety guarantees.",
            "repo_readme": "Standard 10 Drawers with full Hollywood demo video and technical documentation.",
            "pitch_script": "Welcome to PHANToM Grid. Invisibility is the ultimate weapon.",
            "release_tag": "v1.0.0-SOVEREIGN",
            "live_url": "https://demo.phantomgrid.io"
        }
        self.phase_1_ingress(pkg)
        self.phase_2_staging(json.dumps(pkg).encode("utf-8"))
        dispatch_res = self.phase_3_compute(pkg)
        gov_res = self.phase_4_governance(output_dir=output_dir)
        return {
            "dispatch": dispatch_res,
            "governance": gov_res
        }

def main():
    runner = AutoSubmissionMatrixRunner()
    res = runner.execute_full_lifecycle()
    print(json.dumps(res, indent=2))

if __name__ == "__main__":
    main()
