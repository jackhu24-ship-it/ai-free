import json
import os
import sys

def load_master_palette():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    master_path = os.path.join(current_dir, "MASTER_PALETTE_SKELETONS.json")
    if not os.path.exists(master_path):
        # Fallback to module library path
        master_path = os.path.join(current_dir, "..", "04_功能模組庫_Level2_Modules", "00_DESIGN_SKELETONS", "MASTER_PALETTE_SKELETONS.json")
    with open(master_path, "r", encoding="utf-8") as f:
        return json.load(f)

def resolve_palette(query: str):
    """
    Given a query keyword or topic, automatically resolves the matching
    palette from the 17 standardized schemes (5 atomic + 12 combos).
    """
    data = load_master_palette()
    combos = data.get("composite_combos", {})
    rules = combos.get("C_KEYWORD_DISPATCH_RULES", {})
    
    query_lower = query.strip().lower()
    
    # 1. Check keyword triggers
    matched_target = None
    matched_reason = None
    
    for rule_id, rule_info in rules.items():
        for kw in rule_info.get("keywords", []):
            if kw.lower() in query_lower or query_lower in kw.lower():
                matched_target = rule_info.get("target_palette")
                matched_reason = f"Matched keyword [{kw}] via rule [{rule_id}]"
                break
        if matched_target:
            break
            
    # 2. Check direct base themes
    if not matched_target:
        base_themes = data.get("base_themes", {})
        for theme_id in base_themes.keys():
            if theme_id.lower() in query_lower:
                matched_target = theme_id
                matched_reason = f"Direct match on base theme ID [{theme_id}]"
                break

    # 3. Default fallback
    if not matched_target:
        matched_target = "01_FORGE_BLUEPRINT"
        matched_reason = "Default fallback to engineering blueprint"

    # Resolve details
    result = {
        "query": query,
        "matched_target": matched_target,
        "reason": matched_reason,
        "typography": data.get("typography_and_subtitles", {}),
        "guardrails": data.get("layout_guardrails", {})
    }
    
    if matched_target in data.get("base_themes", {}):
        result["type"] = "ATOMIC_BASE_THEME"
        result["tokens"] = data["base_themes"][matched_target]
    elif matched_target in data.get("deck_profiles", {}):
        result["type"] = "DECK_PROFILE"
        result["tokens"] = data["deck_profiles"][matched_target]
    else:
        # Check in composite combos
        all_combos = {}
        all_combos.update(combos.get("A_LIFECYCLE_RHYTHM_COMBOS", {}))
        all_combos.update(combos.get("B_SINGLE_PAGE_SEMANTIC_COMBOS", {}))
        if matched_target in all_combos:
            result["type"] = "COMPOSITE_COMBO"
            result["tokens"] = all_combos[matched_target]
            
    return result

if __name__ == "__main__":
    query_text = sys.argv[1] if len(sys.argv) > 1 else "黑客松跑分"
    res = resolve_palette(query_text)
    print(json.dumps(res, ensure_ascii=False, indent=2))
