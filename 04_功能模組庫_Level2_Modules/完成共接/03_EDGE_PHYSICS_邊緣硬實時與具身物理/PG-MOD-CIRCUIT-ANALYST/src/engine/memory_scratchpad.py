import numpy as np


class ZeroAllocScratchpad:
    """Phase 2: Zero dynamic allocation workspace scratchpad."""

    def __init__(self, max_nodes: int = 128):
        self.max_nodes = max_nodes
        self.g_matrix_buffer = np.zeros((max_nodes, max_nodes), dtype=np.float64)
        self.i_vector_buffer = np.zeros((max_nodes,), dtype=np.float64)
        self.solution_buffer = np.zeros((max_nodes,), dtype=np.float64)

    def stage_system(self, g_mat: np.ndarray, i_vec: np.ndarray, ground_idx: int):
        n = g_mat.shape[0]
        self.g_matrix_buffer[:n, :n] = g_mat
        self.i_vector_buffer[:n] = i_vec
        # Apply ideal ground boundary condition: V_ground = 0
        self.g_matrix_buffer[ground_idx, :] = 0.0
        self.g_matrix_buffer[ground_idx, ground_idx] = 1.0
        self.i_vector_buffer[ground_idx] = 0.0
        return self.g_matrix_buffer[:n, :n], self.i_vector_buffer[:n]
