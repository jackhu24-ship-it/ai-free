"""
PHANToM Grid :: MOD_SPACE_AI_INFOMOTION_LEARNER_V3_SS
core/openusd_exporter.py
零外部依賴 (Zero Pip Dependency) ASCII OpenUSD (.usda) 3D 資產生成器
直通 Blender / Maya / Unreal Engine / NVIDIA Omniverse
"""

from typing import Dict, Any, List, Optional


class ZeroDepOpenUSDExporter:
    """純文字 ASCII OpenUSD (.usda) 生成器"""

    def __init__(self, stage_name: str = "SpaceAIDatacenter"):
        self.stage_name = stage_name

    def export_usda(
        self,
        radiator_area_m2: float,
        server_rack_count: int,
        primary_color_hex: str = "#00E5FF",
        output_file_path: Optional[str] = None
    ) -> str:
        # 計算翼板幾何尺度
        wing_span = (radiator_area_m2 / 2.0) ** 0.5
        
        # 轉換十六進制顏色至 0.0~1.0 RGB
        hex_clean = primary_color_hex.lstrip("#")
        r = int(hex_clean[0:2], 16) / 255.0
        g = int(hex_clean[2:4], 16) / 255.0
        b = int(hex_clean[4:6], 16) / 255.0

        usda_content = f"""#usda 1.0
(
    defaultPrim = "{self.stage_name}"
    metersPerUnit = 1.0
    upAxis = "Y"
    doc = "PHANToM Grid SS-Tier Space AI Datacenter 3D Assets"
)

def Xform "{self.stage_name}" (
    kind = "assembly"
)
{{
    def Scope "Materials"
    {{
        def Material "Mat_RadiatorGraphene"
        {{
            def Shader "PBRShader"
            {{
                uniform token info:id = "UsdPreviewSurface"
                color3f inputs:diffuseColor = ({r:.4f}, {g:.4f}, {b:.4f})
                float inputs:roughness = 0.18
                float inputs:metallic = 0.95
                int inputs:useSpecularWorkflow = 0
                token outputs:surface
            }}
            token outputs:surface.connect = </{self.stage_name}/Materials/Mat_RadiatorGraphene/PBRShader.outputs:surface>
        }}
    }}

    def Cube "ServerCoreNode"
    {{
        double size = 4.0
        float3[] extent = [(-2, -2, -2), (2, 2, 2)]
        matrix4d xformOp:transform = ( (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1) )
        uniform token[] xformOpOrder = ["xformOp:transform"]
    }}

    def Mesh "RadiatorWing_Port" (
        prepend apiSchemas = ["MaterialBindingAPI"]
    )
    {{
        rel material:binding = </{self.stage_name}/Materials/Mat_RadiatorGraphene>
        int[] faceVertexCounts = [4]
        int[] faceVertexIndices = [0, 1, 2, 3]
        point3f[] points = [
            (2.0, 0.0, 0.0),
            (2.0 + {wing_span:.2f}, 0.0, 0.0),
            (2.0 + {wing_span:.2f}, {wing_span:.2f}, 0.0),
            (2.0, {wing_span:.2f}, 0.0)
        ]
        uniform token subdivisionScheme = "none"
    }}

    def Mesh "RadiatorWing_Starboard" (
        prepend apiSchemas = ["MaterialBindingAPI"]
    )
    {{
        rel material:binding = </{self.stage_name}/Materials/Mat_RadiatorGraphene>
        int[] faceVertexCounts = [4]
        int[] faceVertexIndices = [0, 1, 2, 3]
        point3f[] points = [
            (-2.0, 0.0, 0.0),
            (-2.0 - {wing_span:.2f}, 0.0, 0.0),
            (-2.0 - {wing_span:.2f}, {wing_span:.2f}, 0.0),
            (-2.0, {wing_span:.2f}, 0.0)
        ]
        uniform token subdivisionScheme = "none"
    }}

    def BasisCurves "LaserInterSatelliteLink"
    {{
        uniform token type = "linear"
        int[] curveVertexCounts = [2]
        point3f[] points = [ (0.0, 2.0, 0.0), (0.0, 50.0, 0.0) ]
        float[] widths = [ 0.05, 0.05 ]
    }}
}}
"""
        if output_file_path:
            with open(output_file_path, "w", encoding="utf-8") as f:
                f.write(usda_content)

        return usda_content
