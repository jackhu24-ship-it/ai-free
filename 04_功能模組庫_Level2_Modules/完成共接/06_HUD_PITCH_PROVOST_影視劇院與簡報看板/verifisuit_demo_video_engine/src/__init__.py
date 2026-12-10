# PHANToM Grid :: MOD_VIDEO_VERIFISUIT_STUDIO Source Package
# SS Tier Source Code Initialization

__version__ = "2.0.0-SS"
__tier__ = "SS"
__description__ = "VerifiSuit Agentic KYC KYB Onboarding 03:05 Demo Video Engine"

# SS Tier Constants
VIDEO_RESOLUTION = "1920x1080"
FRAME_RATE = "60fps"
TOTAL_DURATION = "03:05"
LUFS_TARGET = "-14 LUFS"

# Rendering Phases
PHASE_INGRESS = "phase1"
PHASE_STAGING = "phase2"
PHASE_COMPUTE = "phase3"
PHASE_GOVERNANCE = "phase4"

# Color Palette (85/10/5 Rule)
PALETTE = {
    "canvas": "#F8FAFC",
    "surface": "#FFFFFF",
    "dark_accent": "#0F172A",
    "accent_1": "#2563EB",
    "accent_2": "#10B981",
    "accent_3": "#F59E0B"
}

# Safe Zone Constants
TITLE_SAFE_PERCENT = 80
SUBTITLE_HEIGHT_PERCENT = "82-88%"
SAFE_MARGIN_PX = 192  # 10% of 1920px

FONT_SCALE_1080P = {"H1": 48, "H2": 36, "H3": 26, "BODY": 20}
FONT_SCALE_7INCH_EQUIV = {"H1": 28, "H2": 22, "H3": 18, "BODY": 14}

# Core Components (imported after constants to avoid circular import)
from .runner import VideoRenderer
from .kernels.ui_spotlight_kernel import SpotlightKernel
from .kernels.typography_safe_gate import TypographySafeGate

__all__ = [
    "VideoRenderer",
    "SpotlightKernel", 
    "TypographySafeGate",
    "__version__",
    "__tier__",
    "VIDEO_RESOLUTION",
    "FRAME_RATE",
    "TOTAL_DURATION",
    "LUFS_TARGET",
    "PHASE_INGRESS",
    "PHASE_STAGING",
    "PHASE_COMPUTE",
    "PHASE_GOVERNANCE",
    "PALETTE",
    "TITLE_SAFE_PERCENT",
    "SUBTITLE_HEIGHT_PERCENT",
    "SAFE_MARGIN_PX"
]

print(f"[MOD_VIDEO_VERIFISUIT_STUDIO] SS Tier Engine Initialized v{__version__}")
print(f"[MOD_VIDEO_VERIFISUIT_STUDIO] Resolution: {VIDEO_RESOLUTION} @ {FRAME_RATE}")
print(f"[MOD_VIDEO_VERIFISUIT_STUDIO] Duration: {TOTAL_DURATION} | Target LUFS: {LUFS_TARGET}")