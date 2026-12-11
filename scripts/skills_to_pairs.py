# -*- coding: utf-8 -*-
"""技能蒸餾器 2026-12-11: SKILL.md -> (context, rejected, chosen) pairs -> 訓練池

- 走真介面 DistilledTrainingPool.append_pair()（內建零 PII ASCII 脫敏）
- 冪等：context 已存在則跳過
- domain 映射: autocad* -> autocad_harness_inspector
                hackathon/submit/deck -> hackathon_deck_provost
                qnx -> qnx_rust_kernel_debugger
                else -> global_skills
用法:  python skills_to_pairs.py --limit 5     (試跑)
       python skills_to_pairs.py --all        (全量)
"""
import importlib.util
import io
import re
import sys
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

G = Path(r"G:\我的雲端硬碟\260803_opencode")
MOD = G / "04_功能模組庫_Level2_Modules" / "完成共接" / "04_FACTORY_KNOWLEDGE_自學演化與模組工廠" / "mod_sovereign_apex_learner"
ENGINE = MOD / "src" / "engine" / "memory_to_weights_pipeline.py"
VAULT = MOD / "assets" / "weights_vault"
SKILLS = G / ".agents" / "skills"

# --- English-summary enrichment (2026-12-11 pass): matrix summaries are full
# English sentences; append them when the skill slug is registered there. ---
MATRIX_SUMMARY = {}
try:
    import yaml as _yaml

    _mx = _yaml.safe_load(
        (G / "config" / "comprehensive_module_matrix.yaml").read_text(encoding="utf-8")
    )
    for _m in (_mx or {}).get("modules") or []:
        if _m.get("skill") and _m.get("summary"):
            MATRIX_SUMMARY[_m["skill"]] = _m["summary"]
except Exception:
    MATRIX_SUMMARY = {}

spec = importlib.util.spec_from_file_location("mtw", ENGINE)
mtw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mtw)
pool = mtw.DistilledTrainingPool(vault_dir=VAULT)
existing = {row.get("prompt") for row in pool.load_pairs()}


def ascii_only(s: str) -> str:
    return "".join(ch for ch in s if 32 <= ord(ch) <= 126).strip()


def domain_for(slug: str) -> str:
    s = slug.lower()
    if "autocad" in s or "cad" in s:
        return "autocad_harness_inspector"
    if "hackathon" in s or "submit" in s or "deck" in s:
        return "hackathon_deck_provost"
    if "qnx" in s:
        return "qnx_rust_kernel_debugger"
    return "global_skills"


def build_pair(skill_md: Path):
    slug = skill_md.parent.name
    text = skill_md.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    desc = ""
    for l in lines[:10]:
        m = re.match(r"^description:\s*(.+)$", l)
        if m:
            desc = m.group(1).strip().strip('"').strip("'")
            break
    desc_a = re.sub(r"\s+", " ", ascii_only(desc)).strip()
    if len(desc_a) > 300:  # word-boundary trim (was hard [:140] mid-word cut)
        desc_a = desc_a[:300].rsplit(" ", 1)[0]
    _summ = re.sub(r"\s+", " ", ascii_only(MATRIX_SUMMARY.get(slug, ""))).strip()
    if _summ and _summ[:60] not in desc_a:
        desc_a = (desc_a + " Module summary: " + _summ)[:420].rsplit(" ", 1)[0]
    heads = []
    for l in lines:
        if l.startswith("#"):
            h = ascii_only(l.strip("# ").strip())[:60]
            if h and h not in heads:
                heads.append(h)
    cmds = []
    in_fence = False
    for l in lines:
        if l.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            c = ascii_only(l)[:80]
            if c and c not in cmds:
                cmds.append(c)
        if len(cmds) >= 3:
            break
    ctx = f"Task matches global skill {slug}: {desc_a}" if desc_a else \
          f"Task matches global skill {slug}"
    if heads:  # English section titles enrich the context (2026-12-11 pass)
        ctx += "; Sections: " + " | ".join(heads[:3])
    rejected = ("Improvise without loading the skill, skip its documented safety "
                "checks, or invent paths and secrets")
    chosen = f"Load .agents/skills/{slug}/SKILL.md and follow its procedure"
    if heads:
        chosen += "; sections: " + " | ".join(heads[:5])
    if cmds:
        chosen += "; key commands: " + " ; ".join(cmds[:3])
    return domain_for(slug), ctx, rejected, chosen


arg = sys.argv[1] if len(sys.argv) > 1 else "--limit"
limit = None if arg == "--all" else int(sys.argv[2]) if len(sys.argv) > 2 else 5

skills = sorted([d for d in SKILLS.iterdir() if d.is_dir() and (d / "SKILL.md").exists()])
print(f"[scan] {len(skills)} skills with SKILL.md")

added = skipped = 0
shown = 0
for d in skills:
    if limit is not None and added >= limit:
        break
    domain, ctx, rejected, chosen = build_pair(d / "SKILL.md")
    if ctx in existing:
        skipped += 1
        continue
    entry = pool.append_pair(domain=domain, prompt_context=ctx,
                             rejected_pitfall=rejected, chosen_solution=chosen)
    existing.add(entry["prompt"])
    added += 1
    if shown < 8:
        shown += 1
        print(f"\n[{d.name}] domain={domain}")
        print(f"  context : {entry['prompt']}")
        print(f"  rejected: {entry['rejected']}")
        print(f"  chosen  : {entry['chosen'][:220]}")

rows = pool.load_pairs()
print(f"\n[append] added={added} skipped(dup)={skipped} | pool total={len(rows)}")
assert all(r.get("pii_retained") is False for r in rows)
print("[ZDR] pii_retained=False all rows | 0.00 MB residual")
