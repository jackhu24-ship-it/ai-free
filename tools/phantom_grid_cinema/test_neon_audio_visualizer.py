#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unit tests for NeonAudioVisualizer (World-Class Video Standard)
"""

import unittest
from tools.phantom_grid_cinema.neon_audio_visualizer import NeonAudioVisualizer, BandState


class TestNeonAudioVisualizer(unittest.TestCase):

    def setUp(self):
        self.vis = NeonAudioVisualizer(num_bands=32)

    def test_bands_count(self):
        self.assertEqual(self.vis.num_bands, 32)

    def test_compute_spectrum_length(self):
        bands = self.vis.compute_spectrum(t=1.0, is_speaking=True)
        self.assertEqual(len(bands), 32)
        for b in bands:
            self.assertIsInstance(b, BandState)
            self.assertGreaterEqual(b.amplitude, 0.0)
            self.assertLessEqual(b.amplitude, 1.0)
            self.assertGreaterEqual(b.peak, b.amplitude)

    def test_silent_state(self):
        bands_silent = self.vis.compute_spectrum(t=1.0, is_speaking=False)
        bands_speaking = self.vis.compute_spectrum(t=1.0, is_speaking=True)
        avg_silent = sum(b.amplitude for b in bands_silent) / 32
        avg_speaking = sum(b.amplitude for b in bands_speaking) / 32
        self.assertLess(avg_silent, avg_speaking)

    def test_render_svg_group(self):
        svg_group = self.vis.render_svg_group(t=0.5)
        self.assertIn('<g id="neon-audio-spectrum-visualizer"', svg_group)
        self.assertIn('url(#eq-bar-gradient)', svg_group)
        self.assertIn('rect', svg_group)

    def test_render_standalone_svg(self):
        full_svg = self.vis.render_standalone_svg(t=1.2)
        self.assertIn('<svg', full_svg)
        self.assertIn('viewBox="0 0 1920 1080"', full_svg)
        self.assertIn('[AI NARRATOR]', full_svg)
        self.assertIn('neon-audio-spectrum-visualizer', full_svg)


if __name__ == "__main__":
    unittest.main()
