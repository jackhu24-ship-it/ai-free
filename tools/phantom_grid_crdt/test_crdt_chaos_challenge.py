# -*- coding: utf-8 -*-
"""
==============================================================================
 ARCHITECTURE : PHANTOM GRID / ARSENAL TORTURE HARNESS
 MODULE       : test_crdt_chaos_challenge.py
 TARGET       : pg-crdt (TASK-016: Dark-Cycle Auto-Evolution Engine)
 PURPOSE      : Extreme Chaos, Degenerate Clustering, Malicious Ingestion & AST Verification
==============================================================================
"""

import ast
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
    VERSION,
    CLUSTER_LABELS
)


# ==============================================================================
# 考驗一：殘缺、截斷、髒數據與極端編碼強韌性 (Dirty & Truncated Ingestion)
# ==============================================================================
class TestDirtyIngestionChaos:
    """考驗在極端惡意、殘缺、中斷日誌下的解析防禦力"""

    def test_truncated_json_mid_write(self, tmp_path):
        """考驗寫到一半斷電截斷的日誌 (Half-written JSON) 是否不會崩潰"""
        bad_log = tmp_path / "truncated.log"
        bad_log.write_text(
            '{"timestamp": 100, "latency_ms": 20.0}\n'
            '{"timestamp": 101, "latency_ms": 500.0, "error": "ERR_BROKEN'  # Truncated line
            '\n{"timestamp": 102, "latency_ms": 15.0}\n',
            encoding="utf-8"
        )
        records = TelemetryDigest.parse_log_file(bad_log)
        assert len(records) == 2  # 成功忽略斷裂行，保留正常 2 筆
        assert records[0]["latency_ms"] == 20.0
        assert records[1]["latency_ms"] == 15.0

    def test_mixed_garbage_and_null_bytes(self, tmp_path):
        """考驗包含空字元 \\x00、亂碼與非 JSON 行的日誌"""
        bad_log = tmp_path / "garbage.log"
        bad_log.write_bytes(
            b'timestamp=100 latency=25.5\n'
            b'\x00\x00\xff\xfe random garbage binary noise \x00\n'
            b'{"timestamp": 101, "latency_ms": 350.0, "lock_wait_ms": 80.0}\n'
            b'PLAIN TEXT LOG WITH NO EQUALS\n'
            b'timestamp=102 latency=30.0 status=ERROR\n'
        )
        records = TelemetryDigest.parse_log_file(bad_log)
        assert len(records) >= 2
        # 確認 digest 仍能正確計算極端統計值
        digest = TelemetryDigest.digest(records)
        assert digest["total_records"] == len(records)
        assert digest["anomaly_count"] >= 1

    def test_non_numeric_and_nan_in_latency(self):
        """考驗在延遲欄位中出現字串、空值或非數值資料"""
        dirty_records = [
            {"timestamp": 1, "latency_ms": "invalid_string"},
            {"timestamp": 2, "latency": None},
            {"timestamp": 3, "latency_ms": 50.0, "error": 0},
            {"timestamp": 4, "latency_ms": 400.0, "error": "CRASH"}
        ]
        # 不應拋出 ValueError / TypeError
        digest = TelemetryDigest.digest(dirty_records)
        assert digest["total_records"] == 4
        assert digest["anomaly_count"] >= 1

    def test_extreme_timestamps_and_negative_latency(self):
        """考驗時間戳倒流、負延遲與千億級超大數值"""
        weird_records = [
            {"timestamp": -999999, "latency_ms": -50.0},
            {"timestamp": 1e15, "latency_ms": 1e9, "lock_wait_ms": 1e6},
            {"timestamp": 0, "latency_ms": 0.0}
        ]
        digest = TelemetryDigest.digest(weird_records)
        assert digest["total_records"] == 3
        # 確認統計指標未爆出溢出
        stats = digest["latency_stats"]
        assert stats["max"] == 1e9
        assert stats["min"] == -50.0


# ==============================================================================
# 考驗二：聚類退化與零方差邊界 (Clustering Degeneracy & Edge Boundaries)
# ==============================================================================
class TestClusteringDegeneracy:
    """考驗聚類算法在零方差、空樣本與孤立樣本下的極限邊界"""

    def test_zero_anomalies_clustering(self):
        """考驗完全 0 異常時的聚類響應"""
        res = AnomalyClustering.cluster([])
        assert res["total_anomalies"] == 0
        assert res["dominant_cluster"] is None
        assert res["clusters"] == {}

    def test_single_isolated_anomaly(self):
        """考驗僅有 1 筆異常時的聚類響應"""
        single = [{"index": 0, "latency": 500.0, "error": 0, "lock_wait": 0.0}]
        res = AnomalyClustering.cluster(single)
        assert res["total_anomalies"] == 1
        assert res["dominant_cluster"] == "LATENCY_JITTER"
        assert res["clusters"]["LATENCY_JITTER"]["count"] == 1
        assert res["clusters"]["LATENCY_JITTER"]["percentage"] == 100.0

    def test_ten_thousand_identical_anomalies_zero_variance(self):
        """考驗 10,000 筆完全一樣的異常 (零方差，除零防護)"""
        identical = [
            {"index": i, "latency": 100.0, "error": 0, "lock_wait": 99.0}
            for i in range(10000)
        ]
        # 測試特徵正規化是否安全處理 maxs == mins 的零方差除零
        features = AnomalyClustering.extract_features(identical)
        norm, mins, maxs = AnomalyClustering.normalize_features(features)
        assert len(norm) == 10000
        # 零方差時給予 0.5 默認中值
        assert all(f[0] == 0.5 for f in norm)
        
        # 執行聚類
        res = AnomalyClustering.cluster(identical)
        assert res["total_anomalies"] == 10000
        assert res["dominant_cluster"] == "RACE_CONTENTION"
        assert res["clusters"]["RACE_CONTENTION"]["count"] == 10000

    def test_multi_factor_conflict_prioritization(self):
        """考驗同一事件同時觸發高延遲、死鎖等待與數據損壞時的優先仲裁"""
        conflicted = [{
            "index": 1,
            "latency": 999.0,      # Jitter
            "error": "CORRUPTED",  # Corruption
            "lock_wait": 88.0,     # Contention
            "payload_len": -1
        }]
        res = AnomalyClustering.cluster(conflicted)
        # 優先級：Race Contention (鎖死阻斷) > Data Corruption > Latency Jitter
        assert res["dominant_cluster"] == "RACE_CONTENTION"


# ==============================================================================
# 考驗三：代碼生成語法炸彈與 AST 靜態編譯驗證 (Code-Gen Injection & AST)
# ==============================================================================
class TestCodeGenHostileAST:
    """考驗自動生成 pytest 腳本時是否具備嚴格的 AST 合法性與抗注入性"""

    def test_code_gen_ast_compilation(self, tmp_path):
        """考驗生成的測試代碼必須能被 Python ast.parse 與 compile 100% 通過"""
        cluster_data = {
            "dominant_cluster": "LATENCY_JITTER",
            "clusters": {
                "LATENCY_JITTER": {"count": 12},
                "DATA_CORRUPTION": {"count": 3},
                "RACE_CONTENTION": {"count": 5}
            }
        }
        out_file = tmp_path / "test_verify.py"
        code = AutoRegressionGenerator.generate_pytest_suite(
            task_id="TASK-CHAOS-001",
            cluster_data=cluster_data,
            output_file=out_file
        )

        # 核心驗證：AST 語法樹合法性
        tree = ast.parse(code)
        assert isinstance(tree, ast.Module)

        # 核心驗證：字節碼編譯成功
        compiled = compile(code, "<generated_test>", "exec")
        assert compiled is not None

    def test_code_gen_with_dangerous_task_id(self, tmp_path):
        """考驗包含特殊字元與引號的惡意 Task ID 注入防護"""
        hostile_task_id = 'TASK-016"; import sys; print("INJECTED"); #'
        cluster_data = {
            "dominant_cluster": "DATA_CORRUPTION",
            "clusters": {
                "DATA_CORRUPTION": {"count": 1}
            }
        }
        out_file = tmp_path / "test_hostile.py"
        code = AutoRegressionGenerator.generate_pytest_suite(
            task_id=hostile_task_id,
            cluster_data=cluster_data,
            output_file=out_file
        )
        
        # 依然必須能成功通過 AST 語法編譯，不被惡意跳脫打穿
        tree = ast.parse(code)
        assert isinstance(tree, ast.Module)


# ==============================================================================
# 考驗四：真機暗夜自演化動態閉環驗證 (Dynamic Closed-Loop Subprocess Exec)
# ==============================================================================
class TestDynamicClosedLoopEvolution:
    """考驗由引擎端到端生成測試並實際執行 pytest 驗收的閉環能力"""

    def test_end_to_end_dark_evolution_with_pytest_execution(self, tmp_path):
        """產生髒日誌 -> 演化生成 pytest 檔案 -> 實體動態執行生成測試"""
        # 1. 產生包含真實多維異常的日誌
        log_file = tmp_path / "telemetry_chaos.json"
        raw_events = [
            {"timestamp": 1.0, "latency_ms": 15.0, "error": 0, "lock_wait_ms": 0.0},
            {"timestamp": 2.0, "latency_ms": 320.0, "error": 0, "lock_wait_ms": 0.0},   # Jitter
            {"timestamp": 3.0, "latency_ms": 20.0, "error": "ERR_CRC", "lock_wait_ms": 0.0, "payload_len": -5}, # Corruption
            {"timestamp": 4.0, "latency_ms": 40.0, "error": 0, "lock_wait_ms": 75.0},   # Race
            {"timestamp": 5.0, "latency_ms": 12.0, "error": 0, "lock_wait_ms": 0.0}
        ]
        log_file.write_text(json.dumps(raw_events), encoding="utf-8")

        # 2. 調用暗夜演化引擎
        engine = DarkEvolutionEngine(task_id="TASK-CHAOS-E2E")
        gen_test_path = tmp_path / "test_e2e_regression.py"
        res = engine.execute_evolution_cycle(log_file, out_test_path=gen_test_path)

        assert res["digest"]["anomaly_count"] == 3
        assert gen_test_path.exists()
        assert res["generated_code_bytes"] > 500

        # 3. 實體執行 pytest 跑生成的測試檔案
        ret = pytest.main([str(gen_test_path), "-v", "--tb=short"])
        assert ret == pytest.ExitCode.OK  # 生成的自我修復防禦測試必須 100% PASS


# ==============================================================================
# 考驗五：極限吞吐量與微秒級速度考驗 (High-Speed Throughput Benchmark)
# ==============================================================================
class TestThroughputPerformance:
    """考驗萬級時序事件的攝入、分析與聚類吞吐能力"""

    def test_ten_thousand_events_under_one_second(self, tmp_path):
        """10,000 筆時序日誌攝入與聚類必須在 1 秒內完成"""
        import time
        log_file = tmp_path / "heavy_telemetry.json"
        records = [
            {
                "timestamp": 1790900000.0 + i,
                "latency_ms": 10.0 + (i % 250),
                "error": "ERR_BUS" if i % 100 == 0 else 0,
                "lock_wait_ms": 60.0 if i % 150 == 0 else 0.0,
                "payload_len": 64
            }
            for i in range(10000)
        ]
        log_file.write_text(json.dumps(records), encoding="utf-8")

        t0 = time.perf_counter()
        engine = DarkEvolutionEngine(task_id="TASK-BENCH-10K")
        out_test = tmp_path / "test_bench.py"
        res = engine.execute_evolution_cycle(log_file, out_test_path=out_test)
        elapsed_sec = time.perf_counter() - t0

        print(f"\n⚡ 10,000 筆時序日誌演化耗時: {elapsed_sec:.3f} 秒 (目標: < 1.0 秒)")
        assert elapsed_sec < 1.0  # 萬級解析必須在一秒內完成
        assert res["digest"]["total_records"] == 10000
        assert res["clustering"]["total_anomalies"] > 0
