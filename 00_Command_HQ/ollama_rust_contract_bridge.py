"""
PHANToM Grid - Ollama Vision to Rust Tensor Contract Bridge (PG-MOD-26)
Module: 00_Command_HQ / ollama_rust_contract_bridge.py
Compliance: Rule 125 (§3.4.49) / Rule 173 (CONTRACT-INTERFACE-MANDATE)
Architect: Supreme Sovereign Jack Hu (霸丸哥) & Commander Xiaomi
"""

import sys
import json
import hashlib
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field, field_validator

class DetectedEntity(BaseModel):
    label: str = Field(..., description="Detected object label")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Inference confidence score")
    bbox_normalized: List[float] = Field(..., min_length=4, max_length=4, description="[x_min, y_min, x_max, y_max] in 0.0~1.0")

class OllamaVisionRawOutput(BaseModel):
    """
    Unstructured/Semi-structured model representation from Ollama Vision (LLaVA / Moondream).
    """
    prompt_query: str
    raw_response: str
    detected_entities: List[DetectedEntity] = Field(default_factory=list)
    timestamp: float

class RustTensorBoundaryContract(BaseModel):
    """
    Strictly-typed numeric tensor contract consumable directly by Rust SIMD microkernel.
    """
    contract_id: str
    num_entities: int
    feature_matrix: List[List[float]] = Field(..., description="Flattened or 2D float tensor for Rust SIMD")
    entity_class_ids: List[int] = Field(..., description="Integer categorical IDs")
    spatial_coords: List[List[float]] = Field(..., description="Normalized 4-vector per object")
    checksum_sha256: str = Field(..., description="Cryptographic integrity hash")

    @field_validator("feature_matrix")
    def check_dimensions(cls, v):
        for row in v:
            if len(row) != 8:
                raise ValueError(f"Each feature vector must be exactly 8-dimensional for SIMD alignment, got {len(row)}")
        return v

class OllamaToRustContractBridge:
    """
    Transforms loose Ollama natural language / vision outputs into strongly-typed Rust structs.
    """
    LABEL_TO_ID_MAP = {
        "wire": 1,
        "connector": 2,
        "terminal": 3,
        "harness": 4,
        "pin": 5,
        "fuse": 6,
        "ground": 7,
        "ecu": 8,
        "obstacle": 99
    }

    @classmethod
    def transform(cls, ollama_output: OllamaVisionRawOutput) -> RustTensorBoundaryContract:
        entities = ollama_output.detected_entities
        num_entities = len(entities)
        
        feature_matrix = []
        entity_class_ids = []
        spatial_coords = []

        for ent in entities:
            class_id = cls.LABEL_TO_ID_MAP.get(ent.label.lower(), 0)
            entity_class_ids.append(class_id)
            spatial_coords.append(ent.bbox_normalized)

            # 8-dim SIMD vector: [class_id, conf, x0, y0, x1, y1, width, height]
            x0, y0, x1, y1 = ent.bbox_normalized
            w = max(0.0, x1 - x0)
            h = max(0.0, y1 - y0)
            simd_row = [float(class_id), float(ent.confidence), x0, y0, x1, y1, w, h]
            feature_matrix.append(simd_row)

        # Compute checksum for tamper-proof handoff to Rust
        raw_payload = f"{num_entities}:{entity_class_ids}:{spatial_coords}".encode("utf-8")
        checksum = hashlib.sha256(raw_payload).hexdigest()

        return RustTensorBoundaryContract(
            contract_id=f"CONTRACT-RUST-{checksum[:12].upper()}",
            num_entities=num_entities,
            feature_matrix=feature_matrix,
            entity_class_ids=entity_class_ids,
            spatial_coords=spatial_coords,
            checksum_sha256=checksum
        )

def run_self_test():
    sample_ollama = OllamaVisionRawOutput(
        prompt_query="Identify harness connectors and terminals in this image",
        raw_response="Detected one 32-pin connector and two crimped terminals.",
        detected_entities=[
            DetectedEntity(label="connector", confidence=0.98, bbox_normalized=[0.1, 0.2, 0.4, 0.6]),
            DetectedEntity(label="terminal", confidence=0.95, bbox_normalized=[0.5, 0.3, 0.55, 0.35]),
            DetectedEntity(label="terminal", confidence=0.93, bbox_normalized=[0.6, 0.3, 0.65, 0.35])
        ],
        timestamp=1794682000.0
    )

    rust_contract = OllamaToRustContractBridge.transform(sample_ollama)
    print("=" * 60)
    print("✅ [BRIDGE-SUCCESS] Ollama Vision output successfully bridged to Rust Struct:")
    print(f"Contract ID: {rust_contract.contract_id}")
    print(f"Num Entities: {rust_contract.num_entities}")
    print(f"Class IDs: {rust_contract.entity_class_ids}")
    print(f"Checksum: {rust_contract.checksum_sha256}")
    print(f"SIMD Matrix Row 0: {rust_contract.feature_matrix[0]}")
    print("=" * 60)
    return True

if __name__ == "__main__":
    run_self_test()
