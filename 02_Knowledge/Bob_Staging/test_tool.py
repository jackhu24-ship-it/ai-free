def calculate_grid_energy(load: float, efficiency: float = 0.95) -> float:
    """計算電網動態轉換能效"""
    if load < 0:
        raise ValueError("負載不能為負值")
    return load * efficiency

class GridEnergyTracker:
    def __init__(self, node_id: str):
        self.node_id = node_id
        self.total_output = 0.0

    def record_flow(self, amount: float):
        self.total_output += calculate_grid_energy(amount)
        return self.total_output
