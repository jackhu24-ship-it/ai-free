import json
import os
import sys

def load_master_palette():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    master_path = os.path.join(current_dir, "MASTER_PALETTE_SKELETONS.json")
    if not os.path.exists(master_path):
        master_path = os.path.join(current_dir, "..", "04_功能模組庫_Level2_Modules", "00_DESIGN_SKELETONS", "MASTER_PALETTE_SKELETONS.json")
    with open(master_path, "r", encoding="utf-8") as f:
        return json.load(f)

def resolve_palette(query: str):
    """
    Microsecond Palette Dispatcher for PHANToM GRID Design Skeletons v16.0.0.
    Resolves against:
      - 14 Atomic Base Themes (01_FORGE through 14_IKARUGA)
      - 32 Composite Hybrid Boards (Category A, B, C)
      - 4 Special Outro & Badge Components
    """
    data = load_master_palette()
    query_lower = query.strip().lower()
    
    atomic_themes = data.get("atomic_base_themes", {})
    hybrid_boards = data.get("composite_hybrid_boards", {})
    special_components = data.get("outro_and_badge_components", {})

    matched_target = None
    matched_type = None
    matched_reason = None
    matched_data = None

    # 1. Check Special Outro & Badge components
    for comp_id, comp_info in special_components.items():
        if comp_id.lower() in query_lower:
            matched_target = comp_id
            matched_type = "special_component"
            matched_reason = f"Exact match on special component [{comp_id}]"
            matched_data = comp_info
            break

    # 2. Check Category C Keyword Triggers
    if not matched_target and "category_C_keyword_triggers" in hybrid_boards:
        cat_c = hybrid_boards["category_C_keyword_triggers"]
        for trig_id, trig_info in cat_c.items():
            kws = trig_info.get("keywords", [])
            for kw in kws:
                if kw.lower() in query_lower or query_lower in kw.lower():
                    matched_target = trig_info.get("target_palette") or trig_id
                    matched_type = "keyword_trigger"
                    matched_reason = f"Triggered keyword [{kw}] via [{trig_id}]"
                    matched_data = trig_info
                    break
            if matched_target:
                break

    # 3. Check Direct Atomic Theme Match (by ID or alias)
    if not matched_target:
        for theme_id, info in atomic_themes.items():
            alias = theme_id.lower()
            name = info.get("name", "").lower()
            if alias in query_lower or query_lower in alias or any(part in query_lower for part in alias.split("_")):
                matched_target = theme_id
                matched_type = "atomic_base_theme"
                matched_reason = f"Direct match on atomic theme [{theme_id}]"
                matched_data = info
                break

    # 4. Check Category A & B Hybrid Boards
    if not matched_target:
        for cat_name in ["category_A_cross_page_rhythm", "category_B_semantic_overlay"]:
            cat_dict = hybrid_boards.get(cat_name, {})
            for b_id, b_info in cat_dict.items():
                if b_id.lower() in query_lower or query_lower in b_id.lower():
                    matched_target = b_id
                    matched_type = cat_name
                    matched_reason = f"Match on hybrid board [{b_id}]"
                    matched_data = b_info
                    break
            if matched_target:
                break

    # 5. Default Fallback
    if not matched_target:
        matched_target = "01_FORGE_BLUEPRINT"
        matched_type = "atomic_base_theme"
        matched_reason = "Default fallback to engineering blueprint"
        matched_data = atomic_themes.get("01_FORGE_BLUEPRINT", {})

    # If matched_data is an atomic theme or points to one
    theme_tokens = None
    if matched_target in atomic_themes:
        theme_tokens = atomic_themes[matched_target]
    elif matched_data and "target_palette" in matched_data and matched_data["target_palette"] in atomic_themes:
        theme_tokens = atomic_themes[matched_data["target_palette"]]

    return {
        "version": data.get("version", "16.0.0"),
        "query": query,
        "matched_target": matched_target,
        "matched_type": matched_type,
        "reason": matched_reason,
        "matched_data": matched_data,
        "theme_tokens": theme_tokens,
        "typography": data.get("typography_and_subtitles", {}),
        "guardrails": data.get("layout_guardrails", {})
    }

if __name__ == "__main__":
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
    else:
        query = "gundam mecha robotics"
    
    res = resolve_palette(query)
    print(json.dumps(res, ensure_ascii=False, indent=2))
