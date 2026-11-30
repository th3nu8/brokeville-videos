"""Tile stage/segs/<i>/frames/*.png into labelled contact sheets /tmp/prev<k>.jpg (13 beats per sheet)."""
import glob
from PIL import Image, ImageDraw
fs = sorted(glob.glob("stage/segs/*/frames/*.png"), key=lambda p: (int(p.split("/")[2]), p))
W, H = 180, 320
for k in range(0, len(fs), 14):
    sub = fs[k:k + 14]; sheet = Image.new("RGB", (W * 7, H * 2), "black"); d = ImageDraw.Draw(sheet)
    for j, f in enumerate(sub):
        x, y = (j % 7) * W, (j // 7) * H
        sheet.paste(Image.open(f).convert("RGB").resize((W, H)), (x, y))
        d.rectangle([x, y, x + 30, y + 16], fill="black"); d.text((x + 3, y + 2), f.split("/")[2], fill="yellow")
    out = "/tmp/prev%d.jpg" % (k // 14); sheet.save(out, quality=88); print(out)
