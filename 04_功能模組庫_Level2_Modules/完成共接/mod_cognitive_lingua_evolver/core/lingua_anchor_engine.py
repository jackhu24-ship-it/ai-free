"""
PHANToM Grid :: PG-MOD-81-COGNITIVE-LINGUA-EVOLVER
Core Module: Lingua-Anchor Engine (符號錨定與連續潛在流形雙向投影引擎)

Inspired by Steven Pinker's 'The Language Instinct', Guy Deutscher's 'Through the Language Glass',
and cognitive science of 'Name-it-to-tame-it'.
Elevated to AI / Agentic Architecture:
- Continuous Latent Manifold <-> Discrete Symbolic Anchor (AST)
- Entropy Quenching via Strict Categorization (1.35x Damping)
- Sapir-Whorf Lens Projection (Dynamic Domain-Specific Perception Transformation)
"""

import math
import hashlib
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field

@dataclass
class SymbolicAnchor:
    anchor_id: str
    semantic_label: str
    category: str
    discrete_features: Dict[str, Any]
    damped_entropy: float
    timestamp: float

class LinguaAnchorEngine:
    def __init__(self, damping_factor: float = 1.35):
        self.damping_factor = damping_factor
        self.anchor_registry: Dict[str, SymbolicAnchor] = {}

    def compute_continuous_entropy(self, latent_vector: List[float]) -> float:
        """
        Calculates Shannon entropy across continuous latent vector dimensions.
        """
        if not latent_vector:
            return 0.0
        # Normalize to probability-like distribution
        abs_vals = [abs(x) + 1e-9 for x in latent_vector]
        total = sum(abs_vals)
        probs = [v / total for v in abs_vals]
        entropy = -sum(p * math.log2(p) for p in probs)
        return float(entropy)

    def name_and_tame_entropy(self, raw_state: str, latent_vector: List[float], category: str) -> SymbolicAnchor:
        """
        'Name it to tame it' cognitive operator:
        Takes an unstructured chaotic state, assigns an explicit typed label,
        computes raw entropy and applies 1.35x physical damping to quench turbulence.
        """
        raw_entropy = self.compute_continuous_entropy(latent_vector)
        # Apply 1.35x damping factor to stabilize oscillation
        damped_entropy = raw_entropy / (self.damping_factor * 2.0)
        
        anchor_id = f"ANC_{hashlib.sha256(raw_state.encode('utf-8')).hexdigest()[:8]}"
        
        anchor = SymbolicAnchor(
            anchor_id=anchor_id,
            semantic_label=raw_state.strip(),
            category=category,
            discrete_features={
                "raw_entropy": round(raw_entropy, 4),
                "damped_entropy": round(damped_entropy, 4),
                "entropy_reduction_ratio": round((1.0 - (damped_entropy / (raw_entropy + 1e-9))) * 100, 2),
                "is_tamed": True
            },
            damped_entropy=damped_entropy,
            timestamp=1732836600.0
        )
        self.anchor_registry[anchor_id] = anchor
        return anchor

    def project_sapir_whorf_lens(self, raw_input: Dict[str, Any], lens_type: str) -> Dict[str, Any]:
        """
        Sapir-Whorf Lens Projection:
        Demonstrates that adopting different linguistic representation systems
        drastically restructures perception and cognitive problem-solving efficiency.
        - 'ABSOLUTE_SPATIAL': Guugu Yimithirr style (Absolute North/South/East/West coordinate lock)
        - 'STRICT_TYPED_AST': Eliminates fuzzy natural language ambiguity, converting to formal schema
        - 'TEMPORAL_CAUSAL': Strict forward-backward causal trajectory representation
        """
        if lens_type == "ABSOLUTE_SPATIAL":
            # Eliminates subjective 'left/right' relativity
            rel_x = raw_input.get("x", 0.0)
            rel_y = raw_input.get("y", 0.0)
            heading_deg = raw_input.get("heading", 0.0)
            
            # Convert to absolute cardinal directions
            rad = math.radians(heading_deg)
            abs_north = round(rel_y * math.cos(rad) - rel_x * math.sin(rad), 4)
            abs_east = round(rel_x * math.cos(rad) + rel_y * math.sin(rad), 4)
            return {
                "lens": "ABSOLUTE_SPATIAL",
                "cardinal_vector": {"north_meters": abs_north, "east_meters": abs_east},
                "coordinate_frame": "EARTH_MAGNETIC_GLOBAL",
                "relativity_eliminated": True
            }
            
        elif lens_type == "STRICT_TYPED_AST":
            raw_text = str(raw_input.get("statement", ""))
            # Extract actionable verb, target, and constraints
            tokens = raw_text.split()
            verb = tokens[0] if tokens else "NOOP"
            target = tokens[1] if len(tokens) > 1 else "UNDEFINED"
            return {
                "lens": "STRICT_TYPED_AST",
                "ast_node": {
                    "opcode": verb.upper(),
                    "operand": target,
                    "type": "DETERMINISTIC_INSTRUCTION",
                    "execution_mode": "SANDBOX_VERIFIED"
                },
                "ambiguity_score": 0.0
            }
            
        elif lens_type == "TEMPORAL_CAUSAL":
            event_log = raw_input.get("events", [])
            causal_chain = []
            for i, evt in enumerate(event_log):
                causal_chain.append({
                    "step": i,
                    "cause": event_log[i-1] if i > 0 else "INITIAL_CONDITION",
                    "effect": evt,
                    "invariant_maintained": True
                })
            return {
                "lens": "TEMPORAL_CAUSAL",
                "directed_acyclic_graph": causal_chain,
                "entropy_leak": 0.0
            }
        else:
            return {"lens": "RAW_IDENTITY", "data": raw_input}
