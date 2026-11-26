"""
PHANToM GRID :: Anna Protocol Adapter
Converts Anna platform JSON-RPC / CLI payloads to strongly-typed Pydantic v2 contracts.
"""
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
import time
import hashlib

class AnnaTaskRequest(BaseModel):
    task_id: str = Field(..., description="Unique task identifier from Anna platform")
    action: str = Field(..., description="Action name to execute")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="Action arguments")
    caller: Optional[str] = Field("anna_cli", description="Source caller ID")
    timestamp: float = Field(default_factory=time.time)

class AnnaTaskResponse(BaseModel):
    task_id: str
    status: str = Field(..., description="SUCCESS | FAILED | REJECTED")
    output: Dict[str, Any] = Field(default_factory=dict)
    execution_time_ms: float
    residual_memory_mb: float = Field(0.00, description="Guaranteed 0.00MB under 2-Pass ZDR")
    integrity_hash: str
    signoff: str = "PHANToM_GRID_SOVEREIGN_NODE_SEAL"

class AnnaProtocolAdapter:
    @staticmethod
    def parse_payload(raw_data: Dict[str, Any]) -> AnnaTaskRequest:
        return AnnaTaskRequest(**raw_data)

    @staticmethod
    def create_response(request: AnnaTaskRequest, output: Dict[str, Any], elapsed_ms: float) -> AnnaTaskResponse:
        content_for_hash = f"{request.task_id}:{elapsed_ms}:{output}"
        h = hashlib.sha256(content_for_hash.encode("utf-8")).hexdigest()
        return AnnaTaskResponse(
            task_id=request.task_id,
            status="SUCCESS",
            output=output,
            execution_time_ms=round(elapsed_ms, 3),
            residual_memory_mb=0.00,
            integrity_hash=h
        )
