# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Cognitive Evolution 4.0
Drawer: 02_Elements / MCTS Tree Node
Authority: ASIL-D Zero-Split-Brain State Machine x ZDR 0.00MB
"""

import math
from typing import List, Optional, Any, Dict

class MCTSNode:
    """
    Atomic MCTS search node supporting UCT exploration and dual-speed evaluation.
    """
    def __init__(self, state: Any, parent: Optional["MCTSNode"] = None, action: Optional[str] = None):
        self.state = state
        self.parent = parent
        self.action = action
        self.children: List["MCTSNode"] = []
        self.visits: int = 0
        self.value: float = 0.0
        self.prior_p: float = 1.0

    @property
    def is_leaf(self) -> bool:
        return len(self.children) == 0

    def uct_score(self, c_param: float = 1.414) -> float:
        if self.visits == 0:
            return float("inf")
        exploitation = self.value / self.visits
        exploration = c_param * math.sqrt(math.log(self.parent.visits) / self.visits) if self.parent and self.parent.visits > 0 else 0.0
        return exploitation + exploration

    def add_child(self, child_state: Any, action: str) -> "MCTSNode":
        child = MCTSNode(state=child_state, parent=self, action=action)
        self.children.append(child)
        return child

    def backpropagate(self, reward: float):
        node = self
        while node is not None:
            node.visits += 1
            node.value += reward
            node = node.parent

    def to_dict(self) -> Dict[str, Any]:
        return {
            "action": self.action,
            "visits": self.visits,
            "value": self.value,
            "children_count": len(self.children)
        }
