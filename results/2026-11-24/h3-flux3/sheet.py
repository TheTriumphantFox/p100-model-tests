"""Contact sheet for the 2026-11-24 comparison: one row per prompt and seed, one column per model.

Each tile is labelled with the model and its wall time from compare/results.jsonl.
Writes compare/sheet.jpg (full) and compare/sheet-<prompt>.jpg (one per prompt, both seeds).
usage: python -I sheet.py
"""
import json
import os

from PIL import Image, ImageDraw, ImageFont

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "compare")
MODELS = [("q2512", "Qwen-Image 2512 Q4 + Lightning"), ("noctq", "Noct-Q V4 (Qwen 2.1)"),
          ("flux3", "FLUX 3 Image Klein Q8"), ("h3", "MiniMax H3-Image int8")]
NAMES = ["forest", "harbour", "fisherman", "sign"]
SEEDS = [11, 22]
TW, TH, LAB = 832, 464, 34

res = {}
for line in open(os.path.join(D, "results.jsonl")):
    r = json.loads(line)
    res[r["name"]] = r
font = ImageFont.load_default(size=24)


def tile(m, n, s):
    name = f"cmp-{m}-{n}-s{s}"
    im = Image.new("RGB", (TW, TH + LAB), "black")
    r = res.get(name)
    if r and r["files"]:
        im.paste(Image.open(os.path.join(D, r["files"][0])).convert("RGB").resize((TW, TH)), (0, LAB))
        txt = f"{dict(MODELS)[m]}   {n} seed {s}   {r['seconds']:.0f} s"
    else:
        txt = f"{dict(MODELS)[m]}   {n} seed {s}   missing"
    ImageDraw.Draw(im).text((8, 4), txt, fill="white", font=font)
    return im


def sheet(rows, path):
    out = Image.new("RGB", (TW * len(MODELS), (TH + LAB) * len(rows)), "black")
    for y, (n, s) in enumerate(rows):
        for x, (m, _) in enumerate(MODELS):
            out.paste(tile(m, n, s), (x * TW, y * (TH + LAB)))
    out.save(path, quality=88)
    print(path)


sheet([(n, s) for n in NAMES for s in SEEDS], os.path.join(D, "sheet.jpg"))
for n in NAMES:
    sheet([(n, s) for s in SEEDS], os.path.join(D, f"sheet-{n}.jpg"))
