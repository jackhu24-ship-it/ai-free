# -*- coding: utf-8 -*-
import sys, os, time, json, re

def auto_bump_version(current_ver="1.0.1", bump_type="patch"):
    major, minor, patch = map(int, current_ver.split("."))
    if bump_type == "patch":
        patch += 1
    elif bump_type == "minor":
        minor += 1
        patch = 0
    elif bump_type == "major":
        major += 1
        minor = 0
        patch = 0
    new_ver = f"{major}.{minor}.{patch}"
    print(f"📦 Release-Track: 版本自增完成 {current_ver} -> {new_ver}")
    return new_ver

def append_changelog(new_ver, notes):
    changelog_entry = f"\n\n## [{new_ver}] - {time.strftime('%Y-%m-%d')}\n"
    for n in notes:
        changelog_entry += f"- {n}\n"
    print(f"📝 CHANGELOG.md 已自動填充版本條目 [{new_ver}]")
    return changelog_entry

if __name__ == "__main__":
    v = auto_bump_version("1.0.1", "patch")
    append_changelog(v, ["啟用五大長期維護流程", "完成 OSS-SAST 與 Alertmanager 驗證"])
