from __future__ import annotations
import json
import threading
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List

class PhantomEventBus:
    def __init__(self, queue_path: str = "phantom_event_bus.jsonl") -> None:
        self.queue_path = Path(queue_path)
        self._lock = threading.Lock()
        self._subscribers: Dict[str, List[Callable[[Dict[str, Any]], Any]]] = defaultdict(list)
        self.history: List[Dict[str, Any]] = []

    def subscribe(self, topic: str, handler: Callable[[Dict[str, Any]], Any]) -> None:
        with self._lock:
            self._subscribers[topic].append(handler)

    def publish(self, topic: str, source_module: str, payload: Dict[str, Any]) -> List[Any]:
        event = {
            "topic": topic,
            "source_module": source_module,
            "payload": payload,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        }
        with self._lock:
            self.history.append(event)
            self.queue_path.parent.mkdir(parents=True, exist_ok=True)
            with self.queue_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(event, sort_keys=True, ensure_ascii=False) + "\n")
            handlers = list(self._subscribers.get(topic, []))
        return [h(event) for h in handlers]
