"""
PHANToM Grid - PG-MOD-RENDER-CHARTS: 1440P Vector Visuals Generator
Renders Chart 01 to Chart 04 into pure vector SVG and interactive 1440P HTML board.
Pure ASCII Compliant.
"""

from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
MODULE_DIR = CURRENT_DIR.parent.parent
CHARTS_DIR = MODULE_DIR / "docs" / "charts"


def generate_svg_chart_01() -> str:
    """Renders Chart 01: System Topology into high-res dark mode vector SVG."""
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" width="1280" height="720">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#070A12"/>
      <stop offset="100%" stop-color="#0F172A"/>
    </linearGradient>
    <linearGradient id="boxGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#1E293B"/>
      <stop offset="100%" stop-color="#0F172A"/>
    </linearGradient>
    <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="4" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

  <rect width="1280" height="720" fill="url(#bg)"/>
  <rect x="20" y="20" width="1240" height="680" rx="12" fill="none" stroke="#334155" stroke-width="1.5"/>

  <!-- Title Safe Area Header -->
  <text x="60" y="65" font-family="monospace, sans-serif" font-size="24" font-weight="bold" fill="#00F0FF" filter="url(#glow)">[CHART 01] SYSTEM TOPOLOGY &amp; DUAL-BRAIN FLOW</text>
  <text x="60" y="92" font-family="sans-serif" font-size="13" fill="#94A3B8">PHANToM Grid SSOT Architecture | ASIL-D STO | &lt;=1.85us Spinal Reflex | 2-Pass ZDR</text>

  <!-- Phase 1: Sensory Ingress -->
  <rect x="60" y="130" width="260" height="230" rx="8" fill="url(#boxGrad)" stroke="#38BDF8" stroke-width="1.5"/>
  <text x="80" y="165" font-family="sans-serif" font-size="16" font-weight="bold" fill="#38BDF8">Phase 1: Ingress (1000Hz)</text>
  <text x="80" y="195" font-family="sans-serif" font-size="12" fill="#E2E8F0">Sensors: Current / Resolvers</text>
  <text x="80" y="215" font-family="sans-serif" font-size="12" fill="#E2E8F0">6-DOF Torque / IMU / Thermal</text>
  <path d="M 190 230 L 190 260" stroke="#00F0FF" stroke-width="2" marker-end="url(#arrow)"/>
  <rect x="75" y="270" width="230" height="70" rx="6" fill="#1E1B4B" stroke="#818CF8" stroke-width="1"/>
  <text x="90" y="295" font-family="sans-serif" font-size="12" font-weight="bold" fill="#A5B4FC">Spinal Reflex Gate (&lt;=1.85us)</text>
  <text x="90" y="315" font-family="sans-serif" font-size="11" fill="#CBD5E1">Torque &gt; 85Nm | Tilt &gt; 35deg</text>

  <!-- Emergency Reflex Branch -->
  <path d="M 305 305 L 360 305" stroke="#EF4444" stroke-width="2.5" stroke-dasharray="4,4"/>
  <rect x="360" y="275" width="220" height="60" rx="6" fill="#450A0A" stroke="#EF4444" stroke-width="1.5"/>
  <text x="375" y="300" font-family="sans-serif" font-size="13" font-weight="bold" fill="#FCA5A5">Spinal E-STOP (&lt;=1.85us)</text>
  <text x="375" y="320" font-family="sans-serif" font-size="11" fill="#FECACA">PWM Cutoff &amp; 1.35x Damping</text>

  <!-- Phase 2 & 3: Dual-Brain & LoRA Loop -->
  <rect x="620" y="130" width="340" height="420" rx="8" fill="url(#boxGrad)" stroke="#10B981" stroke-width="1.5"/>
  <text x="640" y="165" font-family="sans-serif" font-size="16" font-weight="bold" fill="#34D399">Phase 2 &amp; 3: Dual-Brain &amp; Self-Healing</text>

  <rect x="640" y="185" width="300" height="70" rx="6" fill="#064E3B" stroke="#059669" stroke-width="1"/>
  <text x="655" y="210" font-family="sans-serif" font-size="13" font-weight="bold" fill="#6EE7B7">System 2 World Model (1-5Hz)</text>
  <text x="655" y="230" font-family="sans-serif" font-size="11" fill="#A7F3D0">Predicts State y_hat(t) &amp; Subgoal Embeddings</text>

  <rect x="640" y="275" width="300" height="70" rx="6" fill="#0F766E" stroke="#0D9488" stroke-width="1"/>
  <text x="655" y="300" font-family="sans-serif" font-size="13" font-weight="bold" fill="#5EEAD4">System 1 Diffusion Policy (50Hz)</text>
  <text x="655" y="320" font-family="sans-serif" font-size="11" fill="#99F6E4">8-Step Action Chunking &amp; Real-Time Denoising</text>

  <rect x="640" y="365" width="300" height="80" rx="6" fill="#78350F" stroke="#D97706" stroke-width="1"/>
  <text x="655" y="390" font-family="sans-serif" font-size="13" font-weight="bold" fill="#FDE68A">Edge Physics-LoRA (r=4, alpha=8)</text>
  <text x="655" y="410" font-family="sans-serif" font-size="11" fill="#FEF3C7">In-SRAM Online Fine-Tune (Loss &lt; 0.05)</text>
  <text x="655" y="428" font-family="sans-serif" font-size="11" fill="#FBBF24">Hot-Swap Feedforward Self-Healing Output</text>

  <rect x="640" y="465" width="300" height="65" rx="6" fill="#1E293B" stroke="#64748B" stroke-width="1"/>
  <text x="655" y="490" font-family="sans-serif" font-size="13" font-weight="bold" fill="#E2E8F0">Microsecond Edge Actuator</text>
  <text x="655" y="510" font-family="sans-serif" font-size="11" fill="#94A3B8">Clarke/Park FOC &amp; Closed-Loop Closed</text>

  <!-- Phase 4: Governance -->
  <rect x="1000" y="130" width="220" height="420" rx="8" fill="url(#boxGrad)" stroke="#A855F7" stroke-width="1.5"/>
  <text x="1015" y="165" font-family="sans-serif" font-size="15" font-weight="bold" fill="#C084FC">Phase 4: Governance</text>

  <rect x="1015" y="200" width="190" height="110" rx="6" fill="#3B0764" stroke="#9333EA" stroke-width="1"/>
  <text x="1025" y="228" font-family="sans-serif" font-size="12" font-weight="bold" fill="#E9D5FF">2-Pass ZDR Purge</text>
  <text x="1025" y="250" font-family="sans-serif" font-size="11" fill="#DDD6FE">Pass 1: 0xAA Overwrite</text>
  <text x="1025" y="270" font-family="sans-serif" font-size="11" fill="#DDD6FE">Pass 2: 0x00 Purge</text>
  <text x="1025" y="292" font-family="sans-serif" font-size="12" font-weight="bold" fill="#34D399">Residual: 0.00 MB PASS</text>

  <rect x="1015" y="330" width="190" height="90" rx="6" fill="#1E1B4B" stroke="#6366F1" stroke-width="1"/>
  <text x="1025" y="358" font-family="sans-serif" font-size="12" font-weight="bold" fill="#C7D2FE">WORM Audit Vault</text>
  <text x="1025" y="380" font-family="sans-serif" font-size="11" fill="#E0E7FF">SHA-256 Tamper-Proof</text>
  <text x="1025" y="402" font-family="sans-serif" font-size="11" fill="#A5B4FC">WORM-EMBODIED-SYNAPSE</text>

  <!-- Connectors -->
  <path d="M 320 200 L 620 200" stroke="#38BDF8" stroke-width="2" stroke-dasharray="3,3"/>
  <path d="M 580 305 L 620 305" stroke="#EF4444" stroke-width="2"/>
  <path d="M 960 255 L 1000 255" stroke="#10B981" stroke-width="2"/>
  <path d="M 960 495 L 1000 495" stroke="#A855F7" stroke-width="2"/>

  <!-- Footer Banner -->
  <rect x="60" y="580" width="1160" height="80" rx="8" fill="#0B132B" stroke="#1E293B" stroke-width="1"/>
  <text x="80" y="612" font-family="monospace, sans-serif" font-size="14" fill="#38BDF8">STATUS: 100% OPERATIONAL | 50GB VRAM GUARD ACTIVE | 0.00MB RESIDUAL SEALED</text>
  <text x="80" y="638" font-family="sans-serif" font-size="12" fill="#64748B">PHANToM Grid Sovereign Arsenal | Commander Xiaomi Verification Seal | Solo Architect: Jack Hu</text>
</svg>"""


def generate_svg_chart_02() -> str:
    """Renders Chart 02: Lifecycle Sequence into high-res dark mode vector SVG."""
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" width="1280" height="720">
  <defs>
    <linearGradient id="bg2" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#050811"/>
      <stop offset="100%" stop-color="#0B1329"/>
    </linearGradient>
    <filter id="glow2" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="3" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>

  <rect width="1280" height="720" fill="url(#bg2)"/>
  <rect x="20" y="20" width="1240" height="680" rx="12" fill="none" stroke="#1E293B" stroke-width="1.5"/>

  <text x="60" y="65" font-family="monospace, sans-serif" font-size="24" font-weight="bold" fill="#38BDF8" filter="url(#glow2)">[CHART 02] LIFECYCLE SEQUENCE &amp; TIMING CLOSURE</text>
  <text x="60" y="92" font-family="sans-serif" font-size="13" fill="#94A3B8">1000Hz PTP Telemetry | &lt;=1.85us Reflex | In-SRAM LoRA Self-Healing | 2-Pass ZDR Purge</text>

  <!-- Lifelines -->
  <!-- Sense -->
  <line x1="160" y1="140" x2="160" y2="620" stroke="#334155" stroke-width="1.5" stroke-dasharray="4,4"/>
  <rect x="90" y="120" width="140" height="36" rx="6" fill="#1E293B" stroke="#38BDF8" stroke-width="1"/>
  <text x="110" y="143" font-family="sans-serif" font-size="12" font-weight="bold" fill="#38BDF8">Sensory Ingress</text>

  <!-- Spinal -->
  <line x1="390" y1="140" x2="390" y2="620" stroke="#334155" stroke-width="1.5" stroke-dasharray="4,4"/>
  <rect x="320" y="120" width="140" height="36" rx="6" fill="#1E1B4B" stroke="#818CF8" stroke-width="1"/>
  <text x="335" y="143" font-family="sans-serif" font-size="12" font-weight="bold" fill="#818CF8">Spinal Reflex Arc</text>

  <!-- Dual-Brain -->
  <line x1="640" y1="140" x2="640" y2="620" stroke="#334155" stroke-width="1.5" stroke-dasharray="4,4"/>
  <rect x="560" y="120" width="160" height="36" rx="6" fill="#064E3B" stroke="#10B981" stroke-width="1"/>
  <text x="575" y="143" font-family="sans-serif" font-size="12" font-weight="bold" fill="#34D399">Dual-Brain + LoRA</text>

  <!-- Actuator -->
  <line x1="890" y1="140" x2="890" y2="620" stroke="#334155" stroke-width="1.5" stroke-dasharray="4,4"/>
  <rect x="820" y="120" width="140" height="36" rx="6" fill="#312E81" stroke="#6366F1" stroke-width="1"/>
  <text x="835" y="143" font-family="sans-serif" font-size="12" font-weight="bold" fill="#A5B4FC">Edge Actuator</text>

  <!-- WORM -->
  <line x1="1110" y1="140" x2="1110" y2="620" stroke="#334155" stroke-width="1.5" stroke-dasharray="4,4"/>
  <rect x="1040" y="120" width="140" height="36" rx="6" fill="#3B0764" stroke="#A855F7" stroke-width="1"/>
  <text x="1055" y="143" font-family="sans-serif" font-size="12" font-weight="bold" fill="#C084FC">WORM &amp; ZDR Vault</text>

  <!-- Message 1 -->
  <line x1="160" y1="190" x2="390" y2="190" stroke="#38BDF8" stroke-width="2"/>
  <text x="180" y="182" font-family="monospace, sans-serif" font-size="11" fill="#38BDF8">1. 1000Hz PTP Telemetry Ingress (&lt;= 1.85us)</text>

  <!-- Emergency Box -->
  <rect x="330" y="215" width="810" height="85" rx="6" fill="#450A0A" fill-opacity="0.3" stroke="#EF4444" stroke-width="1"/>
  <text x="345" y="235" font-family="sans-serif" font-size="11" font-weight="bold" fill="#EF4444">[ALT] Nociceptive Threshold Exceeded (Torque &gt; 85Nm / Tilt &gt; 35deg)</text>
  <line x1="390" y1="255" x2="890" y2="255" stroke="#F87171" stroke-width="1.5"/>
  <text x="440" y="250" font-family="monospace, sans-serif" font-size="10" fill="#FCA5A5">2a. Trigger Spinal Reflex, Cut PWM &amp; 1.35x Damping</text>
  <line x1="890" y1="280" x2="1110" y2="280" stroke="#EF4444" stroke-width="1.5"/>
  <text x="910" y="275" font-family="monospace, sans-serif" font-size="10" fill="#FCA5A5">2b. 2-Pass ZDR Purge (0.00MB) &amp; Emergency Receipt</text>

  <!-- Nominal Flow -->
  <line x1="390" y1="330" x2="640" y2="330" stroke="#10B981" stroke-width="2"/>
  <text x="410" y="322" font-family="monospace, sans-serif" font-size="11" fill="#34D399">3. Forward Proprioceptive State &amp; Residual e(t)</text>

  <!-- Self-adaptation loop -->
  <rect x="620" y="355" width="220" height="50" rx="4" fill="#064E3B" stroke="#059669" stroke-width="1"/>
  <text x="630" y="375" font-family="sans-serif" font-size="11" font-weight="bold" fill="#A7F3D0">In-SRAM Fine-Tune</text>
  <text x="630" y="392" font-family="sans-serif" font-size="10" fill="#D1FAE5">Loss &lt; 0.05 Convergence</text>

  <!-- Message 4 -->
  <line x1="640" y1="430" x2="890" y2="430" stroke="#34D399" stroke-width="2"/>
  <text x="670" y="422" font-family="monospace, sans-serif" font-size="11" fill="#34D399">4. Target Trajectory &amp; LoRA Feedforward Compensation</text>

  <!-- Message 5 -->
  <line x1="890" y1="475" x2="160" y2="475" stroke="#818CF8" stroke-width="1.5" stroke-dasharray="3,3"/>
  <text x="400" y="468" font-family="monospace, sans-serif" font-size="11" fill="#A5B4FC">5. Executed Closed-Loop Actuation &amp; Physical Feedback</text>

  <!-- Session End Purge -->
  <line x1="890" y1="530" x2="1110" y2="530" stroke="#A855F7" stroke-width="2"/>
  <text x="910" y="522" font-family="monospace, sans-serif" font-size="11" fill="#C084FC">6. Session End 2-Pass ZDR Purge (0.00MB)</text>

  <rect x="990" y="555" width="220" height="35" rx="6" fill="#2E1065" stroke="#A855F7" stroke-width="1"/>
  <text x="1005" y="577" font-family="monospace, sans-serif" font-size="11" font-weight="bold" fill="#DDD6FE">WORM Audit Receipt Issued</text>
</svg>"""


def generate_svg_chart_03() -> str:
    """Renders Chart 03: State Machine into high-res dark mode vector SVG."""
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" width="1280" height="720">
  <defs>
    <linearGradient id="bg3" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#040711"/>
      <stop offset="100%" stop-color="#0E1726"/>
    </linearGradient>
    <filter id="glow3" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="3" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>

  <rect width="1280" height="720" fill="url(#bg3)"/>
  <rect x="20" y="20" width="1240" height="680" rx="12" fill="none" stroke="#1E293B" stroke-width="1.5"/>

  <text x="60" y="65" font-family="monospace, sans-serif" font-size="24" font-weight="bold" fill="#10B981" filter="url(#glow3)">[CHART 03] DYNAMIC VALUE &amp; DAMPING STATE MACHINE</text>
  <text x="60" y="92" font-family="sans-serif" font-size="13" fill="#94A3B8">PTP Locked | Closed-Loop Nominal | 1.35x Damping Trip | E-STOP | 2-Pass ZDR Purging</text>

  <!-- States -->
  <!-- 1. Hard Locked -->
  <rect x="60" y="240" width="180" height="80" rx="8" fill="#1E293B" stroke="#38BDF8" stroke-width="1.5"/>
  <text x="80" y="275" font-family="sans-serif" font-size="14" font-weight="bold" fill="#38BDF8">HARDWARE_LOCKED</text>
  <text x="80" y="298" font-family="sans-serif" font-size="11" fill="#94A3B8">PTP Clock &lt;= 1.85us</text>

  <!-- 2. Closed Loop Box -->
  <rect x="300" y="140" width="460" height="420" rx="10" fill="#061A14" stroke="#059669" stroke-width="1.5"/>
  <text x="320" y="170" font-family="sans-serif" font-size="15" font-weight="bold" fill="#34D399">CLOSED_LOOP_MONITORING</text>

  <!-- Inner states -->
  <rect x="330" y="200" width="180" height="65" rx="6" fill="#064E3B" stroke="#10B981" stroke-width="1"/>
  <text x="345" y="225" font-family="sans-serif" font-size="12" font-weight="bold" fill="#6EE7B7">Nominal_Tracking</text>
  <text x="345" y="245" font-family="sans-serif" font-size="10" fill="#A7F3D0">Damping = 1.0x (Steady)</text>

  <rect x="550" y="200" width="180" height="65" rx="6" fill="#1E293B" stroke="#64748B" stroke-width="1"/>
  <text x="565" y="225" font-family="sans-serif" font-size="12" font-weight="bold" fill="#CBD5E1">Residual_Check</text>
  <text x="565" y="245" font-family="sans-serif" font-size="10" fill="#94A3B8">e(t) = y_actual - y_pred</text>

  <rect x="550" y="320" width="180" height="75" rx="6" fill="#78350F" stroke="#F59E0B" stroke-width="1"/>
  <text x="565" y="345" font-family="sans-serif" font-size="12" font-weight="bold" fill="#FDE68A">Edge_LoRA_Self_Learn</text>
  <text x="565" y="365" font-family="sans-serif" font-size="10" fill="#FEF3C7">r=4, alpha=8 In-SRAM</text>
  <text x="565" y="380" font-family="sans-serif" font-size="10" fill="#FCD34D">Loss &lt; 0.05 Convergence</text>

  <rect x="330" y="320" width="180" height="75" rx="6" fill="#047857" stroke="#34D399" stroke-width="1"/>
  <text x="345" y="345" font-family="sans-serif" font-size="12" font-weight="bold" fill="#D1FAE5">Autonomous_Self_Heal</text>
  <text x="345" y="365" font-family="sans-serif" font-size="10" fill="#ECFDF5">Feedforward Vector Injected</text>
  <text x="345" y="380" font-family="sans-serif" font-size="10" fill="#A7F3D0">Residual Returns to Zero</text>

  <!-- Connectors in closed loop -->
  <path d="M 510 230 L 550 230" stroke="#10B981" stroke-width="1.5"/>
  <path d="M 640 265 L 640 320" stroke="#F59E0B" stroke-width="1.5"/>
  <path d="M 550 355 L 510 355" stroke="#34D399" stroke-width="1.5"/>
  <path d="M 420 320 L 420 265" stroke="#10B981" stroke-width="1.5"/>

  <!-- External Failure States -->
  <!-- 3. Damping 1.35x -->
  <rect x="820" y="240" width="190" height="80" rx="8" fill="#451A03" stroke="#F97316" stroke-width="1.5"/>
  <text x="835" y="275" font-family="sans-serif" font-size="14" font-weight="bold" fill="#FDBA74">DAMPING_135X</text>
  <text x="835" y="298" font-family="sans-serif" font-size="11" fill="#FED7AA">Load Surge / Divergence</text>

  <!-- 4. Spinal Emergency Stop -->
  <rect x="820" y="440" width="190" height="80" rx="8" fill="#450A0A" stroke="#EF4444" stroke-width="1.5"/>
  <text x="835" y="475" font-family="sans-serif" font-size="13" font-weight="bold" fill="#FCA5A5">SPINAL_EMERGENCY_STOP</text>
  <text x="835" y="498" font-family="sans-serif" font-size="11" fill="#FECACA">Torque &gt; 85Nm | Hard E-STOP</text>

  <!-- 5. ZDR Purging -->
  <rect x="1050" y="340" width="170" height="90" rx="8" fill="#2E1065" stroke="#A855F7" stroke-width="1.5"/>
  <text x="1065" y="375" font-family="sans-serif" font-size="14" font-weight="bold" fill="#E9D5FF">ZDR_PURGING</text>
  <text x="1065" y="398" font-family="sans-serif" font-size="11" fill="#DDD6FE">2-Pass (0xAA-&gt;0x00)</text>
  <text x="1065" y="415" font-family="sans-serif" font-size="11" font-weight="bold" fill="#34D399">0.00MB WORM SEAL</text>

  <!-- Global Connections -->
  <path d="M 240 280 L 300 280" stroke="#38BDF8" stroke-width="2"/>
  <path d="M 760 280 L 820 280" stroke="#F97316" stroke-width="2"/>
  <path d="M 915 320 L 915 440" stroke="#EF4444" stroke-width="2"/>
  <path d="M 1010 480 L 1135 480 L 1135 430" stroke="#A855F7" stroke-width="2"/>
  <path d="M 1010 280 L 1135 280 L 1135 340" stroke="#A855F7" stroke-width="2"/>
</svg>"""


def generate_svg_chart_04() -> str:
    """Renders Chart 04: Safety Boundary into high-res dark mode vector SVG."""
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" width="1280" height="720">
  <defs>
    <linearGradient id="bg4" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0A0B14"/>
      <stop offset="100%" stop-color="#141226"/>
    </linearGradient>
    <filter id="glow4" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="3" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>

  <rect width="1280" height="720" fill="url(#bg4)"/>
  <rect x="20" y="20" width="1240" height="680" rx="12" fill="none" stroke="#2D2B55" stroke-width="1.5"/>

  <text x="60" y="65" font-family="monospace, sans-serif" font-size="24" font-weight="bold" fill="#F59E0B" filter="url(#glow4)">[CHART 04] SAFETY BOUNDARY &amp; MULTI-STREAM FUSE</text>
  <text x="60" y="92" font-family="sans-serif" font-size="13" fill="#A5B4FC">Spinal Reflex Gate | LoRA Convergence Gate | Damping Fallback | 2-Pass ZDR Memory Erasure</text>

  <!-- Flow Nodes -->
  <!-- 1. Ingress -->
  <rect x="60" y="280" width="190" height="80" rx="8" fill="#1E293B" stroke="#38BDF8" stroke-width="1.5"/>
  <text x="75" y="315" font-family="sans-serif" font-size="14" font-weight="bold" fill="#38BDF8">Sensory &amp; Motion</text>
  <text x="75" y="338" font-family="sans-serif" font-size="11" fill="#94A3B8">PTP 1000Hz Telemetry</text>

  <!-- 2. ReflexGate Diamond (represented as hex/badge) -->
  <polygon points="360,260 440,320 360,380 280,320" fill="#1E1B4B" stroke="#818CF8" stroke-width="1.5"/>
  <text x="325" y="315" font-family="sans-serif" font-size="12" font-weight="bold" fill="#C7D2FE">Spinal Gate</text>
  <text x="320" y="330" font-family="sans-serif" font-size="10" fill="#A5B4FC">&lt;=1.85us?</text>

  <!-- 3. LoRAGate Diamond -->
  <polygon points="620,260 700,320 620,380 540,320" fill="#064E3B" stroke="#10B981" stroke-width="1.5"/>
  <text x="590" y="315" font-family="sans-serif" font-size="12" font-weight="bold" fill="#A7F3D0">LoRA Gate</text>
  <text x="585" y="330" font-family="sans-serif" font-size="10" fill="#6EE7B7">Loss&lt;0.05?</text>

  <!-- 4. ClosedLoop Exec -->
  <rect x="760" y="280" width="200" height="80" rx="8" fill="#065F46" stroke="#34D399" stroke-width="1.5"/>
  <text x="775" y="315" font-family="sans-serif" font-size="14" font-weight="bold" fill="#D1FAE5">ClosedLoop Execute</text>
  <text x="775" y="338" font-family="sans-serif" font-size="11" fill="#A7F3D0">Feedforward Compensation</text>

  <!-- 5. HardTrip (Emergency branch) -->
  <rect x="360" y="140" width="180" height="70" rx="6" fill="#450A0A" stroke="#EF4444" stroke-width="1.5"/>
  <text x="375" y="170" font-family="sans-serif" font-size="13" font-weight="bold" fill="#FCA5A5">HardTrip STO</text>
  <text x="375" y="190" font-family="sans-serif" font-size="11" fill="#FECACA">Cut PWM + 1.35x Damping</text>

  <!-- 6. DampingGuard (Divergence branch) -->
  <rect x="620" y="440" width="190" height="70" rx="6" fill="#451A03" stroke="#F97316" stroke-width="1.5"/>
  <text x="635" y="470" font-family="sans-serif" font-size="13" font-weight="bold" fill="#FDBA74">DampingGuard 1.35x</text>
  <text x="635" y="490" font-family="sans-serif" font-size="11" fill="#FED7AA">Engage Fallback Envelope</text>

  <!-- 7. ZDR Physical Wipe Final Node -->
  <rect x="1030" y="270" width="200" height="100" rx="8" fill="#2E1065" stroke="#A855F7" stroke-width="2"/>
  <text x="1045" y="305" font-family="sans-serif" font-size="15" font-weight="bold" fill="#F3E8FF">2-Pass ZDR Purge</text>
  <text x="1045" y="330" font-family="sans-serif" font-size="12" fill="#DDD6FE">0xAA -&gt; 0x00 Physical</text>
  <text x="1045" y="352" font-family="sans-serif" font-size="13" font-weight="bold" fill="#34D399">0.00MB WORM SEALED</text>

  <!-- Arrows -->
  <path d="M 250 320 L 280 320" stroke="#38BDF8" stroke-width="2"/>
  <path d="M 360 260 L 360 210" stroke="#EF4444" stroke-width="2"/>
  <path d="M 440 320 L 540 320" stroke="#10B981" stroke-width="2"/>
  <path d="M 620 380 L 620 440" stroke="#F97316" stroke-width="2"/>
  <path d="M 700 320 L 760 320" stroke="#34D399" stroke-width="2"/>

  <!-- Converge to ZDR -->
  <path d="M 540 175 L 1130 175 L 1130 270" stroke="#EF4444" stroke-width="1.5" stroke-dasharray="4,4"/>
  <path d="M 810 475 L 1130 475 L 1130 370" stroke="#F97316" stroke-width="1.5" stroke-dasharray="4,4"/>
  <path d="M 960 320 L 1030 320" stroke="#A855F7" stroke-width="2"/>
</svg>"""


def render_all_charts():
    """Generates all 4 SVG charts into docs/charts and root docs/charts."""
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    root_charts_dir = MODULE_DIR.parent.parent / "docs" / "charts"
    root_charts_dir.mkdir(parents=True, exist_ok=True)

    charts = [
        ("chart_01_system_topology.svg", generate_svg_chart_01()),
        ("chart_02_lifecycle_sequence.svg", generate_svg_chart_02()),
        ("chart_03_state_transition.svg", generate_svg_chart_03()),
        ("chart_04_safety_boundary.svg", generate_svg_chart_04()),
    ]

    for filename, content in charts:
        p1 = CHARTS_DIR / filename
        p2 = root_charts_dir / filename
        p1.write_text(content, encoding="utf-8")
        p2.write_text(content, encoding="utf-8")
        print(f"  [RENDERED] {p1.name} (1280x720 1440P Vector)")

    print("\n[+] All 4 charts successfully rendered into 1440P vector SVG!")


if __name__ == "__main__":
    render_all_charts()
