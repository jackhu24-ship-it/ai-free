"""Manual-handoff bridge for the Tier-2 Muse executor.

Reality boundary: the Muse personal agent has no dispatch API used by this
module. The honest Phase-3 flow is: render a paste-ready ticket -> human runs
it inside Muse -> human returns the structured draft JSON -> local governance
verifies it. Nothing here talks to muse.ai over the network.
"""
from __future__ import annotations

import json
from typing import Any, Dict

from .muse_cloud_hand import TaskRequest

REQUIRED_RESPONSE_KEYS = ("status", "ticket_id", "notified", "zdr_cleared")


def render_ticket(req: TaskRequest) -> str:
    urls = "\n".join(f"- {u}" for u in req.target_urls) or "- (none)"
    return (
        f"[Muse dispatch ticket] task_id={req.task_id} type={req.task_type}\n"
        f"Targets:\n{urls}\n"
        f"Instruction:\n{req.prompt_body}\n"
        "Output contract: reply with JSON only, keys: "
        "status, ticket_id, notified, verified_items[{title,price,refundable,source_url}], "
        "requires_human_confirmation, audit_flags, zdr_cleared, timestamp. "
        "Every money/date/URL field must carry its original source URL. "
        "Stop at any send/checkout gate; draft only.\n"
    )


def parse_returned_draft(text: str) -> Dict[str, Any]:
    """Parse the human-returned Muse draft JSON and check the response contract."""
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("returned draft must be a JSON object")
    missing = [k for k in REQUIRED_RESPONSE_KEYS if k not in data]
    if missing:
        raise ValueError(f"returned draft missing required keys: {missing}")
    return data
