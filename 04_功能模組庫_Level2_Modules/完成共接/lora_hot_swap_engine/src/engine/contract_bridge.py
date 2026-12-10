# -*- coding: utf-8 -*-
"""
PHANToM Grid - PG-MOD-LORA-ENGINE: Contract Bridge
Enforces strict Pydantic v2 validation to bridge Ollama LoRA outputs
into binary-compatible JSON contracts consumable by Rust operators.
"""
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator
import json


class TensorBBox(BaseModel):
    ymin: float = Field(..., ge=0.0, le=1.0)
    xmin: float = Field(..., ge=0.0, le=1.0)
    ymax: float = Field(..., ge=0.0, le=1.0)
    xmax: float = Field(..., ge=0.0, le=1.0)

    @field_validator('ymax')
    @classmethod
    def check_bbox_vertical(cls, v, info):
        if 'ymin' in info.data and v < info.data['ymin']:
            raise ValueError("ymax must be greater than or equal to ymin")
        return v


class SpecializedControlPayload(BaseModel):
    task_id: str = Field(..., min_length=4, description="Unique task tracing ID")
    adapter_name: str = Field(..., description="Target LoRA adapter identifier")
    action_opcode: str = Field(..., pattern=r"^(INFER_TENSOR|DAMPING_ADJUST|EMERGENCY_STOP)$")
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    bounding_box: Optional[TensorBBox] = Field(default=None)
    numerical_features: List[float] = Field(..., min_length=1, max_length=1024)


class ContractValidator:
    @staticmethod
    def validate_and_serialize(raw_llm_output: str) -> bytes:
        """
        Validate unstructured or JSON string and produce binary compact format
        ready for zero-copy IPC writing into /dev/shm.
        """
        try:
            cleaned_text = raw_llm_output.strip()
            if cleaned_text.startswith("```json"):
                cleaned_text = cleaned_text[7:-3].strip()
            elif cleaned_text.startswith("```"):
                cleaned_text = cleaned_text[3:-3].strip()
            
            parsed_dict = json.loads(cleaned_text)
            validated_contract = SpecializedControlPayload(**parsed_dict)
            
            # Produce compact binary byte stream
            return validated_contract.model_dump_json().encode('utf-8')
        except Exception as e:
            raise ValueError(f"[CONTRACT-MELTDOWN] Schema Validation Failed: {str(e)}")


if __name__ == "__main__":
    sample_output = '''
    {
        "task_id": "TSK-2026-001",
        "adapter_name": "automotive_harness_v1",
        "action_opcode": "INFER_TENSOR",
        "confidence_score": 0.992,
        "bounding_box": {"ymin": 0.1, "xmin": 0.2, "ymax": 0.8, "xmax": 0.9},
        "numerical_features": [12.4, -0.85, 3.14159, 108.0]
    }
    '''
    binary_payload = ContractValidator.validate_and_serialize(sample_output)
    print(f"[CONTRACT-SUCCESS] Validated payload ({len(binary_payload)} bytes): {binary_payload.decode('utf-8')}")
