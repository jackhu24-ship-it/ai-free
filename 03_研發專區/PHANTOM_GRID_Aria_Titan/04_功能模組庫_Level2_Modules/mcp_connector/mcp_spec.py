from dataclasses import dataclass
from typing import Dict, Any, Optional

MAX_PAYLOAD_BYTES = 64 * 1024
MAX_VRAM_GIB = 50.0

@dataclass(frozen=True)
class MCPRequest:
    jsonrpc: str
    method: str
    params: Dict[str, Any]
    id: Optional[Any] = None
    raw_size_bytes: int = 0

@dataclass
class MCPResponse:
    jsonrpc: str = "2.0"
    result: Optional[Dict[str, Any]] = None
    error: Optional[Dict[str, Any]] = None
    id: Optional[Any] = None
    audit_hash: str = ""
    residual_mb: float = 0.00

class MCPProtocolError(Exception):
    def __init__(self, code: int, message: str):
        super().__init__(message)
        self.code = code
        self.message = message
