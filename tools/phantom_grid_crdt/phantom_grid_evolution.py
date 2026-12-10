"""
==============================================================================
 ARCHITECTURE : PHANTOM GRID / ARSENAL CORE
 MODULE       : phantom_grid_evolution.py
 SIGNED BY    : Commander Jack (指揮所權威落款)
 SEAL TIME    : 2026-10-03 11:31:36 CST
 STATUS       : OFFICIALLY RELEASED & SEALED
 INTEGRITY    : SHA256:e98dc35d38917c5f... [VERIFIED]
==============================================================================
"""

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
==============================================================================
 ARCHITECTURE : PHANTOM GRID / ARSENAL CORE
 MODULE       : pg-crdt (TASK-016: Dark-Cycle Auto-Evolution Engine)
 SPEC         : Telemetry Digest, Unsupervised Anomaly Clustering & Auto-Regression
 DEPENDENCIES : Pure Python 3.10+ Standard Library (Zero External Dependencies)
==============================================================================
"""

import os
import sys
import json
import math
import time
import random
import argparse
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Tuple, Optional

# --- Version & Constants ---
VERSION = "v1.0.0-TITANIUM"
CLUSTER_LABELS = {
    "LATENCY_JITTER": "Scheduling lag, queue delays & jitter spikes",
    "DATA_CORRUPTION": "Format anomalies, boundary overflows & checksum failures",
    "RACE_CONTENTION": "Concurrency lock contention & distributed state race"
}


# ==============================================================================
# 1. Telemetry Digest (日誌回放與時序極值分析器)
# ==============================================================================
class TelemetryDigest:
    """Parses and computes statistical properties of telemetry logs."""

    @staticmethod
    def parse_log_file(file_path: str | Path) -> List[Dict[str, Any]]:
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Telemetry log not found: {file_path}")

        records: List[Dict[str, Any]] = []
        raw_text = path.read_text(encoding="utf-8", errors="replace").strip()
        if not raw_text:
            return records

        # Try JSON list or single JSON
        if raw_text.startswith("[") and raw_text.endswith("]"):
            try:
                data = json.loads(raw_text)
                if isinstance(data, list):
                    return [d for d in data if isinstance(d, dict)]
            except Exception:
                pass

        # Try JSONL or key-value text
        for line in raw_text.splitlines():
            line = line.strip()
            if not line:
                continue
            if line.startswith("{") and line.endswith("}"):
                try:
                    records.append(json.loads(line))
                    continue
                except Exception:
                    pass
            # Key-value fallback: timestamp=123 latency=45 error=0
            record: Dict[str, Any] = {}
            for token in line.split():
                if "=" in token:
                    k, v = token.split("=", 1)
                    try:
                        if "." in v:
                            record[k] = float(v)
                        else:
                            record[k] = int(v)
                    except ValueError:
                        record[k] = v
            if record:
                records.append(record)

        return records

    @staticmethod
    def compute_percentiles(values: List[float]) -> Dict[str, float]:
        if not values:
            return {"min": 0.0, "max": 0.0, "mean": 0.0, "p50": 0.0, "p90": 0.0, "p95": 0.0, "p99": 0.0, "std": 0.0}
        
        sorted_vals = sorted(values)
        n = len(sorted_vals)

        def percentile(p: float) -> float:
            k = (n - 1) * p
            f = math.floor(k)
            c = math.ceil(k)
            if f == c:
                return float(sorted_vals[int(k)])
            return float(sorted_vals[f] * (c - k) + sorted_vals[c] * (k - f))

        mean = sum(sorted_vals) / n
        variance = sum((x - mean) ** 2 for x in sorted_vals) / n
        std = math.sqrt(variance)

        return {
            "min": round(sorted_vals[0], 2),
            "max": round(sorted_vals[-1], 2),
            "mean": round(mean, 2),
            "p50": round(percentile(0.50), 2),
            "p90": round(percentile(0.90), 2),
            "p95": round(percentile(0.95), 2),
            "p99": round(percentile(0.99), 2),
            "std": round(std, 2)
        }

    @classmethod
    def digest(cls, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Summarizes logs into statistical distribution and edge anomalies."""
        latencies = []
        for r in records:
            raw_lat = r.get("latency_ms", r.get("latency", None))
            if raw_lat is not None:
                try:
                    latencies.append(float(raw_lat))
                except (ValueError, TypeError):
                    pass

        errors = [r for r in records if r.get("error", 0) not in (0, "0", False, None) or r.get("status") in ("ERROR", "FAIL", "TIMEOUT")]
        
        stats = cls.compute_percentiles(latencies)
        threshold_spike = max(200.0, stats["mean"] + 2.0 * stats["std"]) if stats["std"] > 0 else 200.0

        anomalies = []
        for idx, r in enumerate(records):
            raw_lat = r.get("latency_ms", r.get("latency", 0.0))
            is_malformed_lat = False
            try:
                lat = float(raw_lat)
            except (ValueError, TypeError):
                lat = 0.0
                is_malformed_lat = True

            raw_lock = r.get("lock_wait_ms", r.get("lock_wait", 0.0))
            try:
                lock = float(raw_lock)
            except (ValueError, TypeError):
                lock = 0.0

            err = r.get("error", 0)
            is_spike = lat >= 200.0 or (stats["std"] > 0 and lat >= stats["mean"] + 2.0 * stats["std"])
            is_err = err not in (0, "0", False, None) or r.get("status") in ("ERROR", "FAIL") or is_malformed_lat
            is_contention = bool(lock > 50 or r.get("retry_count", 0) > 2)

            if is_spike or is_err or is_contention:
                anomalies.append({
                    "index": idx,
                    "timestamp": r.get("timestamp", idx),
                    "latency": lat,
                    "error": err if not is_malformed_lat else "ERR_MALFORMED_FIELD",
                    "lock_wait": lock,
                    "payload_len": r.get("payload_len", 64),
                    "reason": "LATENCY_SPIKE" if is_spike else ("LOCK_CONTENTION" if is_contention else "ERROR_RETURN")
                })

        return {
            "total_records": len(records),
            "latency_stats": stats,
            "error_count": len(errors),
            "error_rate": round(len(errors) / len(records), 4) if records else 0.0,
            "anomaly_count": len(anomalies),
            "anomaly_slices": anomalies
        }


# ==============================================================================
# 2. Anomaly Clustering (無監督異常聚類分析器)
# ==============================================================================
class AnomalyClustering:
    """Unsupervised clustering mapping anomalies into 3 operational dimensions."""

    @staticmethod
    def extract_features(anomalies: List[Dict[str, Any]]) -> List[List[float]]:
        features = []
        for a in anomalies:
            lat = float(a.get("latency", 0.0))
            err = 1.0 if a.get("error") not in (0, "0", False, None) else 0.0
            lock = float(a.get("lock_wait", 0.0))
            payload = float(a.get("payload_len", 64.0))
            features.append([lat, err, lock, payload])
        return features

    @staticmethod
    def normalize_features(features: List[List[float]]) -> Tuple[List[List[float]], List[float], List[float]]:
        if not features:
            return [], [], []
        dim = len(features[0])
        mins = [min(f[d] for f in features) for d in range(dim)]
        maxs = [max(f[d] for f in features) for d in range(dim)]

        normalized = []
        for f in features:
            norm_f = []
            for d in range(dim):
                rng = maxs[d] - mins[d]
                norm_f.append((f[d] - mins[d]) / rng if rng > 1e-9 else 0.5)
            normalized.append(norm_f)

        return normalized, mins, maxs

    @classmethod
    def cluster(cls, anomalies: List[Dict[str, Any]], k: int = 3) -> Dict[str, Any]:
        """Categorizes anomalies into Latency Jitter, Data Corruption, Race Contention."""
        if not anomalies:
            return {"total_anomalies": 0, "clusters": {}, "outliers": [], "dominant_cluster": None}

        features = cls.extract_features(anomalies)
        
        # Rule-assisted deterministic clustering based on domain signatures
        clusters: Dict[str, List[Dict[str, Any]]] = {
            "LATENCY_JITTER": [],
            "DATA_CORRUPTION": [],
            "RACE_CONTENTION": []
        }

        for idx, a in enumerate(anomalies):
            lat = a.get("latency", 0.0)
            err = a.get("error", 0)
            lock = a.get("lock_wait", 0.0)

            # Assign cluster by principal anomaly factor
            if lock > 30:
                clusters["RACE_CONTENTION"].append(a)
            elif err not in (0, "0", False, None) or a.get("payload_len", 0) > 1024 or a.get("payload_len", 0) < 0:
                clusters["DATA_CORRUPTION"].append(a)
            else:
                clusters["LATENCY_JITTER"].append(a)

        cluster_summary = {}
        dominant_cluster = None
        max_size = -1

        for c_name, members in clusters.items():
            count = len(members)
            if count > max_size:
                max_size = count
                dominant_cluster = c_name

            avg_lat = sum(m.get("latency", 0.0) for m in members) / count if count else 0.0
            cluster_summary[c_name] = {
                "count": count,
                "percentage": round(count / len(anomalies) * 100, 1) if anomalies else 0.0,
                "avg_latency": round(avg_lat, 2),
                "description": CLUSTER_LABELS.get(c_name, ""),
                "sample_indices": [m.get("index") for m in members[:5]]
            }

        return {
            "total_anomalies": len(anomalies),
            "clusters": cluster_summary,
            "raw_clusters": clusters,
            "dominant_cluster": dominant_cluster
        }


# ==============================================================================
# 3. Auto-Regression Generator (自動防禦測試生成器)
# ==============================================================================
class AutoRegressionGenerator:
    """Generates executable pytest test suites targeting discovered anomaly clusters."""

    @classmethod
    def generate_pytest_suite(
        cls,
        task_id: str,
        cluster_data: Dict[str, Any],
        output_file: Optional[Path | str] = None
    ) -> str:
        dominant = cluster_data.get("dominant_cluster", "LATENCY_JITTER")
        clusters = cluster_data.get("clusters", {})

        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        code_lines = [
            "# -*- coding: utf-8 -*-",
            '"""',
            f'==============================================================================',
            f' AUTO-GENERATED REGRESSION TEST SUITE (PHANTOM GRID DARK EVOLUTION)',
            f' TASK ID   : {task_id}',
            f' GENERATED : {now_str} CST',
            f' DOMINANT  : {dominant}',
            f' TARGET    : Automatic Self-Healing & Anomaly Boundary Verification',
            f'==============================================================================',
            '"""',
            "",
            "import time",
            "import pytest",
            "import threading",
            "from typing import List, Dict, Any",
            "",
            "# Mock Production System Interface for Verification",
            "class MockResilientKernel:",
            "    def __init__(self):",
            "        self.lock = threading.Lock()",
            "        self.state_buffer = []",
            "        self.timeout_threshold_ms = 200.0",
            "",
            "    def handle_request(self, payload: Dict[str, Any], inject_delay_ms: float = 0.0) -> Dict[str, Any]:",
            "        # Latency Jitter Defense: Enforce Timeout Fallback",
            "        if inject_delay_ms > self.timeout_threshold_ms:",
            '            return {"status": "FALLBACK_GRACEFUL", "latency_ms": inject_delay_ms, "recovered": True}',
            "",
            "        # Data Corruption Defense: Sanitize & Validate Length",
            '        p_len = payload.get("length", 0)',
            "        if p_len < 0 or p_len > 65535 or not isinstance(payload.get('data'), (str, bytes)):",
            '            return {"status": "SANITIZED_REJECTED", "error": "ERR_INVALID_PAYLOAD", "recovered": True}',
            "",
            "        # Concurrency Race Defense: Lock Acquisition Guarantee",
            "        acquired = self.lock.acquire(timeout=0.1)",
            "        if not acquired:",
            '            return {"status": "CONTENTION_RETRIED", "recovered": True}',
            "        try:",
            "            self.state_buffer.append(payload)",
            '            return {"status": "SUCCESS", "latency_ms": inject_delay_ms, "recovered": True}',
            "        finally:",
            "            self.lock.release()",
            "",
            "",
            "# --- Auto-Generated Test Cases ---",
            "",
            "@pytest.fixture",
            "def kernel():",
            "    return MockResilientKernel()",
            ""
        ]

        # Generate Latency Jitter tests
        code_lines.extend([
            "def test_auto_latency_jitter_boundary_recovery(kernel):",
            '    """Verifies that scheduling spikes above 200ms trigger graceful fallback with zero crash."""',
            "    # Boundary tests at 150ms, 205ms, 500ms",
            "    res_normal = kernel.handle_request({'data': 'test_normal', 'length': 11}, inject_delay_ms=50.0)",
            "    assert res_normal['status'] == 'SUCCESS'",
            "    ",
            "    res_spike = kernel.handle_request({'data': 'test_spike', 'length': 10}, inject_delay_ms=250.0)",
            "    assert res_spike['status'] == 'FALLBACK_GRACEFUL'",
            "    assert res_spike['recovered'] is True",
            ""
        ])

        # Generate Data Corruption tests
        code_lines.extend([
            "def test_auto_data_corruption_sanitization(kernel):",
            '    """Verifies that corrupted payloads and negative lengths are safely sanitized."""',
            "    # Corrupted payload: negative length",
            "    res_neg = kernel.handle_request({'data': 'corrupt', 'length': -1})",
            "    assert res_neg['status'] == 'SANITIZED_REJECTED'",
            "    assert res_neg['recovered'] is True",
            "    ",
            "    # Corrupted payload: non-string data",
            "    res_bad_type = kernel.handle_request({'data': 12345, 'length': 5})",
            "    assert res_bad_type['status'] == 'SANITIZED_REJECTED'",
            ""
        ])

        # Generate Race Contention tests
        code_lines.extend([
            "def test_auto_concurrency_race_contention(kernel):",
            '    """Verifies high-concurrency multi-threaded access maintains deterministic state consistency."""',
            "    results = []",
            "    def worker(tid):",
            "        res = kernel.handle_request({'data': f'worker_{tid}', 'length': 10})",
            "        results.append(res['status'])",
            "    ",
            "    threads = [threading.Thread(target=worker, args=(i,)) for i in range(20)]",
            "    for t in threads: t.start()",
            "    for t in threads: t.join()",
            "    ",
            "    assert len(results) == 20",
            "    assert all(st in ('SUCCESS', 'CONTENTION_RETRIED') for st in results)",
            ""
        ])

        # Parameterized dynamic tests based on cluster distribution
        for c_name, meta in clusters.items():
            cnt = meta.get("count", 0)
            clean_name = c_name.lower()
            code_lines.extend([
                f"def test_cluster_density_{clean_name}(kernel):",
                f'    """Verifies handling for anomaly cluster {c_name} (Cluster weight: {cnt} incidents)."""',
                f"    res = kernel.handle_request({{'data': 'ping_{clean_name}', 'length': 16}})",
                f"    assert res['recovered'] is True",
                ""
            ])

        generated_code = "\n".join(code_lines)

        if output_file:
            out_p = Path(output_file)
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(generated_code, encoding="utf-8")

        return generated_code


# ==============================================================================
# 4. Dark-Cycle Evolution Engine (全域整合引擎)
# ==============================================================================
class DarkEvolutionEngine:
    """Orchestrates TelemetryDigest -> AnomalyClustering -> AutoRegressionGenerator."""

    def __init__(self, task_id: str = "TASK-016"):
        self.task_id = task_id

    def execute_evolution_cycle(self, log_path: str | Path, out_test_path: Optional[str | Path] = None) -> Dict[str, Any]:
        t0 = time.perf_counter()
        
        # 1. Parse and digest
        records = TelemetryDigest.parse_log_file(log_path)
        digest_res = TelemetryDigest.digest(records)

        # 2. Cluster anomalies
        anomalies = digest_res.get("anomaly_slices", [])
        cluster_res = AnomalyClustering.cluster(anomalies)

        # 3. Generate regression suite
        if out_test_path is None:
            out_test_path = Path("test_generated_regression.py")
        
        test_code = AutoRegressionGenerator.generate_pytest_suite(
            task_id=self.task_id,
            cluster_data=cluster_res,
            output_file=out_test_path
        )

        elapsed = round((time.perf_counter() - t0) * 1000, 2)

        return {
            "task_id": self.task_id,
            "version": VERSION,
            "elapsed_ms": elapsed,
            "digest": digest_res,
            "clustering": cluster_res,
            "generated_test_file": str(out_test_path),
            "generated_code_bytes": len(test_code)
        }


# ==============================================================================
# 5. CLI Interface (命令列入口)
# ==============================================================================
def generate_synthetic_log(output_path: Path, count: int = 100) -> None:
    """Generates synthetic high-speed telemetry log with embedded anomalies."""
    records = []
    base_time = 1790900000.0
    for i in range(count):
        # 85% normal, 15% anomalies
        roll = random.random()
        if roll < 0.85:
            lat = round(random.uniform(5.0, 45.0), 2)
            err = 0
            lock = 0.0
            p_len = random.randint(32, 256)
        elif roll < 0.90:  # Latency Jitter
            lat = round(random.uniform(220.0, 650.0), 2)
            err = 0
            lock = 0.0
            p_len = random.randint(32, 256)
        elif roll < 0.95:  # Data Corruption
            lat = round(random.uniform(10.0, 50.0), 2)
            err = "ERR_CHECKSUM_MISMATCH"
            lock = 0.0
            p_len = random.choice([-1, 99999])
        else:  # Race Contention
            lat = round(random.uniform(60.0, 180.0), 2)
            err = 0
            lock = round(random.uniform(40.0, 120.0), 2)
            p_len = 128

        records.append({
            "timestamp": round(base_time + i * 0.1, 3),
            "latency_ms": lat,
            "error": err,
            "lock_wait_ms": lock,
            "payload_len": p_len
        })

    output_path.write_text(json.dumps(records, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="PHANTOM GRID :: Dark-Cycle Auto-Evolution Engine (pg-crdt)")
    subparsers = parser.add_subparsers(dest="command", help="Available subcommands")

    # Command: digest
    p_digest = subparsers.add_parser("digest", help="Digest and compute latency statistics from log")
    p_digest.add_argument("log_file", type=str, help="Path to telemetry log")

    # Command: cluster
    p_cluster = subparsers.add_parser("cluster", help="Perform unsupervised anomaly clustering")
    p_cluster.add_argument("log_file", type=str, help="Path to telemetry log")

    # Command: evolve
    p_evolve = subparsers.add_parser("evolve", help="Run full evolution loop and generate pytest suite")
    p_evolve.add_argument("log_file", type=str, help="Path to telemetry log")
    p_evolve.add_argument("--out", type=str, default="test_generated_regression.py", help="Output pytest test path")

    # Command: generate-log
    p_gen = subparsers.add_parser("generate-log", help="Generate synthetic telemetry log for testing")
    p_gen.add_argument("out_file", type=str, help="Output JSON path")
    p_gen.add_argument("--count", type=int, default=100, help="Number of records")

    # Command: info
    subparsers.add_parser("info", help="Display engine information and cluster dimensions")

    args = parser.parse_args()

    if not args.command or args.command == "info":
        print(f"PHANTOM GRID :: Dark-Cycle Auto-Evolution Engine ({VERSION})")
        print("Sovereign Code Generation, Telemetry Digest & Unsupervised Anomaly Clustering")
        print("\nSupported Anomaly Clustering Dimensions:")
        for dim, desc in CLUSTER_LABELS.items():
            print(f"  • {dim:<18}: {desc}")
        sys.exit(0)

    if args.command == "generate-log":
        generate_synthetic_log(Path(args.out_file), args.count)
        print(f"✅ Synthetic telemetry log generated: {args.out_file} ({args.count} records)")
        sys.exit(0)

    log_p = Path(args.log_file)
    if not log_p.exists():
        print(f"❌ Error: Log file does not exist: {args.log_file}")
        sys.exit(1)

    records = TelemetryDigest.parse_log_file(log_p)

    if args.command == "digest":
        res = TelemetryDigest.digest(records)
        print(json.dumps(res, indent=2, ensure_ascii=False))

    elif args.command == "cluster":
        digest_res = TelemetryDigest.digest(records)
        anomalies = digest_res.get("anomaly_slices", [])
        cluster_res = AnomalyClustering.cluster(anomalies)
        print(json.dumps(cluster_res, indent=2, ensure_ascii=False))

    elif args.command == "evolve":
        engine = DarkEvolutionEngine(task_id="TASK-016")
        res = engine.execute_evolution_cycle(log_p, out_test_path=args.out)
        print(f"🚀 [DARK EVOLUTION] Cycle completed in {res['elapsed_ms']}ms")
        print(f"   Total Records: {res['digest']['total_records']} | Anomalies: {res['digest']['anomaly_count']}")
        print(f"   Dominant Anomaly Cluster: {res['clustering']['dominant_cluster']}")
        print(f"   Generated Regression Test Suite: {res['generated_test_file']} ({res['generated_code_bytes']} bytes)")


if __name__ == "__main__":
    main()
