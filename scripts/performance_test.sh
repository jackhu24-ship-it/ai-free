#!/usr/bin/env bash
# StarChain 5k TPS Automated Performance Benchmark Shell Script
set -e

echo "🚀 Launching StarChain 5,000 TPS PBF High-Load Benchmark..."
python scripts/run_pbf_performance_bench.py
echo "📊 Benchmark complete! Report recorded in docs/slo/20261001_slo_report.md"
