# -*- coding: utf-8 -*-
"""PG-MOD-04-CRITIC Dynamic Physics Critic Module"""
try:
    from .critic_engine import DynamicCriticEngine
    from .runner import DynamicCriticRunner, VRAM_HARD_CEILING_GB
except ImportError:
    from critic_engine import DynamicCriticEngine
    from runner import DynamicCriticRunner, VRAM_HARD_CEILING_GB
