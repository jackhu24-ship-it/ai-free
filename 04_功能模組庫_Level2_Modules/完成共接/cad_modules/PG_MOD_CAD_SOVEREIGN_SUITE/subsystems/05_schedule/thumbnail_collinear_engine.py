"""
Thumbnail Collinear & Multi-Terminal Tree Pure Wire Engine
===========================================================
依據最高統帥 Jack Hu 聖諭與 PHANToM GRID 汽車線束法典：
1. 「找出相同數字後依照總線束的型式標示出來後縮小放在相同編號的大表格中」
2. 「走線的路徑需要依總大線束的路徑的軌路所規劃好的路徑而不是自己規劃軌」
3. 「去除波紋管、膠帶切碎的微米級鋸齒，保留總線束真實物理走線型式與所有同編號端子連通」

核心能力：
- 完整支援 2 端子、3 端子、多端子菊花鏈/樹狀網絡 (Full Netlist Multi-Terminal Connectivity)
- 100% 依循總大線束已規劃之實體軌路 (Harness Physical Tracks)
- 正交微幅吸附 (Orthogonal Snap) x 向量共線融合 (Collinear Merging)
- 主幹 Y 軸剛性鎖相 (Trunk Y-Locking)，徹底消滅 0.1~0.3mm 膠帶/套管高頻鋸齒
- 單元格等比自適應安全縮放 (Box Adaptive Containment)
"""

import math
from enum import Enum
from typing import List, Tuple, Dict, Optional, Set
from collections import defaultdict


class DualPrimitiveType(Enum):
    """走線幾何型式分類"""
    PURE_STRAIGHT = "PURE_STRAIGHT"      # 型式 1：純直線 (0 折點，1 筆貫通)
    PURE_BENT = "PURE_BENT"              # 型式 2：純折線 (正交折線，折點數 1~2)
    MULTI_TERMINAL_TREE = "MULTI_TREE"   # 型式 3：多端子連通樹 (3 個及以上端子，真實分支拓撲)


class PureWirePrimitive:
    """純化後的電線幾何原語物件"""
    def __init__(
        self,
        primitive_type: DualPrimitiveType,
        vertices: List[Tuple[float, float]],
        num_terminals: int,
        segments: List[Tuple[Tuple[float, float], Tuple[float, float]]]
    ):
        self.primitive_type = primitive_type
        self.vertices = vertices
        self.num_terminals = num_terminals
        self.segments = segments

    def __repr__(self):
        return (
            f"<PureWirePrimitive type={self.primitive_type.value} "
            f"terminals={self.num_terminals} segs_count={len(self.segments)}>"
        )


class ThumbnailCollinearEngine:
    """
    微觀縮圖多端子樹狀共線融合引擎
    """

    def __init__(
        self,
        trunk_y: float = 6615.57,
        trunk_y_tol: float = 4.0,
        snap_tol: float = 0.5,
        collinear_angle_tol_deg: float = 4.0
    ):
        self.trunk_y = trunk_y
        self.trunk_y_tol = trunk_y_tol
        self.snap_tol = snap_tol
        self.collinear_angle_tol_deg = collinear_angle_tol_deg

    def purify_geometry(
        self,
        raw_edges: List[Tuple[Tuple[float, float], Tuple[float, float]]]
    ) -> PureWirePrimitive:
        """
        對取自總大線束實體軌道的邊集進行圖論樹狀純化：
        1. 主幹 Y 鎖相 (消滅主幹心電圖雜波)
        2. 提取關鍵節點 (端子點與分支交接點)
        3. 鏈路正交微吸附與共線斜率融合 (消除膠帶/套管碎線段，保留真實物理拐角)
        4. 重建純淨線段集合
        """
        if not raw_edges:
            p0 = (0.0, 0.0)
            return PureWirePrimitive(DualPrimitiveType.PURE_STRAIGHT, [p0, p0], 0, [(p0, p0)])

        # 1. 建立無向鄰接表並實施主幹 Y 軸鎖相
        adj = defaultdict(set)
        for p1, p2 in raw_edges:
            y1 = self.trunk_y if abs(p1[1] - self.trunk_y) <= self.trunk_y_tol else p1[1]
            y2 = self.trunk_y if abs(p2[1] - self.trunk_y) <= self.trunk_y_tol else p2[1]

            n1 = (round(p1[0], 2), round(y1, 2))
            n2 = (round(p2[0], 2), round(y2, 2))

            if n1 != n2:
                adj[n1].add(n2)
                adj[n2].add(n1)

        if not adj:
            p0 = (0.0, 0.0)
            return PureWirePrimitive(DualPrimitiveType.PURE_STRAIGHT, [p0, p0], 0, [(p0, p0)])

        # 2. 識別關鍵節點 (度數 != 2 的節點：度數為 1 的端點，或度數 >= 3 的分叉交接點)
        crit_nodes = [n for n in adj if len(adj[n]) != 2]
        terminals = [n for n in adj if len(adj[n]) == 1]

        if not crit_nodes:
            left_node = min(adj.keys(), key=lambda p: (p[0], p[1]))
            right_node = max(adj.keys(), key=lambda p: (p[0], p[1]))
            crit_nodes = [left_node, right_node]

        # 3. 遍歷關鍵節點之間的鏈路，執行正交吸附與共線融合
        visited_edges = set()
        clean_segs = []
        cos_tol = math.cos(math.radians(self.collinear_angle_tol_deg))

        for start_node in crit_nodes:
            for neighbor in sorted(list(adj[start_node])):
                edge_key = (min(start_node, neighbor), max(start_node, neighbor))
                if edge_key in visited_edges:
                    continue

                path = [start_node, neighbor]
                visited_edges.add(edge_key)

                curr = neighbor
                prev = start_node

                # 沿著度數為 2 的路徑向前走，直到遇到下一個關鍵節點
                while curr not in crit_nodes and len(adj[curr]) == 2:
                    next_candidates = [n for n in adj[curr] if n != prev]
                    if not next_candidates:
                        break
                    nxt = next_candidates[0]
                    visited_edges.add((min(curr, nxt), max(curr, nxt)))
                    path.append(nxt)
                    prev, curr = curr, nxt

                # 3.1 正交微幅吸附 (Orthogonal Snap)
                snapped = [path[0]]
                for i in range(1, len(path)):
                    px, py = snapped[-1]
                    cx, cy = path[i]
                    # 近垂直吸附
                    if abs(cx - px) <= self.snap_tol and abs(cy - py) > self.snap_tol:
                        cx = px
                    # 近水平吸附
                    elif abs(cy - py) <= self.snap_tol and abs(cx - px) > self.snap_tol:
                        cy = py
                    snapped.append((round(cx, 2), round(cy, 2)))

                # 3.2 向量共線融合 (Collinear Merging)
                merged = [snapped[0]]
                for i in range(1, len(snapped) - 1):
                    p_prev = merged[-1]
                    p_curr = snapped[i]
                    p_next = snapped[i + 1]

                    v1_x = p_curr[0] - p_prev[0]
                    v1_y = p_curr[1] - p_prev[1]
                    v2_x = p_next[0] - p_curr[0]
                    v2_y = p_next[1] - p_curr[1]

                    len1 = math.hypot(v1_x, v1_y)
                    len2 = math.hypot(v2_x, v2_y)

                    if len1 < 1e-4 or len2 < 1e-4:
                        continue

                    dot = (v1_x * v2_x + v1_y * v2_y) / (len1 * len2)

                    if dot >= cos_tol:
                        continue
                    else:
                        merged.append(p_curr)

                merged.append(snapped[-1])

                # 產生融合後的乾淨線段
                for i in range(len(merged) - 1):
                    p_a = (round(merged[i][0], 3), round(merged[i][1], 3))
                    p_b = (round(merged[i+1][0], 3), round(merged[i+1][1], 3))
                    if p_a != p_b and math.hypot(p_b[0]-p_a[0], p_b[1]-p_a[1]) > 0.05:
                        clean_segs.append((p_a, p_b))

        # 4. 去重線段
        unique_clean_segs = []
        seen_segs = set()
        for p1, p2 in clean_segs:
            sk = (min(p1, p2), max(p1, p2))
            if sk not in seen_segs:
                seen_segs.add(sk)
                unique_clean_segs.append((p1, p2))

        # 5. 判定型式
        num_terms = len(terminals) if terminals else 2
        all_pts = list({p for s in unique_clean_segs for p in s})

        if num_terms > 2:
            prim_type = DualPrimitiveType.MULTI_TERMINAL_TREE
        elif len(unique_clean_segs) == 1:
            prim_type = DualPrimitiveType.PURE_STRAIGHT
        else:
            prim_type = DualPrimitiveType.PURE_BENT

        return PureWirePrimitive(
            primitive_type=prim_type,
            vertices=all_pts,
            num_terminals=num_terms,
            segments=unique_clean_segs
        )

    def map_to_cell(
        self,
        primitive: PureWirePrimitive,
        cell_bbox: Tuple[float, float, float, float],
        pad_x: float = 3.8,
        pad_y: float = 1.6
    ) -> PureWirePrimitive:
        """
        將總大線束真實走線型式等比例縮放到大表格單元格內
        cell_bbox: (cx1, cx2, by, ty)
        """
        cx1, cx2, by, ty = cell_bbox
        cell_w = cx2 - cx1
        cell_h = ty - by
        cell_cx = (cx1 + cx2) / 2.0
        cell_cy = (by + ty) / 2.0

        avail_w = max(1.0, cell_w - 2 * pad_x)
        avail_h = max(1.0, cell_h - 2 * pad_y)

        all_pts = primitive.vertices
        if not all_pts:
            return primitive

        xs = [p[0] for p in all_pts]
        ys = [p[1] for p in all_pts]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)

        bw = max(0.5, max_x - min_x)
        bh = max(0.5, max_y - min_y)
        cx_orig = (min_x + max_x) / 2.0
        cy_orig = (min_y + max_y) / 2.0

        aspect = bw / bh
        if aspect > 3.0:
            target_w = avail_w * 0.92
            target_h = min(avail_h * 0.88, max(5.2, avail_h * 0.70))
        elif aspect < 0.6:
            target_h = avail_h * 0.88
            target_w = min(avail_w * 0.85, max(18.0, avail_w * 0.60))
        else:
            target_h = min(avail_h * 0.85, max(5.5, avail_h * 0.75))
            target_w = min(avail_w * 0.88, max(20.0, target_h * aspect))

        scale_x = target_w / bw
        scale_y = target_h / bh
        if bw * scale_x > avail_w: scale_x = avail_w / bw
        if bh * scale_y > avail_h: scale_y = avail_h / bh

        mapped_segments = []
        mapped_vertices_set = set()

        for p1, p2 in primitive.segments:
            sx1 = cell_cx + (p1[0] - cx_orig) * scale_x
            sy1 = cell_cy + (p1[1] - cy_orig) * scale_y
            sx2 = cell_cx + (p2[0] - cx_orig) * scale_x
            sy2 = cell_cy + (p2[1] - cy_orig) * scale_y

            mp1 = (round(sx1, 3), round(sy1, 3))
            mp2 = (round(sx2, 3), round(sy2, 3))
            if mp1 != mp2:
                mapped_segments.append((mp1, mp2))
                mapped_vertices_set.add(mp1)
                mapped_vertices_set.add(mp2)

        return PureWirePrimitive(
            primitive_type=primitive.primitive_type,
            vertices=list(mapped_vertices_set),
            num_terminals=primitive.num_terminals,
            segments=mapped_segments
        )

    @staticmethod
    def to_autolisp_entmake(
        primitive: PureWirePrimitive,
        row_id: int,
        layer: str = "WIRE_THUMBNAIL",
        color: int = 7
    ) -> List[str]:
        """
        生成純向量 AutoLISP entmake 指令
        """
        lines = [f'  ;; Row {row_id} (Harness Real Shape: {primitive.primitive_type.value} - {primitive.num_terminals} Terminals - {len(primitive.segments)} Segments)']
        for p1, p2 in primitive.segments:
            lines.append(
                f'  (entmake (list \'(0 . "LINE") \'(8 . "{layer}") \'(62 . {color}) '
                f'\'(10 {p1[0]:.3f} {p1[1]:.3f} 0.0) \'(11 {p2[0]:.3f} {p2[1]:.3f} 0.0)))'
            )
        return lines


def extract_dual_primitive_path(
    wire_segs: List[Tuple[Tuple[float, float], Tuple[float, float]]],
    trunk_y: float = 6615.57
) -> PureWirePrimitive:
    """簡便 API 函式"""
    engine = ThumbnailCollinearEngine(trunk_y=trunk_y)
    return engine.purify_geometry(wire_segs)
