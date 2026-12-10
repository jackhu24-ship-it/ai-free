import json
import os

def update_master_json():
    target_path = os.path.join(os.path.dirname(__file__), "MASTER_PALETTE_SKELETONS.json")
    with open(target_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    data["version"] = "4.0.0"
    data["total_palette_schemes"] = 17
    data["atomic_base_tokens_count"] = 5
    data["composite_combos_count"] = 12
    
    # 12 Composite Combos
    composite_combos = {
        "A_LIFECYCLE_RHYTHM_COMBOS": {
            "COMMERCIAL_FLAGSHIP_COMBO": {
                "name": "商務旗艦混搭 (03 聖殿白金 × 05 黑曜金)",
                "formula": "75% Light (03 Aurelian) + 25% Dark (05 Obsidian)",
                "canvas_base": "#F8FAFC",
                "turning_point_canvas": "#111318",
                "primary_accent": "#C5A059",
                "sub_accent": "#38BDF8",
                "use_case": "高階企業提案、商業 12 頁簡報、高信任感產品發布"
            },
            "HARDCORE_GEEK_COMBO": {
                "name": "硬核極客混搭 (01 工程藍圖 × 05 黑曜電漿)",
                "formula": "R&D Specs (01 Forge) + Live Demo (05 Obsidian Plasma)",
                "canvas_base": "#F4F3EF",
                "demo_canvas": "#111318",
                "primary_accent": "#EA580C",
                "plasma_accent": "#60A5FA",
                "use_case": "技術白皮書平時研發 + 路演一鍵切換終端機 Demo 模式"
            },
            "RED_BLUE_DEFENSE_COMBO": {
                "name": "紅藍攻防演練 (02 深空血紅 × 03 聖殿白金)",
                "formula": "Red-Team Attack (02 Crimson) vs Blue-Team Defense (03 Aurelian)",
                "attack_canvas": "#0B0E14",
                "attack_primary": "#8B1E24",
                "defense_canvas": "#F8FAFC",
                "defense_primary": "#0F172A",
                "gold_bridge": "#C89D54",
                "use_case": "高張力紅隊滲透、資安防衛對決、競品致命弱點突破"
            }
        },
        "B_SINGLE_PAGE_SEMANTIC_COMBOS": {
            "HACKATHON_DARK_OPS_COMBO": {
                "name": "黑方黑客松全能板 (05 黑曜基底 + 02 血紅 + 01 熾橘 + 04 翡翠)",
                "formula": "Base 70% (#111318/#0B0E14) + Semantic 30% (#DC2626, #EA580C, #38BDF8, #10B981)",
                "canvas": "#0B0E14",
                "opaque_card": "#161B26",
                "alert_red": "#DC2626",
                "telemetry_orange": "#EA580C",
                "core_plasma": "#38BDF8",
                "verified_green": "#10B981",
                "use_case": "黑客松路演、極客攻堅、實機跑分、零缺陷驗收頁"
            },
            "ENGINEERING_WAR_ROOM_COMBO": {
                "name": "亮色工程戰情板 (01 羊皮白基底 + 02 血紅紅線 + 04 祖母綠安全區)",
                "formula": "60% Parchment White + 30% Gunmetal Structure + 10% Status Line",
                "canvas": "#F4F3EF",
                "structure_iron": "#1F2428",
                "red_line_meltdown": "#8B1E24",
                "normal_green_zone": "#0F766E",
                "use_case": "系統架構圖、VRAM 顯存熔斷邊界、硬體在環 (HIL) 監控"
            },
            "ESG_SMART_MANUFACTURING_COMBO": {
                "name": "ESG 智慧製造板 (01 槍鐵灰 × 04 生態祖母綠)",
                "formula": "50% Ivory Surface + 30% Industrial Gunmetal + 20% Emerald Energy",
                "canvas": "#FAF8F5",
                "industrial_iron": "#1F2428",
                "green_energy": "#0F766E",
                "brass_hardware": "#B48A4E",
                "use_case": "重工業硬體製造、智慧工廠、零碳排微電網、工業4.0"
            },
            "BIOTECH_FINTECH_COMBO": {
                "name": "生醫金融科技板 (03 聖殿白金 × 04 生態祖母綠)",
                "formula": "60% Ceramic White + 25% Emerald Growth + 15% Baroque Gold",
                "canvas": "#F8FAFC",
                "header_navy": "#0F172A",
                "growth_emerald": "#0F766E",
                "prestige_gold": "#D97706",
                "use_case": "健康醫療、合成生物、企業 SaaS 財報、永續基金路演"
            },
            "AI_COMPUTE_OVERCLOCK_COMBO": {
                "name": "AI 算力超頻板 (02 深空黑基底 + 01 熾橘高負載 + 05 電漿冷卻)",
                "formula": "70% Void Dark + 20% Furnace High-Load + 10% Cryo-Cooling",
                "canvas": "#0B0E14",
                "overclock_furnace": "#EA580C",
                "cooling_plasma": "#60A5FA",
                "gold_chassis": "#C89D54",
                "use_case": "GPU/VRAM 顯存動態氣囊、CUDA 算子超頻、散熱遙測"
            }
        },
        "C_KEYWORD_DISPATCH_RULES": {
            "TRIGGER_SPEC_BLUEPRINT": {
                "keywords": ["規格", "藍圖", "架構", "白皮書", "Spec", "Architecture", "Engineering", "CAD"],
                "target_palette": "01_FORGE_BLUEPRINT",
                "visual_style": "羊皮白底 (#F4F3EF) + 槍鐵灰架構 + 熾橘數據條 (#EA580C)"
            },
            "TRIGGER_COMMERCIAL_PITCH": {
                "keywords": ["商業", "融資", "發布", "旗艦", "Pitch", "Commercial", "Roadshow", "Sovereign"],
                "target_palette": "COMMERCIAL_12_PAGE",
                "visual_style": "聖殿白金明亮基底 (#F8FAFC) + 黑曜金尊榮轉折與封底 (#111318)"
            },
            "TRIGGER_HACKATHON_DEMO": {
                "keywords": ["黑客松", "攻防", "跑分", "Demo", "Hackathon", "RedTeam", "Benchmark", "Terminal"],
                "target_palette": "HACKATHON_10_PAGE_DARK_OPS",
                "visual_style": "全暗黑基底 (#0B0E14) + 紅/橘/藍/綠四態語義霓虹光"
            },
            "TRIGGER_BIO_SUSTAINABILITY": {
                "keywords": ["永續", "生醫", "能源", "增長", "Bio", "ESG", "Green", "Health", "Ecology"],
                "target_palette": "BIOTECH_FINTECH_COMBO",
                "visual_style": "象牙陶瓷白 (#FAF8F5) + 祖母綠圖表 (#0F766E) + 巴洛克金框 (#D97706)"
            }
        }
    }
    
    data["composite_combos"] = composite_combos
    
    with open(target_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        
    print(f"Updated: {target_path}")

if __name__ == "__main__":
    update_master_json()
