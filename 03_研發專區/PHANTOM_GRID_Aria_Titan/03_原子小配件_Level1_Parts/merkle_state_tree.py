# -*- coding: utf-8 -*-
"""
PHANToM Grid :: Level 1 原子小配件
模組代號: PG-MOD-08-MERKLE-TREE
功能: PPM 快照狀態 Merkle 樹指紋計算與差分幾何殘差計算
"""
import hashlib
import math
from typing import List, Tuple

class MerkleStateTree:
    @staticmethod
    def compute_leaf_hash(nonce: int, ts_ms: float, vec: List[float]) -> str:
        data = f"{nonce}:{ts_ms:.3f}:{','.join(f'{x:.6f}' for x in vec[:16])}".encode('utf-8')
        return hashlib.sha256(data).hexdigest()

    @staticmethod
    def compute_root_hash(leaf_hashes: List[str]) -> str:
        if not leaf_hashes:
            return hashlib.sha256(b"EMPTY_TREE").hexdigest()
        current = list(leaf_hashes)
        while len(current) > 1:
            next_level = []
            for i in range(0, len(current), 2):
                if i + 1 < len(current):
                    combined = (current[i] + current[i + 1]).encode('utf-8')
                else:
                    combined = (current[i] + current[i]).encode('utf-8')
                next_level.append(hashlib.sha256(combined).hexdigest())
            current = next_level
        return current[0]

    @staticmethod
    def calculate_residual(vec_a: List[float], vec_b: List[float]) -> float:
        if len(vec_a) != len(vec_b) or not vec_a:
            return 1.0
        diff_sq = sum((x - y) ** 2 for x, y in zip(vec_a, vec_b))
        return round(math.sqrt(diff_sq) / len(vec_a), 4)
