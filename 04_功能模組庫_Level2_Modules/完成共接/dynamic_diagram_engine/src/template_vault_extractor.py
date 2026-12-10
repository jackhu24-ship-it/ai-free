"""
PHANToM Grid :: Dynamic Diagram & Template Vault Extractor (PG-MOD-31)
Standard: Rule 266 (Content First 85/10/5), Rule 267 (Zero-Memorization Alias Matching)
Features: Decoupled style extraction, default slide budget (Page Count), and flexible page override.
"""

import os
import re
import json
import argparse
from typing import List, Dict, Any, Optional, Tuple

MODULE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VAULT_DIR = os.path.join(MODULE_ROOT, "templates_vault")
REGISTRY_PATH = os.path.join(VAULT_DIR, "template_registry.json")


def load_registry() -> Dict[str, Any]:
    if not os.path.exists(REGISTRY_PATH):
        return {
            "registry_version": "1.1.0",
            "design_constitution": "Content First (85% Neutral / 10% Structure / 5% Accent)",
            "saved_templates": []
        }
    with open(REGISTRY_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_registry(registry_data: Dict[str, Any]) -> None:
    os.makedirs(VAULT_DIR, exist_ok=True)
    with open(REGISTRY_PATH, "w", encoding="utf-8") as f:
        json.dump(registry_data, f, ensure_ascii=False, indent=2)


def list_templates() -> List[Dict[str, Any]]:
    reg = load_registry()
    return reg.get("saved_templates", [])


def parse_page_budget(query: str, fallback_pages: int = 8) -> Tuple[str, int]:
    """Extracts page count from natural language (e.g., '黑金高奢風 5 頁' or '頁數設定為 12 頁')."""
    page_match = re.search(r"(\d+)\s*(?:頁|pages|slides)", query, re.IGNORECASE)
    if page_match:
        pages = int(page_match.group(1))
        clean_query = re.sub(r"(\d+)\s*(?:頁|pages|slides)", "", query, flags=re.IGNORECASE).strip()
        return clean_query, pages
    return query.strip(), fallback_pages


def find_template(query: str) -> Optional[Dict[str, Any]]:
    clean_query, _ = parse_page_budget(query)
    templates = list_templates()
    query_clean = clean_query.lower()

    # 1. Exact ID match
    for tpl in templates:
        if tpl.get("template_id", "").lower() == query_clean:
            return tpl
    # 2. Alias keyword match
    for tpl in templates:
        for kw in tpl.get("alias_keywords", []):
            if kw.lower() in query_clean or query_clean in kw.lower():
                return tpl
    return None


def extract_template(
    source_html_path: str,
    template_id: str,
    alias_keywords: List[str],
    best_for: str,
    default_pages: int = 8,
    page_structure: Optional[List[str]] = None,
    category_tag: str = "SOVEREIGN DECK",
    palette: Optional[Dict[str, str]] = None
) -> str:
    """Extracts CSS and structural layout into a clean skeleton template with page budget."""
    if not os.path.exists(source_html_path):
        raise FileNotFoundError(f"Source HTML not found: {source_html_path}")

    with open(source_html_path, "r", encoding="utf-8") as f:
        html = f.read()

    # Extract CSS styling
    style_match = re.search(r"<style>(.*?)</style>", html, re.DOTALL | re.IGNORECASE)
    style_content = style_match.group(1) if style_match else ""

    # Synthesize clean skeleton HTML
    skeleton_html = f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{{{{TITLE}}}} - PHANToM Grid Vault Template</title>
<style>
{style_content.strip()}
</style>
</head>
<body>
<div class="slide-container">
  <div class="header">
    <div class="tag">{{{{CATEGORY_TAG}}}}</div>
    <h1 class="title">{{{{TITLE}}}}</h1>
    <p class="subtitle">{{{{SUBTITLE}}}}</p>
  </div>
  <div class="content-grid">
    {{{{SECTIONS_HTML}}}}
  </div>
  <div class="footer">
    <div>PHANToM GRID :: TEMPLATE VAULT (PG-MOD-31 / {template_id})</div>
    <div class="seal">{{{{GOVERNANCE_SEAL}}}}</div>
  </div>
</div>
</body>
</html>
"""
    dest_filename = f"{template_id}.html"
    dest_path = os.path.join(VAULT_DIR, dest_filename)
    os.makedirs(VAULT_DIR, exist_ok=True)
    with open(dest_path, "w", encoding="utf-8") as f:
        f.write(skeleton_html)

    # Update Registry
    registry = load_registry()
    templates = registry.get("saved_templates", [])

    templates = [t for t in templates if t.get("template_id") != template_id]
    templates.append({
        "template_id": template_id,
        "alias_keywords": alias_keywords,
        "default_pages": default_pages,
        "page_structure": page_structure or [f"P{i+1}: 核心架構與分鏡模組" for i in range(default_pages)],
        "file": dest_filename,
        "best_for": best_for,
        "aspect_ratio": "16:9",
        "palette": palette or {
            "bg": "var(--bg-base)",
            "surface": "var(--bg-surface)",
            "accent": "var(--accent-color, #FBBF24)"
        }
    })
    registry["saved_templates"] = templates
    save_registry(registry)

    return dest_path


def render_vault_template(
    template_query: str,
    title: str,
    subtitle: str,
    cards: List[Dict[str, str]],
    output_path: str,
    target_pages: Optional[int] = None,
    category_tag: str = "EXECUTIVE SUMMARY",
    governance_seal: str = "WORM-KEYWORD-PDF-20261112"
) -> Tuple[str, int]:
    """Renders a standalone 16:9 presentation HTML ready for viewing or PDF printing with page budget."""
    clean_query, detected_pages = parse_page_budget(template_query)
    tpl_meta = find_template(clean_query)
    if not tpl_meta:
        templates = list_templates()
        if not templates:
            raise ValueError(f"No templates found in vault matching query: {template_query}")
        tpl_meta = templates[0]

    effective_pages = target_pages or (detected_pages if detected_pages != 8 else tpl_meta.get("default_pages", 8))

    tpl_file = os.path.join(VAULT_DIR, tpl_meta["file"])
    with open(tpl_file, "r", encoding="utf-8") as f:
        raw_tpl = f.read()

    # Build sections HTML
    cards_html_parts = []
    for card in cards:
        metric = card.get("metric", "")
        label = card.get("label", "")
        desc = card.get("desc", "")
        cards_html_parts.append(f"""
    <div class="card">
      <div class="card-metric">{metric}</div>
      <div class="card-label">{label}</div>
      <div class="card-desc">{desc}</div>
    </div>""")

    sections_html = "\n".join(cards_html_parts)

    category_display = f"{category_tag} [{effective_pages}P DECK]"
    rendered = raw_tpl.replace("{{CATEGORY_TAG}}", category_display)
    rendered = rendered.replace("{{TITLE}}", title)
    rendered = rendered.replace("{{SUBTITLE}}", subtitle)
    rendered = rendered.replace("{{SECTIONS_HTML}}", sections_html)
    rendered = rendered.replace("{{GOVERNANCE_SEAL}}", governance_seal)

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(rendered)

    return output_path, effective_pages


def run_self_test() -> bool:
    print("[TEST] 1. Listing current templates in vault (v1.1.0 Page-Budget)...")
    tpls = list_templates()
    print(f"       Found {len(tpls)} templates registered.")
    for t in tpls:
        print(f"       - {t['template_id']} (Default: {t.get('default_pages', 8)}P | Aliases: {t['alias_keywords']}) -> {t['file']}")

    print("[TEST] 2. Testing render via natural language alias with page budget: '黑金高奢風 8 頁'...")
    test_out = os.path.join(MODULE_ROOT, "dist_diagrams", "test_vault_luxury_8p.html")
    sample_cards = [
        {"metric": "8 頁", "label": "Full Presentation Deck", "desc": "Standard commercial proposal structure."},
        {"metric": "0.00 MB", "label": "2-Pass ZDR Memory Purge", "desc": "Hardware-level DRAM encryption and DOD wipe sequence."},
        {"metric": "<= 1.85 us", "label": "Deterministic SRAM Latency", "desc": "Zero-copy kernel with 1.35x rigid damping."}
    ]
    rendered_path, pages = render_vault_template(
        template_query="黑金高奢風 8 頁",
        title="Smart Motor Controller Executive Deck",
        subtitle="16:9 Presentation PDF strictly governed by 85/10/5 visual restraint.",
        cards=sample_cards,
        output_path=test_out
    )
    assert os.path.exists(rendered_path), f"Rendered output not found at {rendered_path}"
    assert pages == 8, f"Expected 8 pages, got {pages}"
    print(f"       Rendered successfully ({pages}P) to: {rendered_path}")

    print("[TEST] 3. Testing page override: '黑金高奢風 5 頁' (Condensed Mode)...")
    test_out_5p = os.path.join(MODULE_ROOT, "dist_diagrams", "test_vault_luxury_5p.html")
    rendered_5p, pages_5p = render_vault_template(
        template_query="黑金高奢風 5 頁",
        title="Condensed Proposal Pitch",
        subtitle="Compressed 5-page rapid strike deck.",
        cards=sample_cards,
        output_path=test_out_5p
    )
    assert pages_5p == 5, f"Expected 5 pages, got {pages_5p}"
    print(f"       Page override confirmed: {pages_5p}P output at {rendered_5p}")

    print("[TEST] 4. Testing single-page billboard template: '4K看板風'...")
    test_out_1p = os.path.join(MODULE_ROOT, "dist_diagrams", "test_vault_billboard_1p.html")
    rendered_1p, pages_1p = render_vault_template(
        template_query="4K看板風",
        title="PHANToM Grid 4K Pro Billboard",
        subtitle="Full bleed single-page advertising banner.",
        cards=sample_cards,
        output_path=test_out_1p
    )
    assert pages_1p == 1, f"Expected 1 page, got {pages_1p}"
    print(f"       Single-page billboard confirmed: {pages_1p}P output at {rendered_1p}")

    print("[ALL PASS] Template Vault Extractor (v1.1.0 Page Budget Protocol) verified 100% operational.")
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="PHANToM Grid Template Vault Extractor (PG-MOD-31)")
    parser.add_argument("--list", action="store_true", help="List all saved templates in vault")
    parser.add_argument("--test", action="store_true", help="Run automated self-tests")
    parser.add_argument("--extract", type=str, help="Source HTML file path to extract")
    parser.add_argument("--id", type=str, help="Template ID for extracted template")
    parser.add_argument("--name", type=str, help="Comma-separated alias keywords")
    parser.add_argument("--pages", type=int, default=8, help="Default page count budget (e.g. 1, 8, 12)")
    parser.add_argument("--best_for", type=str, default="Commercial Deck", help="Best use case description")

    args = parser.parse_args()

    if args.list:
        tpls = list_templates()
        print(f"Saved Templates ({len(tpls)}):")
        for t in tpls:
            print(f"- {t['template_id']} | Default: {t.get('default_pages', 8)}P | Keywords: {', '.join(t['alias_keywords'])} | Best For: {t['best_for']}")
    elif args.test:
        run_self_test()
    elif args.extract and args.id:
        keywords = [k.strip() for k in (args.name or "").split(",") if k.strip()]
        out = extract_template(args.extract, args.id, keywords, args.best_for, default_pages=args.pages)
        print(f"Template extracted successfully ({args.pages}P): {out}")
    else:
        run_self_test()
