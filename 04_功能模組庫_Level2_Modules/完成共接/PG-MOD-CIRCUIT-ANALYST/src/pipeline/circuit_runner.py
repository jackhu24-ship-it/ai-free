import numpy as np
from ..engine.boundary_guard import BoundaryGuard, CircuitNetlistDescriptor
from ..engine.memory_scratchpad import ZeroAllocScratchpad
from ..engine.fused_solvers import FusedCircuitSolvers
from ..engine.governance_zdr import ZeroDataResidualGovernor


class CircuitAnalystRunner:
    """Level 2 unified pipeline runner for circuit simulation."""

    def __init__(self, max_nodes: int = 128):
        self.scratchpad = ZeroAllocScratchpad(max_nodes=max_nodes)

    def execute_dc_pipeline(self, descriptor: CircuitNetlistDescriptor) -> np.ndarray:
        # Phase 1: Boundary Assertions
        BoundaryGuard.validate_dc_ingress(descriptor)

        try:
            # Phase 2: Memory Staging & Boundary Setup
            g_staged, i_staged = self.scratchpad.stage_system(
                descriptor.conductance_matrix,
                descriptor.current_injections,
                descriptor.ground_node_idx
            )

            # Phase 3: Fused Solver Kernel Execution
            solution = FusedCircuitSolvers.solve_node_voltages_dc(g_staged, i_staged)
            output = solution.copy()
            return output
        finally:
            # Phase 4: Deterministic 2-Pass ZDR Memory Purge
            ZeroDataResidualGovernor.purge_scratchpad(self.scratchpad.g_matrix_buffer)
            ZeroDataResidualGovernor.purge_scratchpad(self.scratchpad.i_vector_buffer)
