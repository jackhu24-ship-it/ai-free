"""
Phase 1: Ingress & Validation (Pydantic v2)
AutoCAD Routing and Geometry Contract Validation
"""
from typing import List, Literal, Optional
from pydantic import BaseModel, Field, model_validator


class LayerConfig(BaseModel):
    name: str = Field(..., description="Layer name conforming to ISO/CNS standards")
    color_index: int = Field(..., ge=1, le=255, description="AutoCAD Color Index (ACI 1-255)")
    linetype: Literal["Continuous", "CENTER", "HIDDEN", "Phantom"] = "Continuous"
    lineweight: float = Field(..., ge=0.0, le=2.11, description="Line weight in millimeters")


class GeometryNode(BaseModel):
    x: float
    y: float
    z: float = 0.0


class RoutingCommand(BaseModel):
    command_id: str = Field(..., description="Unique immutable transaction hash")
    layer: LayerConfig
    nodes: List[GeometryNode] = Field(..., min_length=2, description="Polyline vertices")
    fillet_radius: float = Field(0.0, ge=0.0, description="Corner fillet radius")
    is_closed: bool = False

    @model_validator(mode='after')
    def validate_geometry_integrity(self) -> 'RoutingCommand':
        # Ensure no duplicate consecutive identical nodes
        for i in range(len(self.nodes) - 1):
            curr, nxt = self.nodes[i], self.nodes[i + 1]
            if curr.x == nxt.x and curr.y == nxt.y and curr.z == nxt.z:
                raise ValueError(f"Duplicate consecutive nodes detected at index {i}")
        return self
