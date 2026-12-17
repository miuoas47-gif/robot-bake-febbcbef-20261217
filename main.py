#!/usr/bin/env python3
"""One Image: A Friendly Robot Trying to Bake Bread (make.fun entry).

Draws, entirely with PIL primitives (no external assets, no network), a
tiny earnest kitchen robot dusted in flour, proudly hoisting a hilariously
lopsided sourdough loaf that is far too big for it.  The scene is rendered
at 2x and downscaled for smooth edges, then written as a deterministic
1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png (falling back to
/output/entry.png, then ./entry.png).
"""

import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SS = 2                      # supersampling factor
W = H = 1024
rng = random.Random(20261217)   # fixed seed: byte-identical every run


def S(v):
    return v * SS


def box(x0, y0, x1, y1):
    return [S(x0), S(y0), S(x1), S(y1)]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# palette -----------------------------------------------------------------
CREAM = (255, 246, 226)
WALL_TOP = (255, 238, 205)
WALL_BOT = (255, 205, 155)
WOOD = (176, 112, 62)
WOOD_DARK = (140, 84, 44)
TEAL = (64, 170, 168)
TEAL_DARK = (38, 120, 122)
TEAL_LIGHT = (150, 222, 214)
ENAMEL = (250, 248, 240)
INK = (52, 44, 48)
CRUST = (214, 138, 62)
CRUST_DARK = (168, 96, 38)
CRUST_LIGHT = (244, 190, 110)
SCORE = (250, 226, 178)
FLOUR = (255, 255, 252)
CHEEK = (255, 150, 140)
RED = (232, 84, 76)


def background(img, d):
    for y in range(H * SS):
        t = y / (H * SS)
        d.line([(0, y), (W * SS, y)], fill=lerp(WALL_TOP, WALL_BOT, t))
    # soft radial glow behind the hero
    glow = Image.new("L", (W * SS, H * SS), 0)
    gd = ImageDraw.Draw(glow)
    gd.ellipse(box(90, 40, 950, 900), fill=110)
    glow = glow.filter(ImageFilter.GaussianBlur(S(90)))
    img.paste(Image.new("RGB", img.size, (255, 252, 235)), (0, 0), glow)
    d = ImageDraw.Draw(img, "RGBA")
    # faint kitchen tiles on the wall
    for x in range(0, W + 1, 128):
        d.line([(S(x), 0), (S(x), S(800))], fill=(255, 255, 255, 46), width=S(3))
    for y in range(0, 801, 128):
        d.line([(0, S(y)), (S(W), S(y))], fill=(255, 255, 255, 46), width=S(3))
    # arched window, upper left, with a cheerful sun
    d.rounded_rectangle(box(56, 64, 268, 356), radius=S(106),
                        fill=(190, 232, 240), outline=(255, 255, 255), width=S(12))
    d.ellipse(box(96, 104, 176, 184), fill=(255, 214, 92))
    d.line([(S(162), S(70)), (S(162), S(350))], fill=(255, 255, 255), width=S(9))
    d.line([(S(62), S(232)), (S(262), S(232))], fill=(255, 255, 255), width=S(9))
    # wooden counter
    d.rectangle(box(0, 800, W, H), fill=WOOD)
    d.rectangle(box(0, 800, W, 828), fill=lerp(WOOD, (255, 255, 255), 0.22))
    for y in (872, 940):
        d.line([(0, S(y)), (S(W), S(y))], fill=WOOD_DARK, width=S(4))
    for x in (150, 470, 790):
        d.line([(S(x), S(828)), (S(x - 40), S(H))], fill=WOOD_DARK, width=S(4))
    return d


def sparkle(d, cx, cy, r, colour=(255, 196, 64)):
    pts = []
    for i in range(8):
        ang = math.pi / 4 * i - math.pi / 2
        rad = r if i % 2 == 0 else r * 0.34
        pts.append((S(cx + rad * math.cos(ang)), S(cy + rad * math.sin(ang))))
    d.polygon(pts, fill=colour)


def flour_puff(d, cx, cy, r, alpha=235):
    for dx, dy, rr in ((0, 0, 1.0), (-0.62, 0.18, 0.66), (0.62, 0.18, 0.7),
                       (-0.3, -0.42, 0.6), (0.34, -0.4, 0.64)):
        d.ellipse(box(cx + dx * r - rr * r, cy + dy * r - rr * r * 0.82,
                      cx + dx * r + rr * r, cy + dy * r + rr * r * 0.82),
                  fill=FLOUR + (alpha,))


def steam_curl(d, cx, cy, scale=1.0):
    pts = []
    for i in range(41):
        t = i / 40
        x = cx + math.sin(t * math.pi * 2.2) * 20 * scale
        y = cy - t * 118 * scale
        pts.append((S(x), S(y)))
    d.line(pts, fill=(255, 255, 255, 215), width=int(S(11 * scale)),
           joint="curve")


def loaf_layer():
    """The star: one huge, hilariously lopsided sourdough, on its own layer
    so it can be tilted as a whole."""
    lw, lh = 760, 520
    layer = Image.new("RGBA", (S(lw), S(lh)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer, "RGBA")
    # main body: fat round left end sagging into a skinny droopy tail right
    d.ellipse(box(30, 90, 560, 470), fill=CRUST)
    d.ellipse(box(430, 210, 700, 440), fill=CRUST)
    d.ellipse(box(620, 300, 745, 445), fill=CRUST)          # droopy tip
    d.ellipse(box(70, 40, 430, 300), fill=CRUST)            # bulging crown
    # baked shading, clipped to the loaf silhouette so nothing spills out:
    # darker base band, golden top light
    shade = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade, "RGBA")
    sd.ellipse(box(10, 320, 720, 580), fill=CRUST_DARK + (88,))
    sd.ellipse(box(110, 66, 420, 240), fill=CRUST_LIGHT + (92,))
    sd.ellipse(box(150, 84, 330, 180), fill=(255, 224, 164, 78))
    silhouette = layer.split()[3]
    clipped = Image.composite(shade, Image.new("RGBA", layer.size,
                                               (0, 0, 0, 0)), silhouette)
    layer = Image.alpha_composite(layer, clipped)
    d = ImageDraw.Draw(layer, "RGBA")
    # a darker crust rim along the bottom edge sells the roundness
    d.arc(box(38, 96, 552, 464), 24, 156, fill=CRUST_DARK, width=S(13))
    d.arc(box(438, 216, 694, 434), 20, 150, fill=CRUST_DARK, width=S(11))
    # flour dusting baked onto the crust
    for _ in range(30):
        x = rng.uniform(90, 640)
        y = rng.uniform(80, 330)
        r = rng.uniform(5, 17)
        d.ellipse(box(x - r, y - r * 0.55, x + r, y + r * 0.55),
                  fill=(255, 244, 220, rng.randint(26, 68)))
    # dramatic scoring slashes that opened unevenly (one huge, two tiny):
    # pale lens shapes with a toasted lip, angled like a baker's lame cut
    for cx, cy, length, width, tilt in ((250, 168, 310, 52, -0.16),
                                        (472, 242, 128, 30, -0.10),
                                        (602, 326, 80, 20, 0.05)):
        lens = []
        for i in range(25):
            t = i / 24
            x = cx - length / 2 + length * t
            y = cy + tilt * (x - cx) - math.sin(t * math.pi) * width / 2
            lens.append((S(x), S(y)))
        for i in range(24, -1, -1):
            t = i / 24
            x = cx - length / 2 + length * t
            y = cy + tilt * (x - cx) + math.sin(t * math.pi) * width / 2
            lens.append((S(x), S(y)))
        d.polygon(lens, fill=SCORE)
        lip = [(S(cx - length / 2 + length * i / 24),
                S(cy + tilt * (length * i / 24 - length / 2)
                  - math.sin(i / 24 * math.pi) * width / 2 - 5))
               for i in range(25)]
        d.line(lip, fill=CRUST_DARK, width=S(7), joint="curve")
    # crust speckles
    for _ in range(130):
        x = rng.uniform(60, 710)
        y = rng.uniform(70, 440)
        r = rng.uniform(2, 6)
        d.ellipse(box(x - r, y - r, x + r, y + r),
                  fill=CRUST_DARK + (rng.randint(50, 130),))
    # clockwise tilt: the fat crown rides high, the skinny tail droops
    return layer.rotate(-11, resample=Image.BICUBIC, expand=True)


def robot(img):
    d = ImageDraw.Draw(img, "RGBA")
    cx = 400                       # robot centre x; loaf looms to its right
    # ---- legs & feet: tiptoe strain, knees bent under the weight
    d.line([(S(cx - 62), S(792)), (S(cx - 84), S(858))], fill=TEAL_DARK,
           width=S(34))
    d.line([(S(cx + 62), S(792)), (S(cx + 96), S(846))], fill=TEAL_DARK,
           width=S(34))
    d.ellipse(box(cx - 150, 846, cx - 28, 892), fill=RED)       # left shoe
    d.ellipse(box(cx + 52, 828, cx + 168, 872), fill=RED)       # tiptoe shoe
    d.rectangle(box(cx - 150, 874, cx - 28, 892), fill=(190, 52, 48))
    # ---- body: round teal belly with an enamel oven-door panel
    d.rounded_rectangle(box(cx - 148, 566, cx + 148, 820), radius=S(96),
                        fill=TEAL, outline=TEAL_DARK, width=S(7))
    d.rounded_rectangle(box(cx - 96, 622, cx + 96, 762), radius=S(42),
                        fill=ENAMEL, outline=TEAL_DARK, width=S(6))
    # a tiny loaf icon glowing in the belly window + heart light
    d.ellipse(box(cx - 58, 668, cx + 58, 732), fill=CRUST,
              outline=CRUST_DARK, width=S(5))
    d.ellipse(box(cx - 44, 676, cx + 16, 708), fill=CRUST_LIGHT)
    d.arc(box(cx - 40, 664, cx + 40, 714), 205, 335, fill=SCORE, width=S(10))
    d.ellipse(box(cx - 14, 584, cx + 14, 612), fill=(255, 92, 92),
              outline=TEAL_DARK, width=S(4))
    # flour handprint + smears on the belly
    flour_puff(d, cx - 104, 742, 30, alpha=200)
    flour_puff(d, cx + 112, 648, 24, alpha=180)
    # ---- arms hoisting the loaf overhead (drawn before loaf hands overlap)
    d.line([(S(cx - 128), S(612)), (S(cx - 212), S(478)), (S(448), S(324))],
           fill=TEAL, width=S(46), joint="curve")
    d.line([(S(cx + 128), S(612)), (S(cx + 258), S(516)), (S(728), S(410))],
           fill=TEAL, width=S(46), joint="curve")
    d.line([(S(cx - 128), S(612)), (S(cx - 212), S(478)), (S(448), S(324))],
           fill=TEAL_LIGHT, width=S(16), joint="curve")
    # ---- head: big, round, earnest
    hx, hy, hr = cx, 428, 158
    d.ellipse(box(hx - hr - 34, hy - 34, hx - hr + 22, hy + 40), fill=TEAL_DARK)
    d.ellipse(box(hx + hr - 22, hy - 34, hx + hr + 34, hy + 40), fill=TEAL_DARK)
    d.ellipse(box(hx - hr, hy - hr, hx + hr, hy + hr), fill=ENAMEL,
              outline=TEAL_DARK, width=S(7))
    d.arc(box(hx - hr + 14, hy - hr + 10, hx + hr - 14, hy + hr - 30),
          120, 250, fill=TEAL_LIGHT, width=S(16))
    # face screen
    d.rounded_rectangle(box(hx - 118, hy - 84, hx + 118, hy + 104),
                       radius=S(84), fill=(44, 58, 74))
    # huge hopeful eyes, pupils gazing up at the loaf
    for ex in (hx - 56, hx + 56):
        d.ellipse(box(ex - 37, hy - 58, ex + 37, hy + 34), fill=(255, 255, 255))
        d.ellipse(box(ex - 4, hy - 52, ex + 34, hy - 2), fill=INK)
        d.ellipse(box(ex + 12, hy - 46, ex + 27, hy - 31), fill=(255, 255, 255))
        d.ellipse(box(ex + 2, hy - 20, ex + 12, hy - 10), fill=(255, 255, 255))
    # raised proud brows
    d.arc(box(hx - 96, hy - 104, hx - 18, hy - 52), 205, 330,
          fill=(255, 255, 255), width=S(10))
    d.arc(box(hx + 18, hy - 110, hx + 96, hy - 58), 210, 335,
          fill=(255, 255, 255), width=S(10))
    # open delighted grin with tongue
    d.pieslice(box(hx - 46, hy + 22, hx + 46, hy + 104), 8, 172,
               fill=(255, 255, 255))
    d.pieslice(box(hx - 30, hy + 52, hx + 30, hy + 102), 10, 170,
               fill=(255, 130, 140))
    # rosy cheeks
    d.ellipse(box(hx - 112, hy + 26, hx - 62, hy + 62), fill=CHEEK + (220,))
    d.ellipse(box(hx + 62, hy + 26, hx + 112, hy + 62), fill=CHEEK + (220,))
    # flour dusted all over the head: cap, cheek smear, nose dab
    flour_puff(d, hx - 104, hy - 118, 44, alpha=225)
    flour_puff(d, hx + 118, hy - 66, 32, alpha=205)
    flour_puff(d, hx - 128, hy + 66, 28, alpha=195)
    d.ellipse(box(hx - 13, hy + 6, hx + 13, hy + 26), fill=FLOUR)
    # one bead of effort-sweat flying off the side away from the loaf
    d.polygon([(S(hx - 196), S(hy - 118)), (S(hx - 218), S(hy - 72)),
               (S(hx - 172), S(hy - 72))], fill=(130, 205, 245))
    d.ellipse(box(hx - 220, hy - 88, hx - 170, hy - 46), fill=(130, 205, 245))
    # ---- chef hat, tilted by the effort, antenna poking through
    hat = Image.new("RGBA", (S(360), S(240)), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hat, "RGBA")
    for bx, by, br in ((110, 108, 74), (182, 74, 88), (256, 106, 72)):
        hd.ellipse(box(bx - br, by - br, bx + br, by + br), fill=FLOUR,
                   outline=(214, 220, 226), width=S(5))
    hd.rounded_rectangle(box(66, 138, 298, 206), radius=S(26), fill=FLOUR,
                         outline=(214, 220, 226), width=S(5))
    hd.line([(S(182), S(30)), (S(182), S(-6))], fill=TEAL_DARK, width=S(9))
    hat = hat.rotate(-13, resample=Image.BICUBIC, expand=True)
    img.paste(hat, (S(hx - 196), S(hy - 330)), hat)
    d = ImageDraw.Draw(img, "RGBA")
    # antenna heart bobble above the hat
    ax, ay = hx - 52, hy - 336
    d.line([(S(ax), S(ay + 44)), (S(ax), S(ay + 8))], fill=TEAL_DARK, width=S(9))
    d.ellipse(box(ax - 30, ay - 26, ax, ay + 8), fill=RED)
    d.ellipse(box(ax, ay - 26, ax + 30, ay + 8), fill=RED)
    d.polygon([(S(ax - 28), S(ay - 2)), (S(ax + 28), S(ay - 2)),
               (S(ax), S(ay + 34))], fill=RED)
    return d


def props(d):
    # tipped flour sack, lower left, spilling its contents; a wheat stalk
    # printed on the sack says what it is without needing tiny text
    d.polygon([(S(64), S(798)), (S(198), S(748)), (S(244), S(874)),
               (S(100), S(900))], fill=(240, 224, 194), outline=(190, 162, 118),
              width=S(6))
    d.polygon([(S(64), S(798)), (S(198), S(748)), (S(214), S(792)),
               (S(88), S(838))], fill=(226, 204, 164))
    d.line([(S(128), S(872)), (S(168), S(796))], fill=(196, 150, 74),
           width=S(7))
    for t in (0.18, 0.42, 0.66, 0.9):
        gx, gy = 128 + 40 * t, 872 - 76 * t
        d.ellipse(box(gx - 26, gy - 12, gx + 2, gy + 8), fill=(222, 176, 92))
        d.ellipse(box(gx - 2, gy - 12, gx + 26, gy + 8), fill=(222, 176, 92))
    d.ellipse(box(150, 730, 258, 792), fill=FLOUR, outline=(214, 220, 226),
              width=S(5))
    flour_puff(d, 272, 884, 52, alpha=240)
    flour_puff(d, 350, 902, 36, alpha=220)
    # rolling pin resting lower right
    d.rounded_rectangle(box(742, 862, 946, 906), radius=S(22), fill=CRUST_LIGHT,
                        outline=WOOD_DARK, width=S(5))
    d.rounded_rectangle(box(706, 874, 748, 894), radius=S(10), fill=WOOD_DARK)
    d.rounded_rectangle(box(940, 874, 982, 894), radius=S(10), fill=WOOD_DARK)
    # scattered flour + crumbs across the counter
    for _ in range(70):
        x = rng.uniform(30, 994)
        y = rng.uniform(812, 1006)
        r = rng.uniform(2, 7)
        d.ellipse(box(x - r, y - r * 0.6, x + r, y + r * 0.6),
                  fill=FLOUR + (rng.randint(90, 220),))
    for _ in range(16):
        x = rng.uniform(300, 900)
        y = rng.uniform(820, 990)
        r = rng.uniform(3, 8)
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=CRUST_DARK)


def caption(d):
    text = "TA-DA!  MY FIRST LOAF!"
    try:
        font = ImageFont.load_default(size=S(44))
    except Exception:
        font = ImageFont.load_default()
    tw = d.textlength(text, font=font)
    x0 = (W * SS - tw) / 2
    y0 = S(928)
    d.rounded_rectangle([x0 - S(34), y0 - S(16), x0 + tw + S(34), y0 + S(66)],
                        radius=S(34), fill=(255, 251, 240, 242),
                        outline=WOOD_DARK, width=S(5))
    d.text((x0, y0), text, font=font, fill=(122, 72, 34))


def main():
    img = Image.new("RGB", (W * SS, H * SS), CREAM)
    d = background(img, ImageDraw.Draw(img, "RGBA"))
    # soft shadow pooling under the robot
    d.ellipse(box(196, 852, 760, 930), fill=(120, 66, 30, 90))
    d = robot(img)
    # the loaf, hoisted high and tilted, clear of the robot's face so the
    # proud expression and the lopsided loaf both read at a glance
    loaf = loaf_layer()
    loaf = loaf.resize((int(loaf.width * 0.84), int(loaf.height * 0.84)),
                       Image.LANCZOS)
    img.paste(loaf, (S(318), S(-52)), loaf)
    d = ImageDraw.Draw(img, "RGBA")
    # mitten hands gripping the crust
    for hx, hy in ((448, 324), (728, 410)):
        d.ellipse(box(hx - 40, hy - 36, hx + 40, hy + 40), fill=TEAL,
                  outline=TEAL_DARK, width=S(6))
        for fx in (-22, 0, 22):
            d.line([(S(hx + fx), S(hy - 30)), (S(hx + fx), S(hy - 2))],
                   fill=TEAL_DARK, width=S(6))
    # steam + sparkles of triumph
    steam_curl(d, 560, 150, 0.9)
    steam_curl(d, 760, 190, 0.75)
    steam_curl(d, 420, 120, 0.65)
    for cx, cy, r in ((150, 470, 26), (936, 470, 30), (876, 600, 24),
                      (108, 640, 20), (956, 150, 22)):
        sparkle(d, cx, cy, r)
    flour_puff(d, 214, 520, 30, alpha=170)
    flour_puff(d, 838, 660, 36, alpha=160)
    props(d)
    caption(d)
    out_img = img.resize((W, H), Image.LANCZOS)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or (
        "/output" if os.path.isdir("/output") else ".")
    os.makedirs(out_dir, exist_ok=True)
    out_img.save(os.path.join(out_dir, "entry.png"), format="PNG",
                 optimize=True)


if __name__ == "__main__":
    main()
