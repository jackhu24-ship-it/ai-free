from dataclasses import dataclass
import numpy as np


class CircuitBoundaryViolation(Exception):
    """Circuit boundary violation and topological irregularity exception."""
    pass


@dataclass(frozen=True)
class CircuitNetlistDescriptor:
    num_nodes: int
    conductance_matrix: np.ndarray  # Shape: (N, N), dtype: float64
    current_injections: np.ndarray  # Shape: (N,), dtype: float64
    ground_node_idx: int = 0


class BoundaryGuard:
    @staticmethod
    def validate_dc_ingress(desc: CircuitNetlistDescriptor) -> None:
        """Phase 1: Validate topology, matrix continuity, and non-finite values."""
        if desc.num_nodes <= 1:
            raise CircuitBoundaryViolation("Node count must be > 1.")
        if desc.conductance_matrix.shape != (desc.num_nodes, desc.num_nodes):
            raise CircuitBoundaryViolation("Conductance matrix shape mismatch.")
        if not np.all(np.isfinite(desc.conductance_matrix)):
            raise CircuitBoundaryViolation("Conductance matrix contains NaN or Inf.")
        if not np.all(np.isfinite(desc.current_injections)):
            raise CircuitBoundaryViolation("Current injection contains NaN or Inf.")
        if not (0 <= desc.ground_node_idx < desc.num_nodes):
            raise CircuitBoundaryViolation("Invalid ground node reference index.")
