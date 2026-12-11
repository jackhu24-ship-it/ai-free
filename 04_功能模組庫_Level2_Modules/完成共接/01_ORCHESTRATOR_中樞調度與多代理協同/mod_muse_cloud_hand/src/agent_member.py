"""球球 (QiuQiu) as a PHANToM Grid Python swarm member.

球球 is the commander's Meta Muse personal agent (Tier 2, cloud Secure VM).
This module registers that cloud hand as a first-class Python agent in the
PHANToM roster WITHOUT pretending a dispatch API exists:

- ``dispatch()``          async path through the dual-stream adapter
                          (simulated/test executor, or any future executor).
- ``prepare_ticket()``    MANUAL_HANDOFF path: Phase 1/2 validation, then a
                          paste-ready ticket for a human to run inside Muse.
- ``ingest_returned_draft()``  governance re-verification of the JSON draft
                          the human brings back from 球球.

The roster is intentionally minimal (register/get/list/dispatch-by-id) so a
swarm orchestrator can treat 球球 like any other member agent.
"""
from __future__ import annotations

from concurrent.futures import Future
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from .manual_handoff import parse_returned_draft, render_ticket
from .muse_cloud_hand import ExecutionContext, MuseCloudHandRunner, TaskRequest
from .pipeline_integration import PhantomDualStreamAdapter


@dataclass(frozen=True)
class AgentCard:
    agent_id: str = "mod_muse_cloud_hand.qiuqiu"
    display_name: str = "球球"
    module_id: str = "PG-MOD-107-MUSE-CLOUD-HAND"
    tier: int = 2
    executor_mode: str = "MANUAL_HANDOFF"
    capabilities: Tuple[str, ...] = (
        "scheduled_monitor",   # 24H silent web patrol
        "price_compare",       # cross-site price drafts
        "inbox_triage",        # mailbox/calendar first-pass drafts
        "spaces_board",        # lightweight tracking boards
    )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "agent_id": self.agent_id,
            "display_name": self.display_name,
            "module_id": self.module_id,
            "tier": self.tier,
            "executor_mode": self.executor_mode,
            "capabilities": list(self.capabilities),
        }


class MuseAgentMember:
    """球球 — Tier-2 swarm member backed by MuseCloudHandRunner governance."""

    def __init__(
        self,
        runner: Optional[MuseCloudHandRunner] = None,
        card: Optional[AgentCard] = None,
    ) -> None:
        self.card = card or AgentCard()
        self.runner = runner or MuseCloudHandRunner(executor_mode="MANUAL_HANDOFF")
        self._adapter = PhantomDualStreamAdapter(self.runner)
        self._pending: Dict[str, ExecutionContext] = {}

    # -- async simulated/executor path (tests, dry-runs, future executors) --
    def dispatch(self, req: TaskRequest) -> Future[Dict[str, Any]]:
        return self._adapter.dispatch_async(req)

    # -- manual-handoff path (the real 球球 route today) --
    def prepare_ticket(self, req: TaskRequest) -> Tuple[str, str]:
        """Validate (Phase 1+2), stash context, render the paste-ready ticket."""
        ctx = self.runner._phase1_ingress(req)
        ctx = self.runner._phase2_staging(ctx)
        self._pending[req.task_id] = ctx
        return render_ticket(req), ctx.ticket_id

    def ingest_returned_draft(self, task_id: str, returned_json_text: str) -> Dict[str, Any]:
        """Re-verify a draft brought back from 球球 through Phase-4 governance."""
        parsed = parse_returned_draft(returned_json_text)
        ctx = self._pending.pop(task_id)
        flags = parsed.get("audit_flags") or []
        raw_draft = {
            "has_delta": bool(parsed.get("verified_items")),
            "prompt_injection_detected": (
                str(parsed.get("status", "")).startswith("CIRCUIT_OPEN")
                or any("INJECTION" in str(f) or "BLOCKED" in str(f) for f in flags)
            ),
            "items": parsed.get("verified_items") or [],
        }
        return self.runner._phase4_governance(ctx, raw_draft)

    def health(self) -> Dict[str, Any]:
        return {
            **self.card.to_dict(),
            "pending_tickets": len(self._pending),
            "weekly_quota_ratio_estimate": self.runner.weekly_quota_used_ratio,
            "status": "READY_MANUAL_HANDOFF",
        }

    def shutdown(self) -> None:
        self._adapter.shutdown()


def make_qiuqiu_member(runner: Optional[MuseCloudHandRunner] = None) -> MuseAgentMember:
    return MuseAgentMember(runner=runner)


class AgentRoster:
    """Minimal swarm roster: 球球 registers alongside local Tier-1 agents."""

    def __init__(self) -> None:
        self._members: Dict[str, Any] = {}

    def register(self, member: Any) -> Dict[str, Any]:
        card = member.card
        if card.agent_id in self._members:
            raise ValueError(f"duplicate agent_id: {card.agent_id}")
        self._members[card.agent_id] = member
        return card.to_dict()

    def get(self, agent_id: str) -> Any:
        return self._members[agent_id]

    def list_members(self) -> List[Dict[str, Any]]:
        return [m.card.to_dict() for m in self._members.values()]

    def dispatch(self, agent_id: str, req: TaskRequest) -> Future[Dict[str, Any]]:
        return self.get(agent_id).dispatch(req)

    @classmethod
    def with_qiuqiu(cls, runner: Optional[MuseCloudHandRunner] = None) -> "AgentRoster":
        roster = cls()
        roster.register(make_qiuqiu_member(runner=runner))
        return roster
