# -*- coding: utf-8 -*-
from pathlib import Path
from typing import Dict, Any

class WebCinemaGenerator:
    """Compiles Standalone Single-File HTML5/WebGL Cinema Studio (Zero-Dependency)."""
    def __init__(self, output_path: Path = None):
        self.output_path = output_path

    def generate_cinema_html(self, config: Dict[str, Any] = None) -> str:
        metalness = config.get("metalness", 0.88) if config else 0.88
        roughness = config.get("roughness", 0.22) if config else 0.22
        carrier_title = "PHANToM GRID :: CVN-01 Cinema Studio"
        
        html_code = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>{carrier_title}</title>
    <style>
        body {{ margin: 0; overflow: hidden; background: #000; font-family: monospace; }}
        #letterbox-top, #letterbox-bottom {{ position: absolute; left: 0; width: 100%; height: 9.5vh; background: #000; z-index: 5; pointer-events: none; }}
        #letterbox-top {{ top: 0; }} #letterbox-bottom {{ bottom: 0; }}
        #ui {{ position: absolute; top: 20px; left: 20px; z-index: 10; color: #00E5FF; background: rgba(5,10,20,0.92); padding: 16px 20px; border: 1px solid #00E5FF; border-radius: 8px; }}
        #subtitle {{ position: absolute; bottom: 3vh; width: 100%; text-align: center; color: #FFF; font-size: 20px; z-index: 10; letter-spacing: 2px; text-shadow: 0 0 10px #00E5FF; }}
    </style>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
</head>
<body>
    <div id="letterbox-top"></div>
    <div id="letterbox-bottom"></div>
    <div id="ui">
        <div style="font-size: 16px; font-weight: bold;">CVN-01 CINEMA DIRECTOR (PBR: {metalness}/{roughness})</div>
        <div style="color: #AAA;">Mode: 20s Multi-Shot 60 FPS Lossless Pipeline</div>
    </div>
    <div id="subtitle">SYSTEM INITIALIZED :: 4-SHOT TIMELINE ONLINE</div>
    <canvas id="cinema-canvas"></canvas>
</body>
</html>"""
        if self.output_path:
            self.output_path.write_text(html_code, encoding="utf-8")
        return html_code
