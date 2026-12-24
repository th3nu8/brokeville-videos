"""Draw the Leo's Town face set: flat classic-Roblox-style decals (glossy black oval eyes, simple line mouths).

    python tse/make_faces.py            -> tse/faces_rbx/<expression>.png (512x512, classic Roblox face layout)
                                           + /tmp/faces_rbx_sheet.jpg preview

Same 24 expression names the engine uses (assets/generated/faces), so plans need no changes.
tse/apply_faces.py copies these over the engine's faces before a render.
"""
import math, os, sys
import cairocffi as cairo

S = 512
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "faces_rbx")
INK = (0.07, 0.07, 0.08)
EX, EY, RX, RY = (0.38, 0.62), 0.455, 0.05, 0.082     # eye centres and radii (fractions of the decal; matches the head UV)
MY = 0.705                                                  # mouth line height


def ctx():
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S)
    c = cairo.Context(surf)
    c.scale(S, S)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    return surf, c


def ell(c, x, y, rx, ry, rgb, a=1.0):
    c.save(); c.translate(x, y); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(*rgb, a); c.fill()


def eyes(c, kind="oval", look=0.0, sy=1.0, lid=0.0):
    for i, x in enumerate(EX):
        if kind == "closed":         # happy closed arcs  ^ ^
            c.set_line_width(0.018); c.set_source_rgb(*INK)
            c.arc(x, EY + 0.03, 0.042, math.pi * 1.1, math.pi * 1.9); c.stroke(); continue
        if kind == "sleep":          # sleepy flat-down arcs
            c.set_line_width(0.016); c.set_source_rgb(*INK)
            c.arc_negative(x, EY - 0.01, 0.04, math.pi * 0.9, math.pi * 0.1); c.stroke(); continue
        if kind == "x":
            c.set_line_width(0.017); c.set_source_rgb(*INK); d = 0.035
            c.move_to(x - d, EY - d); c.line_to(x + d, EY + d); c.move_to(x + d, EY - d); c.line_to(x - d, EY + d); c.stroke(); continue
        if kind == "squeeze":        # > <
            c.set_line_width(0.017); c.set_source_rgb(*INK); s = 1 if i == 0 else -1; d = 0.035
            c.move_to(x - s * d, EY - d); c.line_to(x + s * d, EY); c.line_to(x - s * d, EY + d); c.stroke(); continue
        if kind == "heart":
            c.save(); c.translate(x, EY); c.scale(0.05, 0.05)
            c.move_to(0, 0.9); c.curve_to(-1.6, -0.2, -0.8, -1.4, 0, -0.5); c.curve_to(0.8, -1.4, 1.6, -0.2, 0, 0.9)
            c.restore(); c.set_source_rgb(0.86, 0.12, 0.2); c.fill(); continue
        rx, ry = RX, RY * sy
        if kind == "dot":
            rx, ry = RX * 0.62, RY * 0.6
        if kind == "wide":
            rx, ry = RX * 1.12, RY * 1.12
        ell(c, x + look, EY, rx, ry, INK)
        ell(c, x + look - rx * 0.32, EY - ry * 0.42, rx * 0.32, ry * 0.26, (1, 1, 1))      # gloss
        if lid:                                                                            # heavy lid (smug/sus)
            c.set_source_rgba(0, 0, 0, 0); c.save()
            c.rectangle(x - rx * 1.6, EY - ry * 1.4, rx * 3.2, ry * 1.4 * lid * 2); c.set_operator(cairo.OPERATOR_CLEAR); c.fill(); c.restore()
            c.set_line_width(0.012); c.set_source_rgb(*INK)
            yl = EY - ry * 1.4 + ry * 1.4 * lid * 2
            c.move_to(x - rx * 1.15, yl); c.line_to(x + rx * 1.15, yl); c.stroke()


def brows(c, kind):
    c.set_line_width(0.014); c.set_source_rgb(*INK)
    for i, x in enumerate(EX):
        s = -1 if i == 0 else 1               # s = outward direction
        y = EY - RY - 0.045
        if kind == "angry":    a, b = (x - s * 0.05 * -1, y - 0.02), (x + s * 0.04, y - 0.045)
        if kind == "angry":    a, b = (x - s * 0.04, y + 0.015), (x + s * 0.045, y - 0.03)   # inner end low
        elif kind == "worried": a, b = (x - s * 0.04, y - 0.03), (x + s * 0.045, y + 0.01)   # inner end high
        elif kind == "up":     a, b = (x - s * 0.04, y - 0.025), (x + s * 0.045, y - 0.025)
        elif kind == "sus":
            if i == 0: a, b = (x - 0.045, y + 0.01), (x + 0.04, y + 0.01)
            else:      a, b = (x - 0.04, y - 0.035), (x + 0.045, y - 0.02)
        c.move_to(*a); c.line_to(*b); c.stroke()


def mouth(c, kind, w=0.085):
    c.set_source_rgb(*INK); c.set_line_width(0.018)
    x0, x1 = 0.5 - w, 0.5 + w
    if kind == "line":
        c.move_to(0.5 - w * 0.75, MY + 0.01); c.line_to(0.5 + w * 0.75, MY + 0.01); c.stroke()
    elif kind == "smile":
        c.move_to(x0, MY - 0.005); c.curve_to(0.5 - w * 0.5, MY + 0.07, 0.5 + w * 0.5, MY + 0.07, x1, MY - 0.005); c.stroke()
    elif kind == "smirk":
        c.move_to(0.5 - w * 0.7, MY + 0.02); c.curve_to(0.5, MY + 0.05, 0.5 + w * 0.6, MY + 0.03, x1, MY - 0.02); c.stroke()
    elif kind == "frown":
        c.move_to(x0 + 0.01, MY + 0.05); c.curve_to(0.5 - w * 0.4, MY - 0.01, 0.5 + w * 0.4, MY - 0.01, x1 - 0.01, MY + 0.05); c.stroke()
    elif kind == "wavy":
        c.move_to(x0 + 0.01, MY + 0.02)
        for k in range(4):
            xa = x0 + 0.01 + (k + 0.5) * (2 * w - 0.02) / 4; xb = x0 + 0.01 + (k + 1) * (2 * w - 0.02) / 4
            c.quad_to = None
            c.curve_to(xa, MY + (0.0 if k % 2 else 0.04), xa, MY + (0.0 if k % 2 else 0.04), xb, MY + 0.02)
        c.stroke()
    elif kind in ("grin", "open", "scream", "o", "teeth"):
        c.new_path()
        if kind == "grin":       # D-shaped open smile with teeth
            c.move_to(x0 - 0.01, MY - 0.01); c.line_to(x1 + 0.01, MY - 0.01)
            c.curve_to(x1, MY + 0.11, x0, MY + 0.11, x0 - 0.01, MY - 0.01)
        elif kind == "open":     # small talking mouth
            c.save(); c.translate(0.5, MY + 0.025); c.scale(0.045, 0.032); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        elif kind == "o":
            c.save(); c.translate(0.5, MY + 0.03); c.scale(0.03, 0.042); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        elif kind == "scream":
            c.save(); c.translate(0.5, MY + 0.05); c.scale(0.055, 0.075); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        elif kind == "teeth":    # clenched
            c.rectangle(0.5 - w * 0.8, MY - 0.005, w * 1.6, 0.045)
        path = c.copy_path()
        if kind in ("grin", "teeth"):
            c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(0.012); c.stroke()
            if kind == "teeth":
                for k in range(1, 4):
                    xx = 0.5 - w * 0.8 + k * w * 1.6 / 4; c.move_to(xx, MY - 0.005); c.line_to(xx, MY + 0.04)
                c.move_to(0.5 - w * 0.8, MY + 0.0175); c.line_to(0.5 + w * 0.8, MY + 0.0175); c.set_line_width(0.007); c.stroke()
        else:
            c.set_source_rgb(*INK); c.fill()
            if kind in ("scream",):      # tongue
                c.save(); c.append_path(path); c.clip()
                ell(c, 0.5, MY + 0.11, 0.04, 0.03, (0.78, 0.3, 0.36)); c.restore()


def tears(c, big=False):
    for x in EX:
        c.set_source_rgba(0.45, 0.75, 1.0, 0.95)
        if big:
            c.rectangle(x - 0.012, EY + 0.02, 0.024, 0.3); c.fill()
        else:
            c.move_to(x + 0.01, EY + RY + 0.005); c.curve_to(x - 0.015, EY + RY + 0.05, x + 0.035, EY + RY + 0.05, x + 0.01, EY + RY + 0.005); c.fill()


def blush(c):
    for x in EX:
        ell(c, x + (-0.03 if x < 0.5 else 0.03), EY + 0.11, 0.045, 0.02, (0.96, 0.5, 0.55), 0.7)


def sweat(c):
    x, y = 0.69, EY - 0.1
    c.move_to(x, y); c.curve_to(x - 0.03, y + 0.06, x + 0.03, y + 0.06, x, y); c.set_source_rgba(0.45, 0.75, 1.0, 0.95); c.fill()


FACES = {
    "neutral":  lambda c: (eyes(c), mouth(c, "smile", 0.07)),
    "blank":    lambda c: (eyes(c), mouth(c, "line")),
    "happy":    lambda c: (eyes(c), mouth(c, "smile", 0.095)),
    "grin":     lambda c: (eyes(c), mouth(c, "grin", 0.09)),
    "joy":      lambda c: (eyes(c, "closed"), mouth(c, "grin", 0.1), blush(c)),
    "talk":     lambda c: (eyes(c), mouth(c, "open")),
    "smug":     lambda c: (eyes(c, lid=0.42), mouth(c, "smirk")),
    "sus":      lambda c: (eyes(c, lid=0.5, look=0.012), brows(c, "sus"), mouth(c, "line")),
    "evil":     lambda c: (eyes(c, lid=0.35), brows(c, "angry"), mouth(c, "grin", 0.085)),
    "angry":    lambda c: (eyes(c), brows(c, "angry"), mouth(c, "frown", 0.065)),
    "furious":  lambda c: (eyes(c, "dot"), brows(c, "angry"), mouth(c, "teeth", 0.075)),
    "worried":  lambda c: (eyes(c), brows(c, "worried"), mouth(c, "line")),
    "sad":      lambda c: (eyes(c), brows(c, "worried"), mouth(c, "frown", 0.06)),
    "teary":    lambda c: (eyes(c), brows(c, "worried"), mouth(c, "wavy", 0.06), tears(c)),
    "cry":      lambda c: (eyes(c), brows(c, "worried"), mouth(c, "frown", 0.065), tears(c, True)),
    "sob":      lambda c: (eyes(c, "squeeze"), mouth(c, "scream"), tears(c, True)),
    "shock":    lambda c: (eyes(c, "wide"), brows(c, "up"), mouth(c, "o")),
    "terror":   lambda c: (eyes(c, "dot"), brows(c, "worried"), mouth(c, "scream"), sweat(c)),
    "scream":   lambda c: (eyes(c, "wide"), brows(c, "worried"), mouth(c, "scream")),
    "pain":     lambda c: (eyes(c, "squeeze"), mouth(c, "teeth", 0.07), sweat(c)),
    "dizzy":    lambda c: (eyes(c, "x"), mouth(c, "wavy", 0.06)),
    "sleep":    lambda c: (eyes(c, "sleep"), mouth(c, "o")),
    "blushing": lambda c: (eyes(c), mouth(c, "smile", 0.06), blush(c)),
    "love":     lambda c: (eyes(c, "heart"), mouth(c, "grin", 0.08), blush(c)),
}


def main():
    os.makedirs(OUT, exist_ok=True)
    from PIL import Image
    names = list(FACES)
    sheet = Image.new("RGB", (8 * 192, 3 * 192), (245, 205, 176))
    for i, n in enumerate(names):
        surf, c = ctx()
        FACES[n](c)
        p = os.path.join(OUT, n + ".png")
        surf.write_to_png(p)
        im = Image.open(p).convert("RGBA").resize((192, 192), Image.LANCZOS)
        sheet.paste(im, ((i % 8) * 192, (i // 8) * 192), im)
    sheet.save("/tmp/faces_rbx_sheet.jpg")
    print("wrote", len(names), "faces to", OUT)


if __name__ == "__main__":
    main()
