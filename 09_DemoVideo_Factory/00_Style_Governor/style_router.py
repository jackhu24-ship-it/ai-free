#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PHANToM GRID :: PG-MOD-STYLE-ROUTER
考題 → 風格 的自動決策器（可解釋、可稽核、可重現）

輸入：考題/賽事說明（純文字）+ 平台 + 片長（可選：標題）
輸出：style_spec.json（渲染器直接吃）+ 人類可讀排行與理由

用法：
  python style_router.py --brief "RTOS ..." --platform devpost --duration 60
  python style_router.py --brief-file brief.txt --title "QNX Hackathon"
  python style_router.py --batch briefs_samples.yaml --md-out REPORT.md --json-dir out
  python style_router.py --batch briefs_samples.yaml            # 只看總表
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
import unicodedata
from datetime import datetime
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("[FATAL] 需要 PyYAML：pip install pyyaml")

ROOT = Path(__file__).resolve().parent
DEFAULT_GENOME = ROOT / "style_genome.yaml"
TRAIT_KEYS = ("density", "energy", "trust", "formality", "brightness", "legibility")
TONE_KEYS = ("density", "energy", "brightness")


# ---------------------------------------------------------------------
# 顯示寬度工具（中文佔 2 格）
# ---------------------------------------------------------------------
def dw(s: str) -> int:
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)


def pad(s: str, n: int) -> str:
    return s + " " * max(0, n - dw(s))


def cut(s: str, n: int) -> str:
    if dw(s) <= n:
        return s
    out, w = "", 0
    for c in s:
        w += 2 if unicodedata.east_asian_width(c) in "WF" else 1
        if w > n - 1:
            return out + "…"
        out += c
    return out


def bar(v: float, width: int = 12) -> str:
    filled = int(round(max(0.0, min(1.0, v)) * width))
    return "█" * filled + "·" * (width - filled)


# ---------------------------------------------------------------------
# 關鍵字比對
# ---------------------------------------------------------------------
def en_hit(kw: str, text: str) -> bool:
    pat = r"(?<![a-z0-9])" + re.escape(kw.lower()) + r"(?![a-z0-9])"
    return re.search(pat, text) is not None


def is_cjk(s: str) -> bool:
    return any("\u4e00" <= c <= "\u9fff" for c in s)


def kw_hit(kw: str, text: str) -> bool:
    return (kw in text) if is_cjk(kw) else en_hit(kw, text)


def has_cjk(s: str) -> bool:
    return any("\u4e00" <= c <= "\u9fff" for c in s)


# ---------------------------------------------------------------------
# 基因庫載入 / 展開預設值
# ---------------------------------------------------------------------
def load_genome(path: Path) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        g = yaml.safe_load(f)
    defaults = g.get("defaults", {})
    for name, p in g["packs"].items():
        tr = dict(defaults)
        tr.update(p.get("traits", {}))
        p["traits"] = tr
        p["name"] = name
        p.setdefault("renderer_ready", False)
    for name, prof in g["platform_profiles"].items():
        prof["name"] = name
    g.setdefault("domains", {})
    g.setdefault("guards", [])
    g.setdefault("mixes", {})
    return g


# ---------------------------------------------------------------------
# 主評分
# ---------------------------------------------------------------------
def route(genome: dict, brief: str, title: str = "", platform: str = "generic",
          duration: float = 60.0, fps: int = 30, explain: bool = False) -> dict:
    packs = genome["packs"]
    profiles = genome["platform_profiles"]
    platform = (platform or "generic").lower()
    prof = profiles.get(platform) or profiles["generic"]
    if platform not in profiles:
        platform = "generic"

    text = f"{title}\n{brief}".lower()
    title_l = title.lower()

    # --- IDF：愈少 pack 共用的關鍵字愈有辨識力 ---
    df: dict[str, int] = {}
    for p in packs.values():
        for kw in set(p.get("keywords", []) + p.get("zh_keywords", [])):
            df[kw] = df.get(kw, 0) + 1
    n_packs = len(packs)

    def idf(kw: str) -> float:
        return math.log(1 + n_packs / (1 + df.get(kw, 0)))

    # --- 證據蒐集 ---
    evidence: dict[str, list] = {}
    raw: dict[str, float] = {}
    for name, p in packs.items():
        hits = []
        total = 0.0
        for kw in p.get("keywords", []) + p.get("zh_keywords", []):
            if kw_hit(kw, text):
                w = idf(kw)
                boosted = kw_hit(kw, title_l) if title_l else False
                if boosted:
                    w *= 1.5
                total += w
                hits.append({"kw": kw, "w": round(w, 3), "in_title": bool(boosted)})
        hits.sort(key=lambda x: -x["w"])
        evidence[name] = hits
        raw[name] = total

    max_raw = max(raw.values()) if any(raw.values()) else 0.0

    # --- 領域偵測 → 護欄 ---
    domains_hit = {}
    for dname, kws in genome["domains"].items():
        got = [kw for kw in kws if kw_hit(kw, text)]
        if got:
            domains_hit[dname] = got[:6]

    blocked: dict[str, str] = {}
    guard_log = []
    for g in genome["guards"]:
        if "forbid" not in g:
            continue
        fired = [d for d in g.get("if_domain", []) if d in domains_hit]
        if fired:
            guard_log.append({"id": g["id"], "domains": fired,
                              "forbid": g["forbid"], "reason": g["reason"]})
            for pk in g["forbid"]:
                blocked.setdefault(pk, g["id"])

    # --- 五維評分 ---
    ideal = prof.get("ideal", {})
    W = prof.get("weights", {})
    rows = []
    for name, p in packs.items():
        tr = p["traits"]
        fit = (raw[name] / max_raw) if max_raw > 0 else 0.0

        pref = prof.get("prefer", [])
        if name in pref:
            idx = pref.index(name)
            judge = max(0.35, 1.0 - 0.15 * idx)
        else:
            judge = 0.35

        if ideal:
            tone = 1.0 - sum(abs(tr[k] - ideal.get(k, tr[k])) for k in TONE_KEYS) / len(TONE_KEYS)
            formality = 1.0 - abs(tr["formality"] - ideal.get("formality", tr["formality"]))
        else:
            tone = formality = 0.6
        legibility = 1.0 - abs(tr["legibility"] - ideal.get("legibility", tr["legibility"]))

        parts = {
            "fit": round(max(0.0, fit), 3),
            "judge": round(max(0.0, judge), 3),
            "tone": round(max(0.0, tone), 3),
            "formality": round(max(0.0, formality), 3),
            "legibility": round(max(0.0, legibility), 3),
        }
        score = sum(W.get(k, 0.0) * v for k, v in parts.items())
        is_blocked = name in blocked
        rows.append({
            "pack": name,
            "label": p["label"],
            "renderer": p["renderer"],
            "renderer_ready": bool(p["renderer_ready"]),
            "score": 0.0 if is_blocked else round(score, 4),
            "raw_score": round(score, 4),
            "parts": parts,
            "evidence": evidence[name][:8],
            "hit_count": len(evidence[name]),
            "blocked_by": blocked.get(name),
        })

    rows.sort(key=lambda r: (-r["score"], -r["raw_score"]))
    for i, r in enumerate(rows, 1):
        r["rank"] = i

    chosen = rows[0]
    warnings = []

    # --- 護欄後的保險：若首選被禁，取第一個未封鎖者 ---
    if chosen["blocked_by"] or chosen["score"] == 0.0 and all(r["blocked_by"] for r in rows):
        safe = next((r for r in rows if not r["blocked_by"]), None)
        if safe:
            chosen = safe

    if not chosen["renderer_ready"]:
        warnings.append(
            f"renderer '{chosen['renderer']}' 尚未實作；視覺契約仍完整產出，"
            f"可先用 s1_hud/s2_keynote 近似，或依 spec 補實作（新增 pack 不必改路由）"
        )
    if has_cjk(brief):
        warnings.append("考題含中文：國際賽交付版務必轉全英文，CJK 必須 = 0")
    if chosen["pack"] == "cyber_neon" and duration > 90:
        warnings.append("cyber_neon 建議 <= 30% 片長；長片請降為 body 段使用")
    if max_raw == 0:
        warnings.append("考題無任何關鍵字命中：本次完全由平台評審畫像決定，建議補 3~5 句具體描述")

    # --- 編排（mix） ---
    mix_name = packs[chosen["pack"]].get("mix", "default")
    if mix_name not in genome["mixes"]:
        mix_name = "default"
    template = genome["mixes"][mix_name]

    def resolve(expr: str) -> str:
        m = re.match(r"^\{(\w+)(?:\|(\w+))?\}$", expr or "")
        if not m:
            return expr
        slot, fallback = m.group(1), m.group(2)
        if slot == "top":
            return rows[0]["pack"]
        if slot == "second":
            for r in rows[1:]:
                if not r["blocked_by"]:
                    return r["pack"]
            return fallback or rows[0]["pack"]
        return fallback or rows[0]["pack"]

    slots = []
    total_share = sum(float(s.get("share", 0)) for s in template) or 1.0
    for s in template:
        pk = resolve(s.get("style", ""))
        share = float(s.get("share", 0)) / total_share
        secs = round(share * duration, 2)
        slots.append({
            "slot": s.get("slot"),
            "job": s.get("job", ""),
            "pack": pk,
            "label": packs[pk]["label"],
            "renderer": packs[pk]["renderer"],
            "renderer_ready": bool(packs[pk]["renderer_ready"]),
            "share": round(share, 3),
            "seconds": secs,
            "frames": int(round(secs * fps)),
        })

    ch = packs[chosen["pack"]]
    spec = {
        "schema": genome["meta"].get("contract", "pg.style_spec/1.0"),
        "genome_version": genome["meta"].get("version"),
        "generated_at": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
        "input": {
            "title": title,
            "brief_chars": len(brief),
            "brief_excerpt": brief.strip().replace("\n", " ")[:220],
            "platform": platform,
            "platform_label": prof["label"],
            "duration_s": duration,
            "fps": fps,
        },
        "detected": {
            "domains": domains_hit,
            "top_evidence": {chosen["pack"]: [e["kw"] for e in evidence[chosen["pack"]][:8]]},
        },
        "ranking": rows,
        "chosen": {
            "pack": chosen["pack"],
            "label": ch["label"],
            "score": chosen["score"],
            "renderer": ch["renderer"],
            "renderer_ready": bool(ch["renderer_ready"]),
            "palette": ch["palette"],
            "type": ch["type"],
            "motion": ch["motion"],
            "narration": ch["narration"],
            "bed": ch["bed"],
            "best_for": ch["best_for"],
            "risk": ch["risk"],
            "traits": ch["traits"],
        },
        "storyboard": {
            "mix": mix_name,
            "slots": slots,
            "total_seconds": round(sum(s["seconds"] for s in slots), 2),
            "total_frames": sum(s["frames"] for s in slots),
        },
        "guards": {
            "triggered": guard_log,
            "blocked_packs": blocked,
            "rules": [g["rule"] for g in genome["guards"] if "rule" in g],
        },
        "warnings": warnings,
    }
    return spec


# ---------------------------------------------------------------------
# 輸出
# ---------------------------------------------------------------------
def spec_to_text(spec: dict, top: int = 3) -> str:
    c = spec["chosen"]
    lines = []
    head = spec["input"]["title"] or "(未命名考題)"
    lines.append("=" * 78)
    lines.append(f"考題：{head}")
    lines.append(f"平台：{spec['input']['platform_label']}　片長：{spec['input']['duration_s']}s"
                 f"　字數：{spec['input']['brief_chars']}")
    if spec["detected"]["domains"]:
        doms = "、".join(f"{k}({len(v)})" for k, v in spec["detected"]["domains"].items())
        lines.append(f"偵測領域：{doms}")
    lines.append("-" * 78)
    lines.append(f"{pad('排名', 6)}{pad('風格', 22)}{pad('總分', 10)}{pad('契合', 8)}{pad('評審', 8)}"
                 f"{pad('氣質', 8)}{pad('可讀', 8)}狀態")
    for r in spec["ranking"][:top]:
        st = f"禁（{r['blocked_by']}）" if r["blocked_by"] else ("✓" if r["pack"] == c["pack"] else "")
        pt = r["parts"]
        lines.append(
            pad(str(r["rank"]), 6)
            + pad(cut(r["label"], 20), 22)
            + pad(f"{r_score(r):.3f}", 10)
            + pad(f"{pt['fit']:.2f}", 8)
            + pad(f"{pt['judge']:.2f}", 8)
            + pad(f"{pt['tone']:.2f}", 8)
            + pad(f"{pt['legibility']:.2f}", 8)
            + st
        )
    lines.append("-" * 78)
    ev = [e["kw"] for e in spec["ranking"][0]["evidence"][:8]]
    if ev:
        lines.append(f"判定證據（{c['pack']}）：" + "、".join(ev))
    lines.append(f"編排：{spec['storyboard']['mix']}　"
                 + " → ".join(f"{s['slot']}:{s['pack']}({s['seconds']}s)" for s in spec["storyboard"]["slots"]))
    lines.append(f"旁白：{c['narration']['voice']}｜{c['narration']['tone']}")
    for w in spec["warnings"]:
        lines.append(f"⚠ {w}")
    lines.append("=" * 78)
    return "\n".join(lines)


def r_score(r: dict) -> float:
    return r["score"] if r["score"] else r["raw_score"]


def summary_row(spec: dict) -> list:
    rk = spec["ranking"]
    c = spec["chosen"]
    return [
        spec["input"]["title"] or "(未命名)",
        spec["input"]["platform"],
        f"{rk[0]['pack']} {rk[0]['score']:.3f}",
        f"{rk[1]['pack']} {rk[1]['score']:.3f}" if len(rk) > 1 else "-",
        f"{rk[2]['pack']} {rk[2]['score']:.3f}" if len(rk) > 2 else "-",
        f"{c['renderer']}{'' if c['renderer_ready'] else '*' }",
    ]


def print_summary(specs: list) -> None:
    heads = ["考題", "平台", "第1名（分）", "第2名（分）", "第3名（分）", "渲染器"]
    widths = [30, 10, 24, 24, 24, 14]
    print("".join(pad(h, w) for h, w in zip(heads, widths)))
    print("─" * sum(widths))
    for s in specs:
        print("".join(pad(cut(v, w - 1), w) for v, w in zip(summary_row(s), widths)))
    print("\n* = renderer 尚未實作（視覺契約已產出）")


def spec_to_md(spec: dict, top: int = 3) -> str:
    c = spec["chosen"]
    t = spec["input"]["title"] or "(未命名考題)"
    L = [f"### {t}", ""]
    L.append(f"- 平台：`{spec['input']['platform']}`（{spec['input']['platform_label']}）"
             f"｜片長 {spec['input']['duration_s']}s｜考題 {spec['input']['brief_chars']} 字")
    if spec["detected"]["domains"]:
        L.append("- 偵測領域：" + "、".join(f"`{k}`" for k in spec["detected"]["domains"]))
    L.append("")
    L.append("| # | 風格 | 總分 | 契合 | 評審 | 氣質 | 可讀 | 判定 |")
    L.append("| :--: | :-- | --: | --: | --: | --: | --: | :-- |")
    for r in spec["ranking"][:top]:
        st = f"🚫 禁（{r['blocked_by']}）" if r["blocked_by"] else ("✅ 選定" if r["pack"] == c["pack"] else "")
        L.append(f"| {r['rank']} | `{r['pack']}` {r['label']} | {r_score(r):.3f} | "
                 f"{r['parts']['fit']:.2f} | {r['parts']['judge']:.2f} | {r['parts']['tone']:.2f} | "
                 f"{r['parts']['legibility']:.2f} | {st} |")
    ev = [e["kw"] for e in spec["ranking"][0]["evidence"][:8]]
    if ev:
        L.append("")
        L.append("> 判定證據：" + "、".join(f"`{k}`" for k in ev))
    L.append("")
    L.append(f"**編排（{spec['storyboard']['mix']}）**：" +
             " → ".join(f"{s['slot']} `{s['pack']}` {s['seconds']}s" for s in spec["storyboard"]["slots"]))
    L.append("")
    L.append(f"**旁白契約**：`{c['narration']['voice']}`　{c['narration']['tone']}")
    L.append("")
    for w in spec["warnings"]:
        L.append(f"> ⚠️ {w}")
    L.append("")
    return "\n".join(L)


# ---------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="PHANToM Grid 考題→風格 自動路由")
    ap.add_argument("--genome", default=str(DEFAULT_GENOME))
    ap.add_argument("--brief", default="")
    ap.add_argument("--brief-file")
    ap.add_argument("--batch", help="YAML：briefs 清單（id/name/platform/duration/brief）")
    ap.add_argument("--title", default="")
    ap.add_argument("--platform", default="generic")
    ap.add_argument("--duration", type=float, default=60.0)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--top", type=int, default=3)
    ap.add_argument("--json-out")
    ap.add_argument("--json-dir")
    ap.add_argument("--md-out")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args(argv)

    genome = load_genome(Path(a.genome))
    specs = []

    if a.batch:
        with open(a.batch, "r", encoding="utf-8") as f:
            doc = yaml.safe_load(f)
        for item in doc.get("briefs", []):
            spec = route(genome, item.get("brief", ""), item.get("name", ""),
                         item.get("platform", "generic"), float(item.get("duration", 60)),
                         a.fps)
            spec["id"] = str(item.get("id", ""))
            specs.append(spec)
        if not a.quiet:
            print_summary(specs)
            print()
            for s in specs:
                print(spec_to_text(s, a.top))
    else:
        brief = a.brief
        if a.brief_file:
            brief = Path(a.brief_file).read_text(encoding="utf-8")
        if not brief.strip():
            ap.error("需要 --brief / --brief-file / --batch 其中一個")
        spec = route(genome, brief, a.title, a.platform, a.duration, a.fps)
        specs.append(spec)
        if not a.quiet:
            print(spec_to_text(spec, a.top))

    if a.json_out:
        Path(a.json_out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.json_out).write_text(json.dumps(specs[0], ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[OK] spec → {a.json_out}")
    if a.json_dir:
        d = Path(a.json_dir)
        d.mkdir(parents=True, exist_ok=True)
        for s in specs:
            fn = d / f"style_spec_{s.get('id') or s['input']['platform']}.json"
            fn.write_text(json.dumps(s, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[OK] {len(specs)} 份 spec → {d}")
    if a.md_out:
        md = [f"# 考題 → 風格 自動路由報告", "",
              f"> 產生時間：{datetime.now():%Y-%m-%d %H:%M}　"
              f"｜基因庫 `style_genome.yaml` v{genome['meta'].get('version')}　"
              f"｜共 {len(specs)} 題", "",
              "評分＝契合×0.40 ＋ 評審×0.25 ＋ 氣質×0.15 ＋ 正式度×0.10 ＋ 可讀×0.10（權重隨平台調整）", ""]
        for s in specs:
            md.append(spec_to_md(s, a.top))
            md.append("---")
            md.append("")
        Path(a.md_out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.md_out).write_text("\n".join(md), encoding="utf-8")
        print(f"[OK] 報告 → {a.md_out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
