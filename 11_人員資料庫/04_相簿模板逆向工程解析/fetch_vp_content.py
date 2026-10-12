import urllib.request
import json
from pathlib import Path

url = 'https://slsjdwexon.cn-02.visual-paradigm.com/rest/diagrams/assets/fd754228-5754-48d8-8ca5-92dc77f76102'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
res = urllib.request.urlopen(req)
data = json.loads(res.read().decode('utf-8'))

out_path = Path("scratch/vp_content_full.json")
out_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding='utf-8')
print("Saved full content schema to scratch/vp_content_full.json!")
pages = data.get('pages', [])
print("Total pages:", len(pages))
for i, p in enumerate(pages):
    print(f"Page {i+1}: name={p.get('name')}, width={p.get('width')}, height={p.get('height')}, svgId={p.get('assetSvgIdref')}, type={p.get('type')}")
