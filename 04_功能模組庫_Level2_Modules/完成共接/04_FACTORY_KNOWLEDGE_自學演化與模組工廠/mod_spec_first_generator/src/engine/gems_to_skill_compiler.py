"""Gems-to-SKILL.md Compiler, Second-Brain CLI Prober & GitHub Pages Cockpit Scaffolder (v2.0.0).

Deep-water engineering absorbed & upgraded from:
  - claude-code-lazy-packs (notebooklm-mcp-cli `nlm` + Obsidian 3-tier vault + GitHub)
  - math-cockpit (least-privilege OIDC GitHub Pages `deploy.yml` + self-contained HTML cockpit)
  - Agent Skill Guide (Gems -> portable cross-agent SKILL.md)
"""
from __future__ import annotations

import hashlib
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Sequence

MAX_GH_FILE_MB = 100.0
MAX_GH_REPO_MB = 1024.0

SECRET_PATTERNS = (
    ("OPENAI_KEY", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
    ("GROQ_KEY", re.compile(r"\bgsk_[A-Za-z0-9]{20,}\b")),
    ("GOOGLE_API_KEY", re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b")),
    ("GITHUB_PAT", re.compile(r"\bghp_[A-Za-z0-9]{30,}\b")),
)


def probe_second_brain_tools() -> Dict[str, Any]:
    """Strictly read-only probe of NotebookLM (`nlm`) and GitHub (`gh`) local CLIs."""
    out: Dict[str, Any] = {}
    for tool in ("nlm", "gh"):
        path = shutil.which(tool)
        ver = None
        if path:
            try:
                r = subprocess.run([path, "--version"], capture_output=True, text=True, timeout=8)
                ver = (r.stdout or r.stderr).strip().splitlines()[0] if (r.stdout or r.stderr).strip() else None
            except Exception:
                ver = None
        out[tool] = {"installed": bool(path), "path": path, "version": ver}
    return out


def compile_gem_to_skill_md(
    slug: str,
    description: str,
    raw_gem_prompt: str,
    triggers: Sequence[str] = (),
    capabilities: Sequence[str] = (),
    acceptance_checks: Sequence[str] = (),
) -> Dict[str, Any]:
    """Convert a legacy Gemini Gem / system prompt into a portable PHANToM SKILL.md."""
    clean_slug = re.sub(r"[^a-z0-9_-]+", "-", slug.strip().lower()).strip("-")
    if not clean_slug:
        raise ValueError("slug must contain alphanumeric characters")

    trig_lines = "\n".join(f"- {t}" for t in triggers) or "- Explicit user invocation"
    cap_lines = "\n".join(f"- {c}" for c in capabilities) or "- Standard local file & verification tools"
    chk_lines = "\n".join(f"- [ ] {a}" for a in acceptance_checks) or "- [ ] Unit closure tests PASS & ZDR 0.00 MB"

    skill_md = (
        f"---\n"
        f"name: {clean_slug}\n"
        f"description: {description.strip()}\n"
        f"---\n\n"
        f"# {clean_slug}\n\n"
        f"## 1. Trigger Conditions\n{trig_lines}\n\n"
        f"## 2. Core Instructions (Upgraded from Gem)\n"
        f"{raw_gem_prompt.strip()}\n\n"
        f"## 3. Agent Capability Add-Ons\n{cap_lines}\n\n"
        f"## 4. Sovereign Guardrails & Acceptance\n"
        f"- 50GB VRAM E-STOP fuse & 3-Pass ZDR (0.00 MB residual)\n"
        f"- Single-Writer SSOT: never overwrite Mother G handoff without verification\n"
        f"{chk_lines}\n"
    )
    sha = hashlib.sha256(skill_md.encode("utf-8")).hexdigest()
    return {"slug": clean_slug, "skill_md": skill_md, "sha256": sha}


def generate_github_pages_deploy_workflow(branch: str = "main", publish_dir: str = ".") -> str:
    """Emit least-privilege OIDC GitHub Pages deployment workflow (from math-cockpit)."""
    return (
        "name: Deploy to GitHub Pages\n\n"
        f"on:\n  push:\n    branches: [{branch}]\n\n"
        "permissions:\n  contents: read\n  pages: write\n  id-token: write\n\n"
        "concurrency:\n  group: pages\n  cancel-in-progress: false\n\n"
        "jobs:\n  deploy:\n    environment:\n      name: github-pages\n"
        "      url: ${{ steps.deployment.outputs.page_url }}\n"
        "    runs-on: ubuntu-latest\n    steps:\n"
        "      - uses: actions/checkout@v4\n"
        "      - uses: actions/configure-pages@v5\n"
        "      - uses: actions/upload-pages-artifact@v3\n"
        f"        with:\n          path: '{publish_dir}'\n"
        "      - id: deployment\n        uses: actions/deploy-pages@v4\n"
    )


def audit_github_pages_cockpit(
    files: Sequence[Dict[str, Any]],
) -> Dict[str, Any]:
    """Pre-flight audit for a static GitHub Pages cockpit: size caps + secret leak scan."""
    oversized: List[str] = []
    secret_hits: List[Dict[str, str]] = []
    total_mb = 0.0

    for item in files:
        fpath = str(item.get("path", "unknown"))
        sz = float(item.get("size_mb", 0.0))
        total_mb += sz
        if sz > MAX_GH_FILE_MB:
            oversized.append(fpath)
        text = item.get("text")
        if isinstance(text, str) and text:
            for kind, rx in SECRET_PATTERNS:
                if rx.search(text):
                    secret_hits.append({"path": fpath, "secret_type": kind})

    repo_ok = total_mb <= MAX_GH_REPO_MB
    passed = (not oversized) and repo_ok and (not secret_hits)
    return {
        "passed": passed,
        "total_mb": round(total_mb, 3),
        "repo_size_ok": repo_ok,
        "oversized_files": oversized,
        "secret_hits": secret_hits,
    }


def scaffold_static_cockpit(
    title: str,
    sections: Sequence[Dict[str, str]],
    out_dir: Path | str,
    branch: str = "main",
) -> Dict[str, Any]:
    """Generate a self-contained static HTML cockpit + OIDC deploy.yml and run pre-flight audit."""
    root = Path(out_dir)
    wf_dir = root / ".github" / "workflows"
    wf_dir.mkdir(parents=True, exist_ok=True)

    cards_html = "\n".join(
        f'    <section class="card"><h2>{s.get("heading", "Section")}</h2><p>{s.get("body", "")}</p></section>'
        for s in sections
    )
    index_html = (
        "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\" />\n"
        f"<title>{title}</title>\n"
        "<style>body{margin:0;background:#0C0C0E;color:#F2F0EA;font-family:system-ui,sans-serif;padding:32px;}"
        "h1{color:#FF7A1A;margin-top:0;}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:16px;}"
        ".card{background:#18181B;border:1px solid #27272A;border-radius:10px;padding:18px;}</style>\n"
        f"</head>\n<body>\n  <h1>{title}</h1>\n  <div class=\"grid\">\n{cards_html}\n  </div>\n</body>\n</html>\n"
    )
    deploy_yml = generate_github_pages_deploy_workflow(branch=branch, publish_dir=".")

    idx_path = root / "index.html"
    wf_path = wf_dir / "deploy.yml"
    idx_path.write_text(index_html, encoding="utf-8")
    wf_path.write_text(deploy_yml, encoding="utf-8")

    audit = audit_github_pages_cockpit([
        {"path": "index.html", "size_mb": idx_path.stat().st_size / (1024 * 1024), "text": index_html},
        {"path": ".github/workflows/deploy.yml", "size_mb": wf_path.stat().st_size / (1024 * 1024), "text": deploy_yml},
    ])
    return {
        "index_html": str(idx_path),
        "deploy_yml": str(wf_path),
        "preflight_audit": audit,
    }
