from concurrent.futures import Future, ThreadPoolExecutor
from typing import Any, Dict

from .muse_cloud_hand import MuseCloudHandRunner, TaskRequest


class PhantomDualStreamAdapter:
    """
    Mounts the Tier-2 runner on PHANToM's non-blocking background stream so the
    local Tier 1A/1B threads never block on a cloud-hand task. Completion is
    handed back for Rust/Python governance sign-off; this adapter performs no
    network dispatch itself (Phase 3 is manual-handoff or simulated).
    """

    def __init__(self, runner: MuseCloudHandRunner) -> None:
        self.runner = runner
        self._cloud_stream = ThreadPoolExecutor(max_workers=2, thread_name_prefix="phantom-muse-hand")

    def dispatch_async(self, req: TaskRequest) -> Future[Dict[str, Any]]:
        return self._cloud_stream.submit(self.runner.execute, req)

    def shutdown(self) -> None:
        self._cloud_stream.shutdown(wait=True)
