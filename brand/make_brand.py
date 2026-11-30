import math, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
T = "/home/claude/tse/repo/bounce/out/thumbs/"; FD = "/home/claude/tse/repo/assets/fonts/"
def fred(sz):
    f = ImageFont.truetype(FD + "Fredoka-var.ttf", sz)
    try: f.set_variation_by_axes([700])
    except Exception:
        try: f.set_variation_by_name("Bold")
        except Exception: pass
    return f
def grad(w, h, top, bot):
    im = Image.new("RGB", (w, h)); d = ImageDraw.Draw(im)
    for y in range(h):
        u = y / max(1, h - 1); d.line([(0, y), (w, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * u) for i in range(3)))
    return im.convert("RGBA")
def rays(im, cx, cy, n=18, col=(255, 255, 255, 38)):
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); R = max(im.size) * 1.5
    for k in range(n):
        a0 = k * 2 * math.pi / n; a1 = a0 + math.pi / n
        d.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))], fill=col)
    im.alpha_composite(ov)
def shadow(img, r=14, off=(0, 10), a=110):
    s = Image.new("RGBA", img.size, (0, 0, 0, 0)); s.putalpha(img.getchannel("A").point(lambda v: v * a // 255))
    return s.filter(ImageFilter.GaussianBlur(r)), off
def paste_char(bg, path, box_h, cx, bottom):
    c = Image.open(path).convert("RGBA"); c = c.crop(c.getbbox())
    c = c.resize((int(c.width * box_h / c.height), box_h), Image.LANCZOS)
    s, off = shadow(c); x, y = int(cx - c.width / 2), int(bottom - c.height)
    bg.alpha_composite(s, (x + off[0], y + off[1])); bg.alpha_composite(c, (x, y))
def outlined(d, xy, text, font, fill, stroke, sw, anchor="mm"):
    d.text((xy[0], xy[1] + sw * 0.6), text, font=font, fill=(0, 0, 0, 120), anchor=anchor, stroke_width=sw, stroke_fill=(0, 0, 0, 120))
    d.text(xy, text, font=font, fill=fill, anchor=anchor, stroke_width=sw, stroke_fill=stroke)
def clouds(im, n, area, seed=3):
    rnd = random.Random(seed); ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    for _ in range(n):
        x, y = rnd.uniform(area[0], area[2]), rnd.uniform(area[1], area[3]); s = rnd.uniform(0.6, 1.3)
        for dx, dy, r in ((0, 0, 60), (55, 10, 45), (-55, 12, 42), (25, -25, 45)):
            d.ellipse([x + dx * s - r * s, y + dy * s - r * s, x + dx * s + r * s, y + dy * s + r * s], fill=(255, 255, 255, 215))
    im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(2)))
# ---------------- logo 800x800
L = grad(800, 800, (40, 150, 255), (120, 220, 255)); rays(L, 400, 330)
clouds(L, 4, (60, 60, 740, 260), seed=5)
d = ImageDraw.Draw(L); d.rectangle([0, 600, 800, 800], fill=(86, 190, 70, 255)); d.rectangle([0, 600, 800, 618], fill=(110, 210, 90, 255))
paste_char(L, T + "leo_close.png", 520, 400, 640)
d = ImageDraw.Draw(L)
d.rounded_rectangle([110, 560, 690, 700], 44, fill=(255, 205, 40, 255), outline=(30, 30, 40, 255), width=10)
outlined(d, (400, 628), "LEO'S TOWN", fred(92), (255, 255, 255, 255), (30, 30, 40, 255), 9)
L.convert("RGB").save("/home/claude/brand/leos_town_logo.png")
# circle preview (how YouTube/TikTok crop it)
m = Image.new("L", (800, 800), 0); ImageDraw.Draw(m).ellipse([0, 0, 800, 800], fill=255)
cp = Image.new("RGBA", (800, 800), (255, 255, 255, 0)); cp.paste(L, (0, 0), m); cp.save("/tmp/logo_circle.png")
# ---------------- banner 2560x1440 (safe area centre 1546x423)
W, H = 2560, 1440
Bn = grad(W, H, (35, 140, 250), (150, 225, 255)); rays(Bn, W // 2, 560, n=28, col=(255, 255, 255, 28))
clouds(Bn, 14, (0, 300, W, 760), seed=9)
d = ImageDraw.Draw(Bn)
for i in range(0, W, 2):  # rolling hills
    y = 860 + 40 * math.sin(i / 260) + 25 * math.sin(i / 97)
    d.line([(i, y), (i, H)], fill=(96, 200, 80, 255), width=2)
d.rectangle([0, 930, W, H], fill=(86, 190, 70, 255))
chars = [("kai_full.png", 330, 1390), ("jax_full.png", 340, 1930), ("mia_full.png", 345, 1570), ("leo_full.png", 405, 1760)]
sx0 = (W - 1546) // 2; sy0 = (H - 423) // 2
for f, h, cx in chars:
    if os.path.exists(T + f): paste_char(Bn, T + f, h, cx + 0, sy0 + 423 + 10)
d = ImageDraw.Draw(Bn)
outlined(d, (sx0 + 400, sy0 + 115), "LEO'S", fred(165), (255, 255, 255, 255), (30, 30, 40, 255), 13)
outlined(d, (sx0 + 400, sy0 + 265), "TOWN", fred(165), (255, 210, 40, 255), (30, 30, 40, 255), 13)
outlined(d, (sx0 + 400, sy0 + 375), "new Roblox stories every weekday", fred(46), (255, 255, 255, 255), (30, 30, 40, 255), 6)
Bn.convert("RGB").save("/home/claude/brand/leos_town_banner.png")
pv = Bn.copy(); dd = ImageDraw.Draw(pv); dd.rectangle([sx0, sy0, sx0 + 1546, sy0 + 423], outline=(255, 0, 0, 255), width=6)
pv.convert("RGB").resize((1280, 720)).save("/tmp/banner_preview.jpg", quality=85)
print("ok")
