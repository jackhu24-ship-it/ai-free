"""Unit tests for Zero-GAS Edge DB Router, Live Prober & Cloudflare OAuth Security Guard (v2.0.0)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.engine.infra_backend_router import (  # noqa: E402
    audit_cli_command_safety,
    check_cloudflare_oauth_preflight,
    probe_local_infra_stack,
    select_edge_backend,
    validate_sql_read_only,
)


class TestInfraBackendRouterV2(unittest.TestCase):
    def test01_pii_forces_local_sqlite_wal(self) -> None:
        res = select_edge_backend({"has_pii_or_zdr": True, "needs_relational_sql": True})
        self.assertEqual(res["backend"], "LOCAL_SQLITE_WAL")
        self.assertIn("WAL", res["starter_config"]["pragma"])

    def test02_default_zero_gas_cloudflare_d1_r2(self) -> None:
        res = select_edge_backend({"project_slug": "demo-hud", "needs_blob_storage": True, "zero_idle_pause_required": True})
        self.assertEqual(res["backend"], "CLOUDFLARE_D1_R2")
        self.assertIn("[[d1_databases]]", res["starter_config"]["wrangler_toml"])
        self.assertIn("[[r2_buckets]]", res["starter_config"]["wrangler_toml"])

    def test03_realtime_nosql_routes_firebase(self) -> None:
        res = select_edge_backend({"realtime_sync": True, "needs_relational_sql": False})
        self.assertEqual(res["backend"], "FIREBASE_FIRESTORE")
        self.assertIn("request.auth != null", res["starter_config"]["firestore_rules"])

    def test04_supabase_includes_7day_pause_guard(self) -> None:
        res = select_edge_backend({"needs_relational_sql": True, "zero_idle_pause_required": False})
        self.assertEqual(res["backend"], "SUPABASE_POSTGRES")
        self.assertTrue(any("7 days" in p for p in res["pitfalls"]))

    def test05_forbidden_cli_commands_blocked(self) -> None:
        self.assertFalse(audit_cli_command_safety("wrangler auth token --json")["allowed"])
        self.assertFalse(audit_cli_command_safety("npx -y wrangler --version")["allowed"])
        self.assertTrue(audit_cli_command_safety("wrangler d1 list")["allowed"])

    def test06_sql_read_only_guard(self) -> None:
        self.assertTrue(validate_sql_read_only("SELECT 1;")["read_only"])
        self.assertTrue(validate_sql_read_only("PRAGMA table_list;")["read_only"])
        self.assertFalse(validate_sql_read_only("DROP TABLE users;")["read_only"])
        self.assertFalse(validate_sql_read_only("DELETE FROM sessions;")["read_only"])

    def test07_oauth_preflight_detects_env_conflicts_without_leaking_values(self) -> None:
        fake_probe = probe_local_infra_stack(env={"CLOUDFLARE_API_TOKEN": "super-secret-value", "CLOUDFLARE_AUTH_USE_KEYRING": "true"})
        self.assertNotIn("super-secret-value", str(fake_probe))
        pre = check_cloudflare_oauth_preflight(fake_probe)
        self.assertIn("CLOUDFLARE_API_TOKEN", pre["env_override_conflicts"])
        self.assertTrue(pre["keyring_enforced"])
        self.assertFalse(pre["ready_for_oauth"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
