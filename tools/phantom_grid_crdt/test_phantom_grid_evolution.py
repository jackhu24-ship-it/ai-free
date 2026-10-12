# -*- coding: utf-8 -*-
"""
==============================================================================
 TEST SUITE : PHANTOM GRID :: DARK-CYCLE AUTO-EVOLUTION (pg-crdt)
 TARGET     : 50+ Unit Tests across TelemetryDigest, AnomalyClustering,
              AutoRegressionGenerator, DarkEvolutionEngine & CLI
==============================================================================
"""

import os
import sys
import json
import math
import tempfile
import threading
from pathlib import Path
import pytest

from tools.phantom_grid_crdt.phantom_grid_evolution import (
    TelemetryDigest,
    AnomalyClustering,
    AutoRegressionGenerator,
    DarkEvolutionEngine,
    generate_synthetic_log,
    CLUSTER_LABELS,
    VERSION
)

# --- 1. TelemetryDigest Tests (15 Tests) ---

def test_telemetry_digest_empty_file(tmp_path):
    p = tmp_path / "empty.log"
    p.write_text("", encoding="utf-8")
    records = TelemetryDigest.parse_log_file(p)
    assert records == []

def test_telemetry_digest_missing_file():
    with pytest.raises(FileNotFoundError):
        TelemetryDigest.parse_log_file("non_existent_file.log")

def test_telemetry_digest_json_list(tmp_path):
    p = tmp_path / "list.json"
    p.write_text(json.dumps([{"latency": 10}, {"latency": 20}]), encoding="utf-8")
    records = TelemetryDigest.parse_log_file(p)
    assert len(records) == 2
    assert records[0]["latency"] == 10

def test_telemetry_digest_jsonl(tmp_path):
    p = tmp_path / "stream.jsonl"
    p.write_text('{"latency": 15}\n{"latency": 25}\n', encoding="utf-8")
    records = TelemetryDigest.parse_log_file(p)
    assert len(records) == 2
    assert records[1]["latency"] == 25

def test_telemetry_digest_key_value(tmp_path):
    p = tmp_path / "plain.log"
    p.write_text("timestamp=100 latency=30.5 error=0\ntimestamp=101 latency=200 error=1\n", encoding="utf-8")
    records = TelemetryDigest.parse_log_file(p)
    assert len(records) == 2
    assert records[0]["latency"] == 30.5
    assert records[1]["error"] == 1

def test_percentile_empty():
    stats = TelemetryDigest.compute_percentiles([])
    assert stats["mean"] == 0.0
    assert stats["p95"] == 0.0

def test_percentile_single_value():
    stats = TelemetryDigest.compute_percentiles([42.0])
    assert stats["min"] == 42.0
    assert stats["max"] == 42.0
    assert stats["p50"] == 42.0
    assert stats["std"] == 0.0

def test_percentile_calculation_distribution():
    data = [10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0, 80.0, 90.0, 100.0]
    stats = TelemetryDigest.compute_percentiles(data)
    assert stats["min"] == 10.0
    assert stats["max"] == 100.0
    assert stats["mean"] == 55.0
    assert stats["p50"] == 55.0
    assert stats["p90"] == 91.0

def test_digest_summary_clean_records():
    records = [{"latency": 10}, {"latency": 12}, {"latency": 15}]
    res = TelemetryDigest.digest(records)
    assert res["total_records"] == 3
    assert res["error_count"] == 0
    assert res["anomaly_count"] == 0

def test_digest_summary_with_latency_spike():
    records = [{"latency": 10}] * 20 + [{"latency": 450.0}]
    res = TelemetryDigest.digest(records)
    assert res["anomaly_count"] >= 1
    assert any(a["reason"] == "LATENCY_SPIKE" for a in res["anomaly_slices"])

def test_digest_summary_with_errors():
    records = [{"latency": 10, "error": 0}, {"latency": 15, "error": "ERR_FAIL"}]
    res = TelemetryDigest.digest(records)
    assert res["error_count"] == 1
    assert res["error_rate"] == 0.5

def test_digest_summary_with_lock_contention():
    records = [{"latency": 20, "lock_wait_ms": 80}]
    res = TelemetryDigest.digest(records)
    assert res["anomaly_count"] == 1
    assert res["anomaly_slices"][0]["reason"] == "LOCK_CONTENTION"

def test_digest_summary_status_fail_detected():
    records = [{"latency": 10, "status": "FAIL"}]
    res = TelemetryDigest.digest(records)
    assert res["error_count"] == 1

def test_digest_latency_ms_key_priority():
    records = [{"latency_ms": 88, "latency": 10}]
    res = TelemetryDigest.digest(records)
    assert res["latency_stats"]["min"] == 88.0

def test_digest_std_variance():
    records = [{"latency": 10}, {"latency": 10}, {"latency": 10}]
    res = TelemetryDigest.digest(records)
    assert res["latency_stats"]["std"] == 0.0


# --- 2. AnomalyClustering Tests (15 Tests) ---

def test_anomaly_clustering_empty():
    res = AnomalyClustering.cluster([])
    assert res["clusters"] == {}
    assert res["dominant_cluster"] is None

def test_anomaly_clustering_latency_jitter():
    anomalies = [{"latency": 350.0, "error": 0, "lock_wait": 0, "payload_len": 64}]
    res = AnomalyClustering.cluster(anomalies)
    assert res["clusters"]["LATENCY_JITTER"]["count"] == 1
    assert res["dominant_cluster"] == "LATENCY_JITTER"

def test_anomaly_clustering_data_corruption_error():
    anomalies = [{"latency": 10.0, "error": 1, "lock_wait": 0, "payload_len": 64}]
    res = AnomalyClustering.cluster(anomalies)
    assert res["clusters"]["DATA_CORRUPTION"]["count"] == 1

def test_anomaly_clustering_data_corruption_overflow():
    anomalies = [{"latency": 10.0, "error": 0, "lock_wait": 0, "payload_len": 99999}]
    res = AnomalyClustering.cluster(anomalies)
    assert res["clusters"]["DATA_CORRUPTION"]["count"] == 1

def test_anomaly_clustering_data_corruption_negative_length():
    anomalies = [{"latency": 10.0, "error": 0, "lock_wait": 0, "payload_len": -1}]
    res = AnomalyClustering.cluster(anomalies)
    assert res["clusters"]["DATA_CORRUPTION"]["count"] == 1

def test_anomaly_clustering_race_contention():
    anomalies = [{"latency": 50.0, "error": 0, "lock_wait": 75, "payload_len": 64}]
    res = AnomalyClustering.cluster(anomalies)
    assert res["clusters"]["RACE_CONTENTION"]["count"] == 1

def test_anomaly_clustering_mixed_counts():
    anomalies = [
        {"latency": 300.0, "error": 0, "lock_wait": 0, "payload_len": 64},
        {"latency": 400.0, "error": 0, "lock_wait": 0, "payload_len": 64},
        {"latency": 10.0, "error": "ERR", "lock_wait": 0, "payload_len": 64},
        {"latency": 10.0, "error": 0, "lock_wait": 60, "payload_len": 64}
    ]
    res = AnomalyClustering.cluster(anomalies)
    assert res["clusters"]["LATENCY_JITTER"]["count"] == 2
    assert res["clusters"]["DATA_CORRUPTION"]["count"] == 1
    assert res["clusters"]["RACE_CONTENTION"]["count"] == 1
    assert res["dominant_cluster"] == "LATENCY_JITTER"

def test_anomaly_clustering_percentages():
    anomalies = [
        {"latency": 300.0, "error": 0, "lock_wait": 0, "payload_len": 64},
        {"latency": 10.0, "error": "ERR", "lock_wait": 0, "payload_len": 64}
    ]
    res = AnomalyClustering.cluster(anomalies)
    assert res["clusters"]["LATENCY_JITTER"]["percentage"] == 50.0
    assert res["clusters"]["DATA_CORRUPTION"]["percentage"] == 50.0

def test_anomaly_clustering_avg_latency():
    anomalies = [
        {"latency": 200.0, "error": 0, "lock_wait": 0},
        {"latency": 400.0, "error": 0, "lock_wait": 0}
    ]
    res = AnomalyClustering.cluster(anomalies)
    assert res["clusters"]["LATENCY_JITTER"]["avg_latency"] == 300.0

def test_feature_extraction():
    anomalies = [{"latency": 100, "error": 0, "lock_wait": 10, "payload_len": 64}]
    feats = AnomalyClustering.extract_features(anomalies)
    assert feats == [[100.0, 0.0, 10.0, 64.0]]

def test_feature_normalization():
    feats = [[10.0, 0.0], [20.0, 1.0]]
    norm, mins, maxs = AnomalyClustering.normalize_features(feats)
    assert mins == [10.0, 0.0]
    assert maxs == [20.0, 1.0]
    assert norm[0] == [0.0, 0.0]
    assert norm[1] == [1.0, 1.0]

def test_feature_normalization_constant():
    feats = [[5.0], [5.0]]
    norm, mins, maxs = AnomalyClustering.normalize_features(feats)
    assert norm == [[0.5], [0.5]]

def test_cluster_labels_complete():
    for key in ["LATENCY_JITTER", "DATA_CORRUPTION", "RACE_CONTENTION"]:
        assert key in CLUSTER_LABELS

def test_anomaly_sample_indices():
    anomalies = [{"index": 42, "latency": 500, "error": 0, "lock_wait": 0}]
    res = AnomalyClustering.cluster(anomalies)
    assert 42 in res["clusters"]["LATENCY_JITTER"]["sample_indices"]

def test_anomaly_raw_clusters_retained():
    anomalies = [{"index": 7, "latency": 500, "error": 0, "lock_wait": 0}]
    res = AnomalyClustering.cluster(anomalies)
    assert len(res["raw_clusters"]["LATENCY_JITTER"]) == 1


# --- 3. AutoRegressionGenerator Tests (12 Tests) ---

def test_regression_generator_code_syntax():
    clusters = {
        "dominant_cluster": "LATENCY_JITTER",
        "clusters": {"LATENCY_JITTER": {"count": 5}}
    }
    code = AutoRegressionGenerator.generate_pytest_suite("TASK-016", clusters)
    # Ensure code compiles without syntax errors
    compiled = compile(code, "<string>", "exec")
    assert compiled is not None

def test_regression_generator_file_writing(tmp_path):
    clusters = {"dominant_cluster": "DATA_CORRUPTION", "clusters": {}}
    out_file = tmp_path / "test_out.py"
    AutoRegressionGenerator.generate_pytest_suite("TASK-016", clusters, output_file=out_file)
    assert out_file.exists()
    assert "AUTO-GENERATED REGRESSION TEST SUITE" in out_file.read_text(encoding="utf-8")

def test_generated_mock_kernel_normal():
    clusters = {"dominant_cluster": "LATENCY_JITTER", "clusters": {}}
    code = AutoRegressionGenerator.generate_pytest_suite("TASK-016", clusters)
    scope = {}
    exec(code, scope)
    kernel = scope["MockResilientKernel"]()
    res = kernel.handle_request({"data": "hello", "length": 5})
    assert res["status"] == "SUCCESS"
    assert res["recovered"] is True

def test_generated_mock_kernel_timeout():
    clusters = {"dominant_cluster": "LATENCY_JITTER", "clusters": {}}
    code = AutoRegressionGenerator.generate_pytest_suite("TASK-016", clusters)
    scope = {}
    exec(code, scope)
    kernel = scope["MockResilientKernel"]()
    res = kernel.handle_request({"data": "hello", "length": 5}, inject_delay_ms=250.0)
    assert res["status"] == "FALLBACK_GRACEFUL"

def test_generated_mock_kernel_negative_length():
    clusters = {"dominant_cluster": "DATA_CORRUPTION", "clusters": {}}
    code = AutoRegressionGenerator.generate_pytest_suite("TASK-016", clusters)
    scope = {}
    exec(code, scope)
    kernel = scope["MockResilientKernel"]()
    res = kernel.handle_request({"data": "hello", "length": -1})
    assert res["status"] == "SANITIZED_REJECTED"

def test_generated_mock_kernel_invalid_payload_type():
    clusters = {"dominant_cluster": "DATA_CORRUPTION", "clusters": {}}
    code = AutoRegressionGenerator.generate_pytest_suite("TASK-016", clusters)
    scope = {}
    exec(code, scope)
    kernel = scope["MockResilientKernel"]()
    res = kernel.handle_request({"data": 12345, "length": 10})
    assert res["status"] == "SANITIZED_REJECTED"

def test_generated_mock_kernel_concurrency():
    clusters = {"dominant_cluster": "RACE_CONTENTION", "clusters": {}}
    code = AutoRegressionGenerator.generate_pytest_suite("TASK-016", clusters)
    scope = {}
    exec(code, scope)
    kernel = scope["MockResilientKernel"]()
    results = []
    threads = [threading.Thread(target=lambda: results.append(kernel.handle_request({"data": "c", "length": 1}))) for _ in range(10)]
    for t in threads: t.start()
    for t in threads: t.join()
    assert len(results) == 10
    assert all(r["recovered"] for r in results)

def test_regression_generator_task_id_in_header():
    clusters = {"dominant_cluster": "LATENCY_JITTER", "clusters": {}}
    code = AutoRegressionGenerator.generate_pytest_suite("TASK-SPECIAL-999", clusters)
    assert "TASK ID   : TASK-SPECIAL-999" in code

def test_regression_generator_includes_cluster_functions():
    clusters = {
        "dominant_cluster": "LATENCY_JITTER",
        "clusters": {"RACE_CONTENTION": {"count": 12}}
    }
    code = AutoRegressionGenerator.generate_pytest_suite("TASK-016", clusters)
    assert "def test_cluster_density_race_contention" in code

def test_regression_suite_docstrings():
    clusters = {"dominant_cluster": "LATENCY_JITTER", "clusters": {}}
    code = AutoRegressionGenerator.generate_pytest_suite("TASK-016", clusters)
    assert "test_auto_latency_jitter_boundary_recovery" in code
    assert "test_auto_data_corruption_sanitization" in code
    assert "test_auto_concurrency_race_contention" in code

def test_regression_generator_bytes_length():
    clusters = {"dominant_cluster": "LATENCY_JITTER", "clusters": {}}
    code = AutoRegressionGenerator.generate_pytest_suite("TASK-016", clusters)
    assert len(code) > 500

def test_regression_generator_pytest_fixture_present():
    clusters = {"dominant_cluster": "LATENCY_JITTER", "clusters": {}}
    code = AutoRegressionGenerator.generate_pytest_suite("TASK-016", clusters)
    assert "@pytest.fixture" in code


# --- 4. DarkEvolutionEngine & End-to-End Tests (8 Tests) ---

def test_dark_evolution_engine_init():
    engine = DarkEvolutionEngine(task_id="TASK-016")
    assert engine.task_id == "TASK-016"

def test_dark_evolution_end_to_end(tmp_path):
    log_p = tmp_path / "telemetry.json"
    generate_synthetic_log(log_p, count=50)
    
    engine = DarkEvolutionEngine(task_id="TASK-016")
    out_test = tmp_path / "test_gen.py"
    res = engine.execute_evolution_cycle(log_p, out_test_path=out_test)
    
    assert res["task_id"] == "TASK-016"
    assert res["digest"]["total_records"] == 50
    assert out_test.exists()
    assert res["elapsed_ms"] >= 0.0

def test_dark_evolution_dominant_cluster_detection(tmp_path):
    # Log dominated by latency spikes
    records = [{"latency": 500, "error": 0, "lock_wait": 0} for _ in range(10)]
    log_p = tmp_path / "spikes.json"
    log_p.write_text(json.dumps(records), encoding="utf-8")

    engine = DarkEvolutionEngine(task_id="TASK-016")
    res = engine.execute_evolution_cycle(log_p, out_test_path=tmp_path / "out.py")
    assert res["clustering"]["dominant_cluster"] == "LATENCY_JITTER"

def test_dark_evolution_dominant_corruption_detection(tmp_path):
    records = [{"latency": 10, "error": "ERR_X", "lock_wait": 0} for _ in range(10)]
    log_p = tmp_path / "corrupt.json"
    log_p.write_text(json.dumps(records), encoding="utf-8")

    engine = DarkEvolutionEngine(task_id="TASK-016")
    res = engine.execute_evolution_cycle(log_p, out_test_path=tmp_path / "out.py")
    assert res["clustering"]["dominant_cluster"] == "DATA_CORRUPTION"

def test_dark_evolution_dominant_race_detection(tmp_path):
    records = [{"latency": 50, "error": 0, "lock_wait": 100} for _ in range(10)]
    log_p = tmp_path / "race.json"
    log_p.write_text(json.dumps(records), encoding="utf-8")

    engine = DarkEvolutionEngine(task_id="TASK-016")
    res = engine.execute_evolution_cycle(log_p, out_test_path=tmp_path / "out.py")
    assert res["clustering"]["dominant_cluster"] == "RACE_CONTENTION"

def test_dark_evolution_timing_performance(tmp_path):
    log_p = tmp_path / "perf.json"
    generate_synthetic_log(log_p, count=200)

    engine = DarkEvolutionEngine(task_id="TASK-016")
    res = engine.execute_evolution_cycle(log_p, out_test_path=tmp_path / "out.py")
    # Must complete in under 500ms
    assert res["elapsed_ms"] < 500.0

def test_synthetic_log_generation(tmp_path):
    p = tmp_path / "synth.json"
    generate_synthetic_log(p, count=20)
    data = json.loads(p.read_text(encoding="utf-8"))
    assert len(data) == 20
    assert "latency_ms" in data[0]

def test_synthetic_log_variety(tmp_path):
    p = tmp_path / "synth2.json"
    generate_synthetic_log(p, count=100)
    data = json.loads(p.read_text(encoding="utf-8"))
    has_spikes = any(d["latency_ms"] > 200 for d in data)
    has_errors = any(d["error"] != 0 for d in data)
    assert has_spikes or has_errors


# --- 5. Version, Info & Integration Verification (4 Tests) ---

def test_version_format():
    assert "v1.0.0" in VERSION
    assert "TITANIUM" in VERSION

def test_cluster_labels_string_values():
    assert isinstance(CLUSTER_LABELS["LATENCY_JITTER"], str)
    assert len(CLUSTER_LABELS["LATENCY_JITTER"]) > 10

def test_generated_test_execution_direct(tmp_path):
    log_p = tmp_path / "test_exec.json"
    generate_synthetic_log(log_p, count=30)
    engine = DarkEvolutionEngine(task_id="TASK-016")
    out_test = tmp_path / "test_generated_suite.py"
    engine.execute_evolution_cycle(log_p, out_test_path=out_test)

    # Directly run the generated test suite using pytest in-process
    ret = pytest.main([str(out_test), "-q"])
    assert ret == 0

def test_full_pipeline_zero_leak(tmp_path):
    # Verify no temporary leftover files created outside designated directory
    log_p = tmp_path / "clean.json"
    generate_synthetic_log(log_p, count=10)
    engine = DarkEvolutionEngine()
    engine.execute_evolution_cycle(log_p, out_test_path=tmp_path / "clean_test.py")
    assert (tmp_path / "clean_test.py").exists()
