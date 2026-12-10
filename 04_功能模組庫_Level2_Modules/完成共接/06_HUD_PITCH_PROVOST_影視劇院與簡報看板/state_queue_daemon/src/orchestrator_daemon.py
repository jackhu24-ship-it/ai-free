"""
PHANToM Grid - PG-MOD-39: Autonomous Multi-AI Relay Orchestrator Daemon
Polls state_bus.db and dispatches tasks across Local Rust, Local Ollama,
and Cloud HQ without human intervention.
Pure ASCII Compliant per Section 3.4.24.
"""
import threading
import time
from typing import Any, Callable, Dict, Optional

from .state_bus import StateBusDB


class AutonomousRelayDaemon:
    def __init__(
        self,
        db_path: str = "state_bus.db",
        poll_interval_sec: float = 0.2,
        handlers: Optional[Dict[str, Callable[[Dict[str, Any]], Dict[str, Any]]]] = None,
    ) -> None:
        self.db = StateBusDB(db_path)
        self.poll_interval_sec = poll_interval_sec
        self.handlers = handlers or {}
        self._running = False
        self._thread: Optional[threading.Thread] = None

    def register_brain_handler(
        self, brain_name: str, handler_fn: Callable[[Dict[str, Any]], Dict[str, Any]]
    ) -> None:
        self.handlers[brain_name] = handler_fn

    def process_once(self) -> int:
        events = self.db.fetch_pending_events(status_filter="READY_FOR_RELAY")
        processed_count = 0

        for ev in events:
            task_id = ev["task_id"]
            target_brain = ev["target_brain"]
            loop_count = int(ev.get("loop_count", 0))

            # Lock row to prevent duplicate dispatch
            self.db.upsert_task(
                task_id=task_id,
                module_id=ev["module_id"],
                current_stage=ev["current_stage"],
                target_brain=target_brain,
                status="DISPATCHING",
                loop_count=loop_count,
            )

            handler = self.handlers.get(target_brain)
            if handler is None:
                self.db.upsert_task(
                    task_id=task_id,
                    module_id=ev["module_id"],
                    current_stage=ev["current_stage"],
                    target_brain=target_brain,
                    status="NO_HANDLER_BOUND",
                    loop_count=loop_count,
                )
                continue

            # Execute downstream AI role automatically
            result = handler(ev)
            next_status = result.get("status", "COMPLETED")
            next_brain = result.get("next_brain", "NONE")
            next_stage = result.get("next_stage", "FINALIZED")

            self.db.upsert_task(
                task_id=task_id,
                module_id=ev["module_id"],
                current_stage=next_stage,
                target_brain=next_brain,
                status=next_status,
                loop_count=loop_count + 1,
            )
            processed_count += 1

        return processed_count

    def start_background(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._running = True

        def _loop() -> None:
            while self._running:
                self.process_once()
                time.sleep(self.poll_interval_sec)

        self._thread = threading.Thread(target=_loop, daemon=True)
        self._thread.start()

    def stop_background(self) -> None:
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2.0)

    def run_forever(self) -> None:
        self._running = True
        print("[DAEMON-ONLINE] PHANToM Grid Autonomous State Relay listening on state_bus.db...")
        while self._running:
            self.process_once()
            time.sleep(self.poll_interval_sec)

    def stop(self) -> None:
        self._running = False
