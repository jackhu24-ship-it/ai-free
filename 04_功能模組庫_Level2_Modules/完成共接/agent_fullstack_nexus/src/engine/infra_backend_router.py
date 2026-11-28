"""Zero-GAS Edge Database Router, Live CLI Prober & Cloudflare OAuth Security Guard (v2.0.0).

Deep-water engineering absorbed & upgraded from cloudflare-d1-oauth-agent-guide v1.1
and claude-code-lazy-packs (Firebase / Supabase / Cloudflare D1+R2):
  1. ZDR/PII hard override -> LOCAL_SQLITE_WAL.
  2. Read-only local CLI probe (NEVER calls `npx -y` which mutates cache).
  3. Env-var existence check ONLY (NEVER reads or prints secret values; blocks
     `wrangler auth token` credential-leak commands).
  4. Enforces `CLOUDFLARE_AUTH_USE_KEYRING=true` for encrypted OS keyring storage.
  5. Read-only SQL smoke guard blocking destructive DDL/DML statements.
"""
from __future__ import annotations

import os
import re
import shutil
from typing import Any, Dict, List, Optional, Sequence

SENSITIVE_ENV_NAMES = (
    "CLOUDFLARE_API_TOKEN",
    "CLOUDFLARE_API_KEY",
    "CLOUDFLARE_ACCOUNT_ID",
    "CLOUDFLARE_EMAIL",
    "SUPABASE_ACCESS_TOKEN",
    "FIREBASE_TOKEN",
)

FORBIDDEN_CLI_PATTERNS = (
    re.compile(r"\bwrangler\s+auth\s+token\b", re.I),
    re.compile(r"\bnpx\s+-y\b", re.I),
)

DESTRUCTIVE_SQL_RE = re.compile(
    r"\b(DROP|TRUNCATE|ALTER|DELETE|UPDATE|INSERT|REPLACE|ATTACH|DETACH)\b",
    re.I,
)


def probe_local_infra_stack(env: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    """Strictly read-only probe of local CLIs and sensitive env-var existence (no values printed)."""
    environ = env if env is not None else dict(os.environ)
    tools = ("node", "npm", "npx", "wrangler", "firebase", "supabase", "gh", "nlm", "uv")
    cli_paths = {t: shutil.which(t) for t in tools}
    env_present = {name: (name in environ and bool(environ[name])) for name in SENSITIVE_ENV_NAMES}
    return {
        "cli_paths": cli_paths,
        "env_var_present_only": env_present,
        "keyring_flag_set": environ.get("CLOUDFLARE_AUTH_USE_KEYRING", "").lower() == "true",
    }


def audit_cli_command_safety(command: str) -> Dict[str, Any]:
    """Block credential-leaking or unconsented cache-mutating CLI commands."""
    reasons: List[str] = []
    for rx in FORBIDDEN_CLI_PATTERNS:
        if rx.search(command):
            reasons.append(f"Forbidden pattern matched: {rx.pattern}")
    return {"allowed": len(reasons) == 0, "reasons": reasons}


def validate_sql_read_only(sql: str) -> Dict[str, Any]:
    """Enforce read-only SQL for D1/SQLite/Postgres smoke verification."""
    cleaned = re.sub(r"--[^\n]*", "", sql).strip()
    if not cleaned:
        return {"read_only": False, "reason": "Empty SQL statement"}
    m = DESTRUCTIVE_SQL_RE.search(cleaned)
    if m:
        return {"read_only": False, "reason": f"Mutating/destructive SQL blocked: {m.group(1).upper()}"}
    if not re.match(r"^(SELECT|PRAGMA|EXPLAIN|SHOW)\b", cleaned, re.I):
        return {"read_only": False, "reason": "Only SELECT/PRAGMA/EXPLAIN/SHOW allowed in read-only smoke mode"}
    return {"read_only": True, "reason": "OK"}


def check_cloudflare_oauth_preflight(
    probe: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """4-stage Cloudflare OAuth preflight check (Keyring, CLI source, env override conflicts)."""
    info = probe or probe_local_infra_stack()
    env_flags = info.get("env_var_present_only", {})
    conflicts = [k for k in ("CLOUDFLARE_API_TOKEN", "CLOUDFLARE_API_KEY", "CLOUDFLARE_ACCOUNT_ID") if env_flags.get(k)]
    wrangler_ready = bool(info.get("cli_paths", {}).get("wrangler"))
    return {
        "wrangler_installed": wrangler_ready,
        "keyring_enforced": bool(info.get("keyring_flag_set", False)),
        "env_override_conflicts": conflicts,
        "required_login_env": {"CLOUDFLARE_AUTH_USE_KEYRING": "true"},
        "smoke_verify_cmd": "wrangler d1 list",
        "ready_for_oauth": wrangler_ready and (len(conflicts) == 0),
    }


def select_edge_backend(workload: Dict[str, Any]) -> Dict[str, Any]:
    """Deterministically select the optimal database/edge backend and starter config."""
    has_pii = bool(workload.get("has_pii_or_zdr", False))
    offline_first = bool(workload.get("offline_first", False))
    needs_sql = bool(workload.get("needs_relational_sql", False))
    needs_blobs = bool(workload.get("needs_blob_storage", False))
    zero_idle_pause = bool(workload.get("zero_idle_pause_required", True))
    realtime_sync = bool(workload.get("realtime_sync", False))
    project_slug = str(workload.get("project_slug", "phantom-edge-app")).strip() or "phantom-edge-app"

    guardrails: List[str] = [
        "NEVER expose LLM/DB secret API keys in browser HTML/JS; proxy via Worker/Server only.",
        "NEVER run `wrangler auth token` or print secret env var values.",
        "Validate input payloads and enforce rate/cost caps on every public endpoint.",
    ]

    if has_pii or offline_first:
        return {
            "backend": "LOCAL_SQLITE_WAL",
            "reason": "PII/ZDR or offline-first constraint forbids third-party consumer cloud storage.",
            "pitfalls": ["Run 3-Pass ZDR wipe on scratch exports; keep DB inside local SSOT."],
            "guardrails": guardrails,
            "starter_config": {
                "pragma": "PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL; PRAGMA foreign_keys=ON;",
            },
        }

    if realtime_sync and not needs_sql:
        return {
            "backend": "FIREBASE_FIRESTORE",
            "reason": "Fast realtime document sync, generous free tier, zero 7-day idle pause, official MCP (`firebase-tools mcp`).",
            "pitfalls": ["Lock Firestore Security Rules before launch; never leave allow read, write: if true."],
            "guardrails": guardrails,
            "starter_config": {
                "mcp_cmd": "npx firebase-tools mcp",
                "firestore_rules": (
                    "rules_version = '2';\nservice cloud.firestore {\n  match /databases/{database}/documents {\n"
                    "    match /{document=**} { allow read, write: if request.auth != null; }\n  }\n}\n"
                ),
            },
        }

    if needs_sql and not zero_idle_pause:
        return {
            "backend": "SUPABASE_POSTGRES",
            "reason": "Full PostgreSQL + RLS + official MCP server support.",
            "pitfalls": [
                "Free tier pauses after 7 days of inactivity: schedule a lightweight keep-alive cron ping.",
                "Enable Row Level Security (RLS) on every public table.",
            ],
            "guardrails": guardrails,
            "starter_config": {
                "keepalive_cron": "0 9 */5 * * # ping health table every 5 days to prevent 7-day free-tier pause",
                "rls_sql": "ALTER TABLE items ENABLE ROW LEVEL SECURITY;",
            },
        }

    r2_block = (
        f'\n[[r2_buckets]]\nbinding = "ASSETS_R2"\nbucket_name = "{project_slug}-assets"\n'
        if needs_blobs
        else ""
    )
    return {
        "backend": "CLOUDFLARE_D1_R2",
        "reason": "Zero-GAS single OAuth (CLOUDFLARE_AUTH_USE_KEYRING=true), edge SQLite (D1) + optional R2, zero idle pause.",
        "pitfalls": [
            "Bind secrets via `wrangler secret put` (never commit keys in wrangler.toml).",
            "Run read-only D1 smoke check (`wrangler d1 list`) before exposing write routes.",
        ],
        "guardrails": guardrails,
        "starter_config": {
            "wrangler_toml": (
                f'name = "{project_slug}"\nmain = "src/index.ts"\ncompatibility_date = "2026-10-01"\n\n'
                f'[[d1_databases]]\nbinding = "DB"\ndatabase_name = "{project_slug}-db"\n'
                f'database_id = "REPLACE_WITH_D1_UUID"\n{r2_block}'
            )
        },
    }
