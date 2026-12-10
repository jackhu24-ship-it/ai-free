# -*- coding: utf-8 -*-
"""
==============================================================================
PHANTOM GRID :: MODULE 1 - NEURAL APPEARANCE RENDERER CLOSURE TESTS
==============================================================================
檔案路徑: tests/test_renderer_closure.py
所屬單位: 第三辦公室 (落地模組工廠／無限 Token 苦工製造廠)
測試目標:
  驗證 PhantomNeuralAppearanceRenderer 的幾何一致性與安全閉環：
  1. test_geometric_consistency_projection_error:
     - 理想相機外參與幾何點對
     - 斷言 projection_error < 0.05, physics_conserved == True, distortion_blocked == False
  2. test_malicious_distortion_blocked:
     - 惡意外參或扭曲點對注入
     - 斷言 distortion_blocked == True, status 包含 DISTORTION_BLOCKED
  3. test_zdr_weakref_destruction:
     - 檢驗 Phase 4 治理中介緩衝區物理 zero_() 抹除與弱引用銷毀確證
  4. test_dynamic_tiling_and_peak_vram:
     - 大尺寸影像動態平鋪分塊，驗證 tiles 數目與 Peak VRAM <= max_peak_vram_mb
==============================================================================
"""

import os
import sys
import unittest
import numpy as np

# 自動將專案根目錄加入模組搜索路徑
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from modules.renderer.neural_appearance_renderer import (
    PhantomNeuralAppearanceRenderer,
    NeuralAppearanceResult,
    HAS_TORCH
)

if HAS_TORCH:
    import torch


class TestNeuralAppearanceRendererClosure(unittest.TestCase):
    """
    幾何一致性神經外觀渲染器工程閉環驗證套件
    """

    def setUp(self):
        np.random.seed(42)
        self.num_points = 64
        # 相機 1 前方合法 3D 空間點雲 (Z > 0)
        self.P1 = np.random.uniform(-1.0, 1.0, size=(self.num_points, 3))
        self.P1[:, 2] = np.random.uniform(2.0, 5.0, size=self.num_points)
        self.x1 = self.P1 / self.P1[:, 2:3]

        # 構造平滑剛體外參 (微小旋轉平移)
        theta = 0.03
        self.R = np.array([
            [np.cos(theta), 0.0, np.sin(theta)],
            [0.0, 1.0, 0.0],
            [-np.sin(theta), 0.0, np.cos(theta)]
        ], dtype=np.float64)
        self.t = np.array([0.05, 0.02, 0.01], dtype=np.float64)

        # 投影至相機 2
        self.P2 = (self.R @ self.P1.T).T + self.t
        self.x2 = self.P2 / self.P2[:, 2:3]

        # 構造高保真視角特徵 (64x64x3)
        self.img_i = np.ones((1, 64, 64, 3), dtype=np.float32) * 0.7
        # 由於微小幾何變動，兩視角高度一致
        self.img_j = np.ones((1, 64, 64, 3), dtype=np.float32) * 0.702

        self.renderer = PhantomNeuralAppearanceRenderer(
            projection_error_threshold=0.05,
            lambda_geo=0.02,
            tile_size=32,
            max_peak_vram_mb=128.0,
            sanitize_buffers=True
        )

    def test_geometric_consistency_projection_error(self):
        """1. 驗證理想幾何投影誤差 < 0.05、物理守恆與渲染確認"""
        result = self.renderer.render(
            R=self.R,
            t=self.t,
            curvature_features=0.005,
            view_images=(self.img_i, self.img_j),
            points_pair=(self.x1, self.x2)
        )

        self.assertIsInstance(result, NeuralAppearanceResult)
        self.assertLess(
            result.projection_error,
            0.05,
            f"理想外參下投影誤差必須 < 0.05，實得: {result.projection_error}"
        )
        self.assertTrue(result.physics_conserved, "高光/陰影能量物理守恆未通過")
        self.assertFalse(result.distortion_blocked, "正常幾何不應被判定為扭曲阻斷")
        self.assertEqual(result.status, "GEOMETRIC_RENDER_CONFIRMED")
        self.assertIn("_RENDER_CONFIRMED", result.geometric_proof)
        self.assertTrue(result.zdr_sanitized, "ZDR 記憶體清整未執行")
        self.assertIsNotNone(result.rendered_output, "渲染幀輸出不應為空")

    def test_malicious_distortion_blocked(self):
        """2. 驗證惡意扭曲阻斷：大幅度篡改視角影像與點雲對，觸發阻斷"""
        # 篡改影像視角使光度差與幾何差大幅超標
        img_tampered = self.img_j.copy() + 0.35  # 光度嚴重失真
        x2_tampered = self.x2.copy()
        x2_tampered[:, 1] += 0.8  # 幾何嚴重扭曲

        result = self.renderer.render(
            R=self.R,
            t=self.t,
            curvature_features=0.005,
            view_images=(self.img_i, img_tampered),
            points_pair=(self.x1, x2_tampered)
        )

        self.assertTrue(
            result.distortion_blocked,
            f"惡意扭曲輸入應被阻斷！投影誤差: {result.projection_error}"
        )
        self.assertGreaterEqual(
            result.projection_error,
            0.05,
            f"惡意輸入之投影誤差應 >= 0.05，實得: {result.projection_error}"
        )
        self.assertEqual(result.status, "GEOMETRIC_DISTORTION_BLOCKED_TAMPER_DETECTED")
        self.assertIn("0x00000000_", result.geometric_proof)
        self.assertIsNone(result.rendered_output, "阻斷狀態下渲染幀必須拒絕輸出")

    def test_zdr_weakref_destruction(self):
        """3. 驗證 ZDR 弱引用銷毀確證與暫存緩衝區 zero_() 清整"""
        # 建立專用實例執行渲染
        clean_renderer = PhantomNeuralAppearanceRenderer(
            projection_error_threshold=0.05,
            tile_size=16,
            sanitize_buffers=True
        )

        result = clean_renderer.render(
            R=self.R,
            t=self.t,
            view_images=(self.img_i, self.img_j),
            points_pair=(self.x1, self.x2)
        )

        self.assertTrue(result.zdr_sanitized)
        self.assertTrue(result.weakref_destroyed)
        # 確證渲染器內部暫存清單已全數被清空
        self.assertEqual(len(clean_renderer._staged_buffers), 0)

    def test_dynamic_tiling_and_peak_vram(self):
        """4. 驗證動態平鋪分塊 (Dynamic Tiling) 與 Peak VRAM 控制"""
        # 輸入 128x128 影像，tile_size=32 -> 應產生 4x4 = 16 tiles
        large_img_i = np.ones((1, 128, 128, 3), dtype=np.float32) * 0.5
        large_img_j = np.ones((1, 128, 128, 3), dtype=np.float32) * 0.5

        tiled_renderer = PhantomNeuralAppearanceRenderer(
            tile_size=32,
            max_peak_vram_mb=64.0
        )

        result = tiled_renderer.render(
            R=self.R,
            t=self.t,
            view_images=(large_img_i, large_img_j),
            points_pair=(self.x1, self.x2)
        )

        self.assertEqual(result.tiles_processed, 16, f"128x128 配合 tile_size=32 應為 16 tiles，實得: {result.tiles_processed}")
        self.assertLessEqual(result.peak_vram_mb, 64.0, "Peak VRAM 超出上限門檻！")


if __name__ == "__main__":
    unittest.main()
