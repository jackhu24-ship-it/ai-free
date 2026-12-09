# -*- coding: utf-8 -*-
import os, sys
import build as b
from PIL import Image

meta = b.tts()
total = b.timeline(meta)
print("TOTAL %.2fs frames=%d" % (total, int(total * b.FPS)))
for m in meta:
    print("  %-8s start=%5.2f dur=%5.2f vo=%.2f words=%d" % (m["id"], m["start"], m["dur"], m["vo_dur"], len(m["words"])))

picks = {
    "hook": [0.6, 2.6],
    "title": [1.2, 4.0],
    "problem": [0.6, 3.2, 6.5],
    "allow": [0.8, 3.0],
    "deny": [0.8, 3.0],
    "proof": [0.8, 4.6],
    "close": [0.8, 3.2],
}
os.makedirs(b.OUT, exist_ok=True)
byt = {m["id"]: m for m in meta}
for sid, times in picks.items():
    for lt in times:
        im = b.RENDER[sid](lt, 0.5)
        p = os.path.join(b.OUT, f"prev_{sid}_{lt:.1f}.png")
        im.save(p)
        print("saved", p)
print("OUTDIR", b.OUT)
