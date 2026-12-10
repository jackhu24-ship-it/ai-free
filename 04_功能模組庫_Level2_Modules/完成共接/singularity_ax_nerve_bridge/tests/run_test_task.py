import tempfile
from pathlib import Path
from src.runner import SingularityAXBridgeRunner
from src.kernels.ax_nerve_kernel import DestructiveUIBlockedError, VRAMHardFuseError


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        b = Path(tmp)
        runner = SingularityAXBridgeRunner(b / "scratch")

        # Scenario A: Golden Cross-App 3-Step Workflow (Learn -> 0-Token Replay)
        dag_steps = [
            {"app_id": "SIM_TOOL", "action_id": "RUN_SIM", "name": "Run Telemetry", "ax_path": "/app1/run", "undo_cmd": "UNDO_SIM"},
            {"app_id": "DOC_APP", "action_id": "PASTE_VAL", "name": "Password Field 123", "ax_path": "/app2/in", "undo_cmd": "CTRL_Z_DOC"},
            {"app_id": "EXPORT_CLI", "action_id": "SAVE_PDF", "name": "Save Report", "ax_path": "/app3/save", "undo_cmd": "DEL_TMP_PDF"},
        ]
        runner.execute_atomic_dag("GOLD-LEARN", ["PG-MOD-49", "PG-MOD-50"], dag_steps, 16.0, b / "audit")
        replay = runner.execute_atomic_dag("GOLD-REPLAY", ["PG-MOD-49", "PG-MOD-50"], dag_steps, 16.0, b / "audit")
        assert replay["status"] == "COMMITTED"
        assert replay["receipt"]["distilled"]["total_tokens"] == 0
        assert replay["receipt"]["zdr_residual_mb"] == 0.00

        # Scenario B: Chaos Step-3 Tree Diff Failure -> Atomic Reverse Rollback
        chaos_steps = [
            {"app_id": "APP_A", "action_id": "S1", "name": "Step 1", "undo_cmd": "ROLLBACK_S1"},
            {"app_id": "APP_B", "action_id": "S2", "name": "Step 2", "undo_cmd": "ROLLBACK_S2"},
            {"app_id": "APP_C", "action_id": "S3", "name": "Step 3", "tree_diff_ok": False, "undo_cmd": "ROLLBACK_S3"},
        ]
        chaos_out = runner.execute_atomic_dag("CHAOS-ROLLBACK", ["PG-MOD-49", "PG-MOD-50"], chaos_steps, 22.0, b / "audit")
        assert chaos_out["status"] == "ROLLED_BACK"
        assert chaos_out["rollback_log"] == ["ROLLBACK_S2", "ROLLBACK_S1"]
        assert chaos_out["receipt"]["zdr_residual_mb"] == 0.00

        # Chaos Destructive & 50GB Fuse
        blocked = False
        try:
            runner.execute_atomic_dag("CHAOS-DEL", ["PG-MOD-50"], [{"app_id": "X", "action_id": "X", "name": "Confirm Payment"}], 12.0, b / "audit")
        except DestructiveUIBlockedError:
            blocked = True
        assert blocked

        tripped = False
        try:
            runner.execute_atomic_dag("CHAOS-VRAM", ["PG-MOD-50"], [{"app_id": "X", "action_id": "X", "name": "Safe"}], 50.5, b / "audit")
        except VRAMHardFuseError:
            tripped = True
        assert tripped

    print("[ ALL 4 TASKS PASSED - PRODUCTION READY ]")


if __name__ == "__main__":
    main()
