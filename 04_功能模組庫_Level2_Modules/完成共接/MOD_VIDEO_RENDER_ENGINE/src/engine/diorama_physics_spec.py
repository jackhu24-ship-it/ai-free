"""
PHANToM Grid :: Diorama AI Agent & 3D Accessibility Tree Physics Specification (Rule 281)
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any

@dataclass(frozen=True)
class PBRMaterial:
    name: str
    roughness: float
    metallic: float
    transmission: float = 0.0
    ior: float = 1.0
    specular: float = 0.5
    edge_emissive: str = ""
    notes: str = ""

@dataclass(frozen=True)
class KinematicConstraints:
    max_angular_velocity_rad_s: float = 2.8
    damping_factor: float = 1.35
    gravity_m_s2: float = 9.81
    air_drag_cd: float = 0.47
    audit_checkpoint_ratios: tuple = (0.33, 0.66)

@dataclass(frozen=True)
class TimelineActionFrame:
    timestamp_s: float
    label: str
    action_description: str
    lighting_mode: str
    particle_trigger: str

class DioramaPhysicsSpec:
    """
    Enforces Rule 281 4-Core Visual & Physical Dimensions
    """
    # 1. Environment & Weather Particle System
    ENVIRONMENT = {
        "scene_type": "Diorama (Microcosm)",
        "desk_surface": "Warm Walnut Wood Grain (溫潤胡桃木桌面)",
        "dof_bokeh": {
            "aperture": "f/1.8 - f/2.8",
            "focal_plane": "Foreground primary workstation",
            "bokeh_quality": "Shallow DoF with soft circular highlights"
        },
        "lighting_modes": {
            "breakdown_phase": {"cct_k": 8500, "lux": 0.35, "tint": "Cold Blue Vignette (冷藍暗調)"},
            "automation_phase": {"cct_k": 4500, "lux": 1.0, "tint": "Warm White Key Light (暖白主光)"}
        },
        "particle_systems": [
            "github_star_burst (Rate=500/s, Golden Stars, Gravity Decay)",
            "paper_stack_dust (Micro Dust Particles, Brownian Motion, 0.65 Opacity Decay)",
            "trophy_confetti_burst (4-Color Confetti Burst, Drag Cd=0.47 Physical Float)"
        ]
    }

    # 2. Primary & Secondary Entities
    PRIMARY_ACTOR = {
        "name": "Stitched Cardboard AI Agent (縫線紙板質感 AI 代理主角)",
        "structure": "Bipedal Box Frame with Micro-articulated joints",
        "interface": "Real-time LCD Dot-matrix Emotional Screen"
    }

    SECONDARY_ENTITIES = [
        {"name": "Codex", "form": "Black Spiral Metal Body (黑色螺旋機體)"},
        {"name": "Cursor", "form": "Dark Gray Hexagonal Geometry (深灰六角機體)"},
        {"name": "In-House AI", "form": "Wooden Antenna Retro Robot (木質天線機器人)"},
        {"name": "Workstations", "form": "Micro Mac / Windows / Linux 3-Platform Terminals"},
        {"name": "Central Hub", "form": "White Multi-Cable Hub with braided ribbon cables"},
        {"name": "3D Floating A11y Tree", "form": "Semi-transparent frosted glass layers with e1-e6 tags"},
        {"name": "Living Room Box & Human Mouse Guard", "form": "Isolated micro living room box; remote AI non-preemptive vs human mouse"}
    ]

    # 3. Keyframe Timeline Actions (00:00 - 00:40)
    TIMELINE: List[TimelineActionFrame] = [
        TimelineActionFrame(0.0, "00:00", "Capture viewframe dissipates and transforms into e1/e2/e3 3D keys; cardboard agent arrives", "WARM_WHITE", "NONE"),
        TimelineActionFrame(4.0, "00:04", "agent-desktop open-source box unfolds; GitHub 10k+ stars burst", "WARM_WHITE", "github_star_burst"),
        TimelineActionFrame(8.0, "00:08", "Traditional screenshot paper stacks rapidly (x7 to x43)", "TRANSITION_TO_COLD", "NONE"),
        TimelineActionFrame(12.0, "00:12", "Coordinate reticle misclicks, triggering high paper tower collapse", "COLD_BLUE", "paper_stack_dust"),
        TimelineActionFrame(16.0, "00:16", "Screen UI physically decomposes into floating semi-transparent A11y tree with e1-e6 tags", "TRANSITION_TO_WARM", "NONE"),
        TimelineActionFrame(20.0, "00:20", "Click e5 executes with emerald green confirmation ripple", "WARM_WHITE", "NONE"),
        TimelineActionFrame(23.0, "00:23", "Background micro living room box unfolds; remote AI acts without preempting human mouse", "WARM_WHITE", "NONE"),
        TimelineActionFrame(27.0, "00:27", "Codex, Cursor, and In-House AI cables converge to Mac/Win/Linux stations", "WARM_WHITE", "NONE"),
        TimelineActionFrame(31.0, "00:31", "Multi-platform test checklist triggers automated execution", "WARM_WHITE", "NONE"),
        TimelineActionFrame(40.0, "00:40", "Checklist all-green passed; golden trophy rises with confetti burst finale", "WARM_WHITE", "trophy_confetti_burst")
    ]

    # 4. PBR Materials & Kinematics
    PBR_MATERIALS: Dict[str, PBRMaterial] = {
        "cardboard_agent": PBRMaterial(
            name="Matte Stitched Cardboard / Leather",
            roughness=0.78,
            metallic=0.05,
            transmission=0.0,
            notes="High roughness, subtle kraft fiber bump, perimeter cross-stitching"
        ),
        "accessibility_ui": PBRMaterial(
            name="Frosted Semi-Transparent Glass",
            roughness=0.15,
            metallic=0.0,
            transmission=0.72,
            ior=1.52,
            edge_emissive="#00F5D4",
            notes="Frosted glass body with cold cyan emissive contour edges"
        ),
        "trophy_and_stars": PBRMaterial(
            name="High-Luster Specular Gold",
            roughness=0.18,
            metallic=0.95,
            specular=0.98,
            notes="Mirror-like metallic reflections for stars and championship trophy"
        )
    }

    KINEMATICS = KinematicConstraints()

    @classmethod
    def validate_physics_constraints(cls, angular_velocity: float, checkpoint_ratio: float = 0.0) -> Dict[str, Any]:
        """
        Validates kinematic constraints:
        - Angular velocity cap <= 2.8 rad/s
        - 1.35x damping applied when exceeding or at 33%/66% checkpoints
        """
        damping_active = False
        reasons = []

        if angular_velocity > cls.KINEMATICS.max_angular_velocity_rad_s:
            damping_active = True
            reasons.append(f"Angular velocity {angular_velocity:.2f} rad/s exceeds limit {cls.KINEMATICS.max_angular_velocity_rad_s}")

        for cp in cls.KINEMATICS.audit_checkpoint_ratios:
            if abs(checkpoint_ratio - cp) < 0.02:
                damping_active = True
                reasons.append(f"Checkpoint {cp*100:.0f}% reached; mandatory 1.35x anti-jitter damping check")

        effective_damping = cls.KINEMATICS.damping_factor if damping_active else 1.0
        return {
            "valid": True,
            "damping_active": damping_active,
            "damping_factor": effective_damping,
            "reasons": reasons
        }
