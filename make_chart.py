# -*- coding: utf-8 -*-
"""Generate a grouped horizontal bar chart for the four prompt versions."""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
scores = json.loads((BASE / "scores.json").read_text(encoding="utf-8"))["scores"]

W, H = 1240, 680
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
FONT = r"C:\Windows\Fonts\msyh.ttc"
f_title = ImageFont.truetype(FONT, 28)
f_label = ImageFont.truetype(FONT, 22)
f_small = ImageFont.truetype(FONT, 19)
f_axis = ImageFont.truetype(FONT, 18)

d.text((40, 26), "四版提示词三项得分对比（每项满分 5 分）", font=f_title, fill="#1F3A5F")

cols = [("complete", "完整性", (59, 110, 165)),
        ("accuracy", "准确性", (217, 139, 79)),
        ("format", "格式", (90, 158, 111))]

left, top = 350, 130
plot_w = 760
row_h = 108
bar_h = 22
gap = 8
axis_max = 5

# grid lines + x-axis labels on top
for x in range(axis_max + 1):
    px = left + plot_w * x / axis_max
    d.line([(px, top - 6), (px, top + row_h * len(scores) - 22)], fill="#D9DEE6", width=1)
    d.text((px - 5, top - 32), str(x), font=f_axis, fill="#555555")

for i, s in enumerate(scores):
    y0 = top + i * row_h
    d.text((40, y0 + 24), s["name"], font=f_label, fill="#222222")
    d.text((40, y0 + 54), f"总分 {s['complete']+s['accuracy']+s['format']}/15",
           font=f_small, fill="#666666")
    for j, (key, label, color) in enumerate(cols):
        y = y0 + j * (bar_h + gap)
        val = s[key]
        w = plot_w * val / axis_max
        d.rectangle([left, y, left + w, y + bar_h], fill=color)
        d.text((left + w + 10, y + 1), str(val), font=f_small, fill="#333333")

# legend at the bottom
lx = 350
ly = H - 70
for key, label, color in cols:
    d.rectangle([lx, ly + 4, lx + 26, ly + 24], fill=color)
    d.text((lx + 34, ly), label, font=f_small, fill="#333333")
    lx += 150

img.save(BASE / "figures" / "score_compare.png", quality=95)
print("saved", BASE / "figures" / "score_compare.png")
