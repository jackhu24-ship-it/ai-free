"""
ThoughtMCTSScheduler - MCTS Tree of Thoughts Explorer & Backtracking Scheduler
Implementation aligned with AI Self-Learning 1.0 (W01-W02) from 'AI 自我學習強化方法.md'.
Features:
- UCB1 Exploration / Exploitation balance
- Pruning and Backtracking (threshold < 0.3)
- Phase 4 Zero-Data-Residual (ZDR) verification support
"""

import math
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any, Callable

@dataclass
class ThoughtNode:
    thought_text: str
    score: float = 0.0
    visits: int = 1
    depth: int = 0
    parent: Optional['ThoughtNode'] = None
    children: List['ThoughtNode'] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

class ThoughtMCTSScheduler:
    def __init__(self, c_param: float = 1.414, prune_threshold: float = 0.3, max_depth: int = 6):
        self.c = c_param
        self.prune_threshold = prune_threshold
        self.max_depth = max_depth
        self.audit_log: List[Dict[str, Any]] = []

    def build_context(self, node: ThoughtNode) -> str:
        """Trace back from leaf to root to construct full reasoning chain."""
        chain = []
        curr = node
        while curr:
            chain.append(curr.thought_text)
            curr = curr.parent
        return "\n".join(reversed(chain))

    def ucb_score(self, child: ThoughtNode, total_visits: int) -> float:
        """Compute UCB1 score for branch exploration."""
        q_val = child.score
        n_val = child.visits
        exploration = self.c * math.sqrt(math.log(total_visits + 1) / (n_val + 1e-5))
        return q_val + exploration

    def select_best_candidate(self, node: ThoughtNode) -> ThoughtNode:
        """Select best candidate child using UCB1."""
        if not node.children:
            return node
        total_visits = sum(child.visits for child in node.children)
        return max(node.children, key=lambda c: self.ucb_score(c, total_visits))

    def expand(self, node: ThoughtNode, candidates: List[str], verifier_fn: Callable[[str], float]) -> List[ThoughtNode]:
        """Expand node with candidate reasoning paths and score each step."""
        if node.depth >= self.max_depth:
            return []

        children = []
        for text in candidates:
            # Score step using step-level verifier
            score = verifier_fn(text)
            child = ThoughtNode(
                thought_text=text,
                score=score,
                visits=1,
                depth=node.depth + 1,
                parent=node
            )
            children.append(child)

        node.children = children
        self.audit_log.append({
            "action": "expand",
            "parent_depth": node.depth,
            "branches": len(children)
        })
        return children

    def prune_and_backtrack(self, node: ThoughtNode) -> Optional[ThoughtNode]:
        """
        If node score falls below prune_threshold, sever this branch
        and return to the parent node to backtrack.
        """
        if node.score < self.prune_threshold:
            parent = node.parent
            if parent:
                parent.children = [c for c in parent.children if c != node]
                self.audit_log.append({
                    "action": "prune_and_backtrack",
                    "pruned_score": node.score,
                    "backtracked_to_depth": parent.depth
                })
                return parent
        return node
