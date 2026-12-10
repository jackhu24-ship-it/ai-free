import urllib.request
import re
import json
import xml.etree.ElementTree as ET
from pathlib import Path

def analyze_all_pages():
    content_data = json.load(open('scratch/vp_content_full.json', encoding='utf-8'))
    pages = content_data.get('pages', [])
    base_url = 'https://slsjdwexon.cn-02.visual-paradigm.com/rest/diagrams/assets/'
    
    inventory = []
    
    print(f"Total pages to reverse engineer: {len(pages)}")
    for idx, page in enumerate(pages):
        page_name = page.get('name', f'Page-{idx+1}')
        page_w = page.get('width', 1100)
        page_h = page.get('height', 850)
        svg_id = page.get('assetSvgIdref')
        
        svg_url = f"{base_url}{svg_id}"
        req = urllib.request.Request(svg_url, headers={'User-Agent': 'Mozilla/5.0'})
        try:
            svg_content = urllib.request.urlopen(req).read().decode('utf-8', errors='replace')
        except Exception as e:
            print(f"Error fetching page {idx+1}: {e}")
            continue
            
        # Parse XML or Regex
        image_tags = re.findall(r'<image\b([^>]*)>', svg_content)
        
        page_photos = []
        page_svg_decorations = []
        
        for tag_attrs in image_tags:
            # extract x, y, width, height, xlink:href or href
            x_m = re.search(r'\bx="([^"]+)"', tag_attrs)
            y_m = re.search(r'\by="([^"]+)"', tag_attrs)
            w_m = re.search(r'\bwidth="([^"]+)"', tag_attrs)
            h_m = re.search(r'\bheight="([^"]+)"', tag_attrs)
            href_m = re.search(r'(?:xlink:href|href)="([^"]+)"', tag_attrs)
            clip_m = re.search(r'clip-path="([^"]+)"', tag_attrs)
            cell_m = re.search(r'cell-id="([^"]+)"', tag_attrs)
            
            x = float(x_m.group(1)) if x_m else 0.0
            y = float(y_m.group(1)) if y_m else 0.0
            w = float(w_m.group(1)) if w_m else 0.0
            h = float(h_m.group(1)) if h_m else 0.0
            href = href_m.group(1) if href_m else ""
            clip = clip_m.group(1) if clip_m else None
            cell_id = cell_m.group(1) if cell_m else None
            
            if href.startswith("data:image/svg"):
                page_svg_decorations.append({
                    "cell_id": cell_id,
                    "x": x, "y": y, "width": w, "height": h,
                    "type": "svg_vector_decoration"
                })
            elif "asset.visual-paradigm.com" in href or href.endswith(('.jpg', '.jpeg', '.png', '.webp')):
                aspect_ratio = round(w / h, 3) if h > 0 else 0
                orientation = "Landscape" if aspect_ratio > 1.1 else ("Portrait" if aspect_ratio < 0.9 else "Square")
                page_photos.append({
                    "cell_id": cell_id,
                    "x": x, "y": y, "width": w, "height": h,
                    "aspect_ratio": aspect_ratio,
                    "orientation": orientation,
                    "clip_path": clip,
                    "source_url": href,
                    "format": "JPEG/Web Photo Slot"
                })
        
        inventory.append({
            "page_index": idx + 1,
            "page_name": page_name,
            "canvas_dimensions": {"width": page_w, "height": page_h, "aspect_ratio": round(page_w/page_h, 3)},
            "photo_slots_count": len(page_photos),
            "svg_decorations_count": len(page_svg_decorations),
            "photo_slots": page_photos
        })
        print(f"  [Reverse Engine] Page {idx+1:02d}: {len(page_photos)} photo slots, {len(page_svg_decorations)} vector decorations.")
        
    out_file = Path("scratch/vp_complete_photo_reverse_inventory.json")
    out_file.write_text(json.dumps(inventory, indent=2, ensure_ascii=False), encoding='utf-8')
    print(f"\nInventory saved to {out_file}")

if __name__ == "__main__":
    analyze_all_pages()
