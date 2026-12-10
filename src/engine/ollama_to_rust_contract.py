"""
PHANToM Grid - Ollama-to-Rust Strong-Type Contract Bridge (PG-MOD-26)
Enforces Pydantic v2 schema validation to bridge unstructured Ollama vision/chat
outputs directly into strict JSON structures readable by Rust tensor operators.
"""
import json
from typing import List, Optional
from pydantic import BaseModel, Field, ValidationError

class TensorControlCommand(BaseModel):
    action: str = Field(..., description="Target operation code (e.g., 'INFER_TENSOR', 'DAMPING_ADJUST')")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Ollama inference confidence")
    bounding_box: Optional[List[float]] = Field(default=None, description="Normalized [ymin, xmin, ymax, xmax] if visual input")
    tensor_weights: List[float] = Field(..., description="Extracted numerical features or parameters for Rust kernel")

class OllamaToRustBridge:
    @staticmethod
    def translate_and_validate(ollama_raw_output: str) -> str:
        """
        Takes raw text/JSON string from Ollama, validates it against Pydantic schema,
        and serializes it into a rigid, Rust-compatible JSON string.
        """
        try:
            # Step 1: Parse raw string as JSON (assuming Ollama is prompted to output JSON)
            data = json.loads(ollama_raw_output)
            
            # Step 2: Validate via Pydantic v2 strong-typed contract
            validated_contract = TensorControlCommand(**data)
            
            # Step 3: Export to strict JSON for Rust FFI / Zero-copy consumption
            rust_ready_json = str(validated_contract.model_dump_json(indent=2))
            print("[CONTRACT-BRIDGE-SUCCESS] Ollama output successfully translated to rigid Rust contract.")
            return rust_ready_json

        except json.JSONDecodeError as e:
            raise ValueError(f"[CONTRACT-ERROR] Ollama output is not valid JSON: {e}")
        except ValidationError as e:
            raise ValueError(f"[CONTRACT-ERROR] Contract schema validation failed: {e}")

if __name__ == "__main__":
    # Example simulated raw output from Ollama Vision model
    simulated_ollama_json = '''
    {
        "action": "INFER_TENSOR",
        "confidence_score": 0.98,
        "bounding_box": [0.12, 0.34, 0.56, 0.78],
        "tensor_weights": [1.12, -0.45, 3.89, 0.00]
    }
    '''
    
    # Execute bridge translation
    rust_payload = OllamaToRustBridge.translate_and_validate(simulated_ollama_json)
    print("\n--- [Rust-Ready Payload] ---")
    print(rust_payload)
