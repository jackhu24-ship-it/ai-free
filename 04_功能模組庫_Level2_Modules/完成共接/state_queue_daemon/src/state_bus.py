"""
PHANToM Grid - PG-MOD-39: Global SQLite State Bus (WAL Mode)
Replaces manual handoff text with deterministic state transitions.
Supports canonical tables: tasks, state_snapshots, worm_receipts,
plus distilled_skills and hitl_gates for 7-inch HUD & Pre-ZDR evolution.
Pure ASCII Compliant per Section 3.4.24.
"""
import contextlib
import json
import os
import sqlite3
import time
from typing import Any, Dict, Iterator, List


class StateBusDB:
    def __init__(self, db_path: str = "state_bus.db") -> None:
        self.db_path = db_path
        parent = os.path.dirname(os.path.abspath(db_path))
        if parent and not os.path.exists(parent):
            os.makedirs(parent, exist_ok=True)
        self._init_schema()

    @contextlib.contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path, timeout=10.0)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute("PRAGMA synchronous=NORMAL;")
            conn.execute("PRAGMA busy_timeout=5000;")
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    task_id TEXT PRIMARY KEY,
                    module_id TEXT NOT NULL,
                    current_stage TEXT NOT NULL,
                    target_brain TEXT NOT NULL,
                    status TEXT NOT NULL,
                    loop_count INTEGER DEFAULT 0,
                    updated_at REAL NOT NULL
                );

                CREATE TABLE IF NOT EXISTS state_snapshots (
                    snapshot_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task_id TEXT NOT NULL,
                    source_brain TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    vram_peak_mb REAL DEFAULT 0.0,
                    damping_scalar REAL DEFAULT 1.0,
                    created_at REAL NOT NULL,
                    FOREIGN KEY(task_id) REFERENCES tasks(task_id)
                );

                CREATE TABLE IF NOT EXISTS worm_receipts (
                    receipt_id TEXT PRIMARY KEY,
                    task_id TEXT NOT NULL,
                    zdr_residual_mb REAL NOT NULL,
                    sha256_hash TEXT NOT NULL,
                    sealed_at REAL NOT NULL
                );

                CREATE TABLE IF NOT EXISTS distilled_skills (
                    skill_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    fault_signature TEXT UNIQUE NOT NULL,
                    recommended_damping REAL NOT NULL,
                    lora_rank INTEGER NOT NULL DEFAULT 4,
                    hit_count INTEGER DEFAULT 1,
                    updated_at REAL NOT NULL
                );

                CREATE TABLE IF NOT EXISTS hitl_gates (
                    task_id TEXT PRIMARY KEY,
                    module_id TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    decision TEXT NOT NULL DEFAULT 'PENDING_COMMANDER',
                    decided_at REAL NOT NULL
                );

                CREATE TABLE IF NOT EXISTS cognitive_memory_vault (
                    memory_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    memory_key TEXT UNIQUE NOT NULL,
                    task_id TEXT NOT NULL,
                    module_id TEXT NOT NULL,
                    category TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    context_json TEXT NOT NULL,
                    reinforcement_score REAL DEFAULT 1.0,
                    times_recalled INTEGER DEFAULT 0,
                    staged_at REAL NOT NULL,
                    last_recalled_at REAL
                );
                CREATE INDEX IF NOT EXISTS idx_cog_mem_module ON cognitive_memory_vault(module_id);
                CREATE INDEX IF NOT EXISTS idx_cog_mem_cat ON cognitive_memory_vault(category);
                """
            )

    def upsert_task(
        self,
        task_id: str,
        module_id: str,
        current_stage: str,
        target_brain: str,
        status: str,
        loop_count: int = 0,
    ) -> None:
        now = time.time()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO tasks (task_id, module_id, current_stage, target_brain, status, loop_count, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(task_id) DO UPDATE SET
                    current_stage = excluded.current_stage,
                    target_brain = excluded.target_brain,
                    status = excluded.status,
                    loop_count = excluded.loop_count,
                    updated_at = excluded.updated_at;
                """,
                (task_id, module_id, current_stage, target_brain, status, loop_count, now),
            )

    def fetch_pending_events(self, status_filter: str = "READY_FOR_RELAY") -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT t.*, s.payload_json, s.vram_peak_mb, s.damping_scalar
                FROM tasks t
                LEFT JOIN state_snapshots s
                  ON s.snapshot_id = (
                      SELECT MAX(snapshot_id) FROM state_snapshots WHERE task_id = t.task_id
                  )
                WHERE t.status = ?
                ORDER BY t.updated_at ASC;
                """,
                (status_filter,),
            ).fetchall()
            out: List[Dict[str, Any]] = []
            for r in rows:
                d = dict(r)
                raw_payload = d.get("payload_json") or "{}"
                try:
                    d["payload"] = json.loads(raw_payload)
                except Exception:
                    d["payload"] = {}
                out.append(d)
            return out

    def upsert_distilled_skill(
        self,
        fault_signature: str,
        recommended_damping: float,
        vram_peak_mb: float,
        worm_receipt: str,
    ) -> None:
        now = time.time()
        with self._connect() as conn:
            existing = conn.execute(
                "SELECT occurrence_count, recommended_damping FROM distilled_skills WHERE fault_signature = ?;",
                (fault_signature,),
            ).fetchone()
            if existing is None:
                conn.execute(
                    """
                    INSERT INTO distilled_skills (
                        fault_signature, recommended_damping, occurrence_count,
                        last_vram_peak_mb, worm_receipt, updated_at
                    ) VALUES (?, ?, 1, ?, ?, ?);
                    """,
                    (fault_signature, float(recommended_damping), float(vram_peak_mb), worm_receipt, now),
                )
            else:
                new_count = int(existing["occurrence_count"]) + 1
                blended = round(
                    (float(existing["recommended_damping"]) * int(existing["occurrence_count"]) + float(recommended_damping))
                    / new_count,
                    4,
                )
                conn.execute(
                    """
                    UPDATE distilled_skills
                    SET recommended_damping = ?, occurrence_count = ?,
                        last_vram_peak_mb = ?, worm_receipt = ?, updated_at = ?
                    WHERE fault_signature = ?;
                    """,
                    (blended, new_count, float(vram_peak_mb), worm_receipt, now, fault_signature),
                )

    def lock_hitl_gate(
        self, task_id: str, module_id: str, reason: str, confidence: float
    ) -> None:
        now = time.time()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO hitl_gates (
                    task_id, module_id, reason, confidence, decision, decided_at
                ) VALUES (?, ?, ?, ?, 'PENDING_COMMANDER', ?);
                """,
                (task_id, module_id, reason, float(confidence), now),
            )

    def resolve_hitl_gate(self, task_id: str, decision: str) -> bool:
        now = time.time()
        normalized = decision.upper().strip()
        if normalized not in ("APPROVED", "REJECTED"):
            raise ValueError(f"Invalid HITL decision: {decision}")
        with self._connect() as conn:
            cur = conn.execute(
                "UPDATE hitl_gates SET decision = ?, decided_at = ? WHERE task_id = ?;",
                (normalized, now, task_id),
            )
            return cur.rowcount > 0

    def stage_cognitive_memory(
        self,
        task_id: str,
        module_id: str,
        category: str,
        summary: str,
        context: Dict[str, Any],
        memory_key: Any = None,
        score: float = 1.0,
    ) -> str:
        """
        Pre-ZDR Cognitive Memory Staging:
        Persists distilled experience, lessons learned, and execution parameters
        into persistent cognitive_memory_vault immediately BEFORE physical ZDR zeroing.
        Accumulates long-term wisdom so AI becomes increasingly intelligent across tasks.
        """
        import hashlib
        now = time.time()
        ctx_str = json.dumps(context, ensure_ascii=True, sort_keys=True)
        if not memory_key:
            raw_sig = f"{module_id}:{category}:{summary}:{ctx_str}".encode("ascii", "ignore")
            memory_key = f"MEM-{hashlib.sha256(raw_sig).hexdigest()[:16].upper()}"

        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO cognitive_memory_vault (
                    memory_key, task_id, module_id, category, summary,
                    context_json, reinforcement_score, times_recalled, staged_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, 0, ?)
                ON CONFLICT(memory_key) DO UPDATE SET
                    task_id = excluded.task_id,
                    summary = excluded.summary,
                    context_json = excluded.context_json,
                    reinforcement_score = round((cognitive_memory_vault.reinforcement_score + excluded.reinforcement_score) / 2.0, 4),
                    staged_at = excluded.staged_at;
                """,
                (memory_key, task_id, module_id, category, summary, ctx_str, float(score), now),
            )

        # Trigger automatic JSON snapshot backup
        self.export_cognitive_memory_json()
        return memory_key

    def recall_cognitive_memory(
        self,
        module_id: Any = None,
        category: Any = None,
        limit: int = 10,
    ) -> List[Dict[str, Any]]:
        """
        Retrieves accumulated cognitive wisdom for prior experience injection.
        Increments recall frequency so frequently validated insights gain prominence.
        """
        now = time.time()
        clauses = []
        params = []
        if module_id:
            clauses.append("module_id = ?")
            params.append(module_id)
        if category:
            clauses.append("category = ?")
            params.append(category)

        where_sql = ("WHERE " + " AND ".join(clauses)) if clauses else ""
        sql = f"""
            SELECT * FROM cognitive_memory_vault
            {where_sql}
            ORDER BY reinforcement_score DESC, staged_at DESC
            LIMIT ?;
        """
        params.append(limit)

        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()
            out = []
            for r in rows:
                d = dict(r)
                try:
                    d["context"] = json.loads(d["context_json"])
                except Exception:
                    d["context"] = {}
                out.append(d)
                # Increment recall metric
                d["times_recalled"] = int(d.get("times_recalled", 0)) + 1
                conn.execute(
                    "UPDATE cognitive_memory_vault SET times_recalled = times_recalled + 1, last_recalled_at = ? WHERE memory_id = ?;",
                    (now, d["memory_id"]),
                )
            return out

    def export_cognitive_memory_json(self, export_path: Any = None) -> str:
        """Exports all accumulated cognitive memories to a persistent JSON snapshot."""
        if export_path is None:
            export_path = os.path.join(
                os.path.dirname(os.path.abspath(self.db_path)), "data", "cognitive_memory_store.json"
            )
        os.makedirs(os.path.dirname(export_path), exist_ok=True)
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM cognitive_memory_vault ORDER BY memory_id ASC;"
            ).fetchall()
            vault_data = []
            for r in rows:
                item = dict(r)
                try:
                    item["context"] = json.loads(item["context_json"])
                except Exception:
                    item["context"] = {}
                vault_data.append(item)

        with open(export_path, "w", encoding="utf-8") as f:
            json.dump({"total_memories": len(vault_data), "memories": vault_data}, f, indent=2)
        return export_path

    def get_summary(self) -> Dict[str, Any]:
        with self._connect() as conn:
            pending = conn.execute(
                "SELECT COUNT(*) AS c FROM tasks WHERE status = 'READY_FOR_RELAY';"
            ).fetchone()["c"]
            completed = conn.execute(
                "SELECT COUNT(*) AS c FROM tasks WHERE status = 'COMPLETED';"
            ).fetchone()["c"]
            skills = conn.execute("SELECT COUNT(*) AS c FROM distilled_skills;").fetchone()["c"]
            hitl_pending = conn.execute(
                "SELECT COUNT(*) AS c FROM hitl_gates WHERE decision = 'PENDING_COMMANDER';"
            ).fetchone()["c"]
            worm_total = conn.execute("SELECT COUNT(*) AS c FROM worm_receipts;").fetchone()["c"]
            cog_memories = conn.execute(
                "SELECT COUNT(*) AS c FROM cognitive_memory_vault;"
            ).fetchone()["c"]
        return {
            "pending_events": int(pending),
            "completed_events": int(completed),
            "distilled_skills": int(skills),
            "hitl_pending": int(hitl_pending),
            "worm_receipts_total": int(worm_total),
            "cognitive_memories_total": int(cog_memories),
        }
