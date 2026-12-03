# PHANToM Grid :: MOD_VIDEO_VERIFISUIT_STUDIO Runner
# SS Tier Four-Stage Video Rendering State Machine

"""
Phase 1: Ingress - Narrative script & audio anchor
Phase 2: Staging - Block & palette configuration
Phase 3: Compute - Localized spotlight & motion drive
Phase 4: Governance - Document Safe Exporter with WORM audit
"""

from src.__init__ import (
    VIDEO_RESOLUTION,
    FRAME_RATE,
    TOTAL_DURATION,
    LUFS_TARGET,
    PHASE_INGRESS,
    PHASE_STAGING,
    PHASE_COMPUTE,
    PHASE_GOVERNANCE,
    PALETTE,
    TITLE_SAFE_PERCENT,
    SUBTITLE_HEIGHT_PERCENT,
    SAFE_MARGIN_PX
)

class VideoRenderer:
    """四階段影片渲染狀態機外殼"""
    
    def __init__(self):
        self.current_phase = PHASE_INGRESS
        self.frame_count = 0
        self.total_frames = int(float(TOTAL_DURATION.replace(":", ".").replace("min", "")) * 60)
        if ":" in TOTAL_DURATION:
            parts = TOTAL_DURATION.split(":")
            self.total_frames = int(parts[0]) * 60 + int(parts[1])
        self.current_act = 1
        self.palette = PALETTE
        
    def transition_to(self, phase):
        """Phase 之間的安全切換"""
        valid_phases = [PHASE_INGRESS, PHASE_STAGING, PHASE_COMPUTE, PHASE_GOVERNANCE]
        if phase not in valid_phases:
            raise ValueError(f"Invalid phase: {phase}. Must be one of {valid_phases}")
        self.current_phase = phase
        print(f"[VideoRenderer] 切換至 Phase {phase.replace('phase', '')}")
        
    def render_next_frame(self):
        """渲染下一幀"""
        self.frame_count += 1
        percent = (self.frame_count / self.total_frames) * 100
        
        # Phase transition triggers
        if self.frame_count <= int(self.total_frames * 0.13):  # 00:00-00:16
            self.current_act = 1
        elif self.frame_count <= int(self.total_frames * 0.27):  # 00:16-00:32
            self.current_act = 2
        elif self.frame_count <= int(self.total_frames * 0.40):  # 00:32-00:48
            self.current_act = 3
        elif self.frame_count <= int(self.total_frames * 0.54):  # 00:48-01:04
            self.current_act = 4
        elif self.frame_count <= int(self.total_frames * 0.81):  # 01:04-02:05
            self.current_act = 5
        elif self.frame_count <= int(self.total_frames * 0.89):  # 02:05-02:10
            self.current_act = 6
        else:  # 02:10-03:05
            self.current_act = 7
            
        return {
            "frame": self.frame_count,
            "total": self.total_frames,
            "percent": round(percent, 2),
            "act": self.current_act,
            "phase": self.current_phase
        }
    
    def get_safe_zone_spec(self):
        """取得 Title Safe 仕様"""
        return {
            "title_safe_percent": TITLE_SAFE_PERCENT,
            "margin_px": SAFE_MARGIN_PX,
            "subtitle_height_percent": SUBTITLE_HEIGHT_PERCENT,
            "primary_color": self.palette["canvas"],
            "contrast_color": self.palette["dark_accent"]
        }
    
    def get_palette(self):
        """取得當前色票"""
        return self.palette

# Singleton instance
_renderer = None

def get_renderer() -> VideoRenderer:
    """取得 VideoRenderer 單例"""
    global _renderer
    if _renderer is None:
        _renderer = VideoRenderer()
    return _renderer

def render_scene(phase: str = None) -> dict:
    """場景渲染快捷入口"""
    if phase:
        renderer = get_renderer()
        renderer.transition_to(phase)
    return get_renderer().render_next_frame()