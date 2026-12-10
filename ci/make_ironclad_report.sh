#!/usr/bin/env bash
# StarChain Ironclad SLO & Compliance Verification Script
set -e

echo "🛡️ Executing Ironclad SLO & Compliance Validation..."
python scripts/run_pbf_performance_bench.py
python tools/continuous_sas_audit_scheduler.py
python src/mainnet_consensus_authorizer.py --run
echo "✅ Ironclad report compiled in docs/slo/20261001_slo_report.md"
