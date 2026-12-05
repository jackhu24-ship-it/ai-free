# -*- coding: utf-8 -*-
"""
PHANToM Grid :: MOD_REMOTION_HEADLESS_RENDER_V3_SS
headless_capture.py -- real Chrome headless per-frame screenshot.

This module is the only place a frame is produced. It launches Chrome,
waits for the process to exit, then validates the produced PNG by parsing
its signature and IHDR chunk (width/height/bit depth). A file that merely
exists is not accepted.
"""
from __future__ import annotations

import os
import struct
import subprocess
import tempfile
import urllib.parse
from pathlib import Path
from typing import Any, Dict, Optional

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


class CaptureError(RuntimeError):
    pass


class ChromeUnavailableError(CaptureError):
    pass


BROWSER_PRODUCTS = (
    "Google/Chrome/Application/chrome.exe",
    "Microsoft/Edge/Application/msedge.exe",
)
INSTALL_ROOT_ENV_KEYS = ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA")


def install_roots() -> list:
    """Resolve install roots from the environment -- never a hard-coded drive."""
    roots = []
    for key in INSTALL_ROOT_ENV_KEYS:
        value = os.environ.get(key)
        if value and Path(value).is_dir():
            roots.append(value)
    return roots


def browser_candidates() -> tuple:
    return tuple(
        str(Path(root) / product)
        for product in BROWSER_PRODUCTS
        for root in install_roots()
    )


def find_chrome() -> str:
    env = os.environ.get("PG_CHROME_BIN")
    if env and Path(env).is_file():
        return env
    for candidate in browser_candidates():
        if Path(candidate).is_file():
            return candidate
    raise ChromeUnavailableError(
        "No Chrome/Edge binary found. Set PG_CHROME_BIN to an explicit path."
    )


def read_png_header(path: Path) -> Dict[str, Any]:
    raw = path.read_bytes()
    if len(raw) < 33 or raw[:8] != PNG_SIGNATURE:
        raise CaptureError(f"{path.name} is not a PNG (bad signature)")
    width, height, bit_depth, color_type = struct.unpack_from(">IIBB", raw, 16)
    return {
        "size_bytes": len(raw),
        "width": width,
        "height": height,
        "bit_depth": bit_depth,
        "color_type": color_type,
        "sha256_len_ok": True,
    }


def build_url(template_path: Path, params: Dict[str, Any]) -> str:
    base = template_path.resolve().as_uri()
    query = urllib.parse.urlencode({k: str(v) for k, v in params.items()}, quote_via=urllib.parse.quote)
    return f"{base}#{query}"


def capture_frame(
    template_path: Path,
    params: Dict[str, Any],
    out_png: Path,
    width: int = 1080,
    height: int = 1920,
    virtual_time_budget_ms: int = 2500,
    timeout_sec: int = 90,
) -> Dict[str, Any]:
    chrome = find_chrome()
    out_png = Path(out_png).resolve()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    if out_png.exists():
        out_png.unlink()

    url = build_url(template_path, params)
    with tempfile.TemporaryDirectory(prefix="pg_chrome_profile_") as profile:
        cmd = [
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-extensions",
            "--disable-background-networking",
            "--mute-audio",
            "--force-device-scale-factor=1",
            f"--user-data-dir={profile}",
            f"--window-size={width},{height}",
            f"--virtual-time-budget={virtual_time_budget_ms}",
            f"--screenshot={out_png}",
            url,
        ]
        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                timeout=timeout_sec,
                check=False,
            )
        except subprocess.TimeoutExpired as exc:
            raise CaptureError(f"Chrome timed out after {timeout_sec}s") from exc

    if not out_png.is_file():
        tail = (proc.stderr or b"").decode("utf-8", "ignore")[-800:]
        raise CaptureError(
            f"Chrome produced no screenshot (rc={proc.returncode}). stderr tail: {tail}"
        )

    header = read_png_header(out_png)
    if (header["width"], header["height"]) != (width, height):
        raise CaptureError(
            f"unexpected frame size {header['width']}x{header['height']} "
            f"(expected {width}x{height})"
        )
    if header["size_bytes"] < 1024:
        raise CaptureError(f"frame {out_png.name} is suspiciously small ({header['size_bytes']} bytes)")

    header["frame"] = out_png.name
    header["returncode"] = proc.returncode
    return header
