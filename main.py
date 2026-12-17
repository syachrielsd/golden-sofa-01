#!/usr/bin/env python3
"""Editorial cartoon: a golden retriever denying the exploded sofa cushion.

Concept tournament winner (25 variants considered): side-eye smug dog, one paw
raised in an oath, cushion fluff stuck on its head and mouth, speech bubble
"I HAVE NEVER SEEN THIS CUSHION BEFORE."  It beat a bottom-caption variant
because the denial lands at a glance, in the dog's own voice.
"""
import math
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersample, downscale to 1024
W = 1024
INK = (59, 36, 22)
WALL = (246, 231, 200)
FLOOR = (201, 139, 90)
SOFA = (20, 112, 122)
SOFA_LT = (27, 138, 148)
SOFA_DK = (13, 82, 92)
CORAL = (228, 87, 61)
GOLD = (233, 168, 58)
GOLD_DK = (185, 111, 34)
GOLD_LT = (246, 196, 96)
CREAM = (255, 240, 208)
FLUFF = (255, 255, 255)
FLUFF_SH = (203, 216, 220)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(points):
    return [(sc(x), sc(y)) for x, y in points]


def smooth(points, closed=True, steps=10):
    """Catmull-Rom spline through points."""
    p = list(points)
    if closed:
        ext = [p[-1]] + p + [p[0], p[1]]
    else:
        ext = [p[0]] + p + [p[-1]]
    out = []
    for i in range(len(ext) - 3):
        p0, p1, p2, p3 = ext[i:i + 4]
        for j in range(steps):
            t = j / steps
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                       + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                       + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
                for k in (0, 1)))
    if closed:
        out.append(out[0])
    else:
        out.append(p[-1])
    return out


def poly(d, points, fill, outline=INK, width=6, closed=True):
    sp = smooth(points, closed=closed)
    d.polygon(pts(sp), fill=fill)
    d.line(pts(sp), fill=outline, width=sc(width), joint="curve")


def cloud(d, cx, cy, r, seed=0):
    """A puff of cushion fluff: scalloped white circles."""
    blobs = [(0, 0, 1.0), (-0.75, 0.25, 0.72), (0.75, 0.25, 0.72),
              (-0.4, -0.45, 0.68), (0.42, -0.42, 0.66), (0, 0.45, 0.75)]
    for i, (dx, dy, k) in enumerate(blobs):
        rr = r * k
        x, y = cx + dx * r, cy + dy * r * 0.8
        d.ellipse(box(x - rr, y - rr * 0.82, x + rr, y + rr * 0.82),
                  fill=FLUFF, outline=FLUFF_SH, width=sc(3))


def font(size):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
                 "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"):
        if os.path.exists(path):
            return ImageFont.truetype(path, sc(size))
    try:
        return ImageFont.load_default(size=sc(size))
    except TypeError:
        return ImageFont.load_default()


def draw():
    img = Image.new("RGB", (sc(W), sc(W)), WALL)
    d = ImageDraw.Draw(img)

    # --- room ---
    d.rectangle(box(0, 790, W, W), fill=FLOOR)
    d.line(pts([(0, 790), (W, 790)]), fill=INK, width=sc(5))
    for x in range(60, W, 170):  # floor boards
        d.line(pts([(x, 800), (x - 40, W)]), fill=(178, 116, 70), width=sc(4))
    # rug
    d.ellipse(box(110, 845, 915, 995), fill=(240, 200, 150), outline=INK, width=sc(5))
    d.ellipse(box(170, 870, 855, 975), outline=CORAL, width=sc(6))
    # torn cushion cover draped over the left arm, stuffing spilling out

    # --- sofa ---
    d.rounded_rectangle(box(88, 385, 938, 725), radius=sc(55), fill=SOFA,
                        outline=INK, width=sc(7))
    for x0 in (150, 385, 620):  # back cushions
        d.rounded_rectangle(box(x0, 420, x0 + 215, 650), radius=sc(38), fill=SOFA_LT,
                            outline=SOFA_DK, width=sc(5))
    d.rounded_rectangle(box(120, 655, 905, 830), radius=sc(40), fill=SOFA_DK,
                        outline=INK, width=sc(7))
    # intact side seat cushions
    d.rounded_rectangle(box(150, 655, 380, 760), radius=sc(30), fill=SOFA_LT,
                        outline=INK, width=sc(6))
    d.rounded_rectangle(box(645, 655, 878, 760), radius=sc(30), fill=SOFA_LT,
                        outline=INK, width=sc(6))
    # arms
    d.rounded_rectangle(box(58, 535, 205, 820), radius=sc(55), fill=SOFA,
                        outline=INK, width=sc(7))
    d.rounded_rectangle(box(820, 535, 968, 820), radius=sc(55), fill=SOFA,
                        outline=INK, width=sc(7))
    for x in (120, 875):  # legs
        d.polygon(pts([(x, 828), (x + 42, 828), (x + 34, 878), (x + 8, 878)]),
                  fill=(120, 74, 42), outline=INK, width=sc(5))

    # exploded centre cushion: coral fabric flaps ripped open
    flaps = [[(370, 720), (255, 600), (300, 700), (240, 665), (330, 765)],
             [(655, 720), (775, 595), (730, 700), (795, 660), (700, 770)],
             [(380, 760), (290, 800), (430, 805)],
             [(650, 760), (745, 805), (600, 810)]]
    for f in flaps:
        d.polygon(pts(f), fill=CORAL, outline=INK, width=sc(6))
    # fluff mound the dog sits in (behind dog)
    for cx, cy, r in [(360, 700, 62), (660, 700, 62), (430, 650, 55),
                      (600, 648, 55), (515, 690, 70), (300, 745, 48), (725, 748, 48)]:
        cloud(d, cx, cy, r)

    # --- dog ---
    # tail sweeping out on the seat, fluff stuck to it
    poly(d, [(620, 700), (740, 735), (815, 705), (790, 660), (680, 645), (615, 660)],
         GOLD, width=6)
    cloud(d, 800, 688, 30)
    # haunches
    d.ellipse(box(318, 615, 475, 790), fill=GOLD, outline=INK, width=sc(7))
    d.ellipse(box(550, 615, 708, 790), fill=GOLD, outline=INK, width=sc(7))
    # body
    poly(d, [(405, 455), (620, 455), (665, 700), (610, 775), (415, 775), (360, 700)],
         GOLD, width=7)
    # cream chest
    poly(d, [(465, 500), (562, 500), (590, 680), (545, 760), (480, 760), (438, 680)],
         CREAM, width=4)
    # hind paws splayed
    for cx in (365, 660):
        d.ellipse(box(cx - 62, 748, cx + 62, 808), fill=GOLD_LT, outline=INK, width=sc(6))
        for dx in (-28, 0, 28):
            d.line(pts([(cx + dx, 762), (cx + dx, 790)]), fill=INK, width=sc(4))
    # left front leg planted proudly
    d.rounded_rectangle(box(415, 565, 478, 775), radius=sc(28), fill=GOLD,
                        outline=INK, width=sc(6))
    d.ellipse(box(402, 752, 492, 808), fill=GOLD_LT, outline=INK, width=sc(6))
    for dx in (-22, 4):
        d.line(pts([(447 + dx, 766), (447 + dx, 792)]), fill=INK, width=sc(4))

    # ears (long, dark gold, retriever)
    poly(d, [(395, 225), (330, 280), (322, 470), (365, 530), (420, 500), (428, 320)],
         GOLD_DK, width=7)
    poly(d, [(632, 225), (695, 285), (700, 465), (658, 525), (605, 495), (600, 320)],
         GOLD_DK, width=7)
    # head
    d.ellipse(box(358, 185, 668, 485), fill=GOLD, outline=INK, width=sc(7))
    # muzzle
    d.ellipse(box(432, 345, 596, 478), fill=CREAM, outline=INK, width=sc(6))
    # nose
    d.ellipse(box(472, 350, 556, 408), fill=(35, 24, 20), outline=INK, width=sc(5))
    d.ellipse(box(492, 360, 522, 378), fill=(255, 255, 255))
    # smug little mouth, pulled to one side
    d.line(pts(smooth([(514, 408), (514, 432), (540, 444), (572, 438)], closed=False)),
           fill=INK, width=sc(6), joint="curve")
    d.line(pts(smooth([(514, 432), (492, 442), (468, 440)], closed=False)),
           fill=INK, width=sc(6), joint="curve")
    # eyes: whites with pupils slid sideways (guilty side-eye)
    for cx in (448, 580):
        d.ellipse(box(cx - 34, 292, cx + 34, 348), fill=(255, 255, 255),
                  outline=INK, width=sc(5))
        d.ellipse(box(cx - 30, 300, cx + 2, 342), fill=(35, 24, 20))
        d.ellipse(box(cx - 24, 306, cx - 12, 318), fill=(255, 255, 255))
        # heavy innocent eyelid
        d.arc(box(cx - 36, 284, cx + 36, 340), start=195, end=345, fill=INK, width=sc(7))
    # raised brows: who, me?
    d.arc(box(405, 248, 492, 300), start=200, end=335, fill=INK, width=sc(8))
    d.arc(box(538, 248, 625, 300), start=205, end=340, fill=INK, width=sc(8))
    # collar + tag
    d.arc(box(420, 430, 608, 545), start=25, end=155, fill=CORAL, width=sc(20))
    d.ellipse(box(492, 492, 538, 538), fill=(250, 205, 80), outline=INK, width=sc(5))
    # right front leg raised in an oath, in front of the ear
    poly(d, [(600, 565), (690, 470), (735, 492), (665, 610), (605, 615)], GOLD, width=6)
    d.ellipse(box(688, 352, 792, 482), fill=GOLD_LT, outline=INK, width=sc(7))
    d.ellipse(box(722, 416, 760, 456), fill=(214, 130, 110), outline=INK, width=sc(4))
    for cx, cy in [(712, 392), (742, 380), (770, 394)]:
        d.ellipse(box(cx - 14, cy - 17, cx + 14, cy + 17), fill=(214, 130, 110),
                  outline=INK, width=sc(4))
    # torn cover on left arm
    d.polygon(pts([(85, 560), (190, 545), (205, 660), (150, 625), (120, 690), (80, 640)]),
              fill=CORAL, outline=INK, width=sc(6))
    cloud(d, 140, 585, 30)
    # evidence: fluff wig on head, puff on ear, wisp at mouth corner
    cloud(d, 500, 178, 46)
    cloud(d, 345, 470, 30)
    cloud(d, 592, 452, 22)

    # --- fluff everywhere ---
    airborne = [(250, 470, 30), (865, 415, 30), (850, 560, 28), (180, 620, 34),
                (300, 330, 24), (880, 300, 26), (735, 300, 20), (215, 760, 40),
                (820, 775, 42), (300, 880, 46), (700, 895, 50), (500, 925, 42),
                (150, 905, 36), (875, 905, 38), (420, 835, 34), (620, 840, 34)]
    for cx, cy, r in airborne:
        cloud(d, cx, cy, r)
    # torn cushion rim the dog is planted inside, plus fabric scraps on the floor
    d.polygon(pts([(300, 790), (360, 735), (420, 782), (500, 742), (580, 784),
                   (650, 738), (725, 792), (700, 822), (330, 822)]),
              fill=CORAL, outline=INK, width=sc(6))
    for scrap in [[(205, 915), (275, 895), (300, 935), (235, 950)],
                  [(760, 925), (835, 905), (855, 945), (785, 958)]]:
        d.polygon(pts(scrap), fill=CORAL, outline=INK, width=sc(5))
    cloud(d, 385, 800, 34)
    cloud(d, 640, 802, 34)
    # foreground drift burying the seat front
    for cx, cy, r in [(250, 828, 36), (430, 842, 38), (605, 842, 38), (775, 828, 36)]:
        cloud(d, cx, cy, r)
    # loose wisps
    for x, y, a in [(285, 540, -30), (760, 520, 25), (350, 250, 15),
                    (840, 660, -20), (240, 700, 30), (660, 250, -15)]:
        dx, dy = 26 * math.cos(math.radians(a)), 26 * math.sin(math.radians(a))
        d.line(pts([(x - dx, y - dy), (x, y - 8), (x + dx, y + dy)]),
               fill=FLUFF_SH, width=sc(5), joint="curve")

    # --- speech bubble: the denial ---
    d.polygon(pts([(645, 205), (618, 345), (705, 218)]), fill=(255, 255, 255),
              outline=INK, width=sc(6))
    d.rounded_rectangle(box(598, 42, 982, 228), radius=sc(42), fill=(255, 255, 255),
                        outline=INK, width=sc(7))
    d.rectangle(box(622, 195, 712, 222), fill=(255, 255, 255))  # open bubble to tail
    f = font(35)
    lines = ["I HAVE NEVER", "SEEN THIS", "CUSHION BEFORE."]
    for i, line in enumerate(lines):
        tw = d.textlength(line, font=f)
        d.text((sc(790) - tw / 2, sc(62 + i * 52)), line, font=f, fill=INK)

    return img.resize((W, W), Image.LANCZOS)


def main():
    out = Path(os.environ.get("OUTPUT_PATH", "/output/entry.png"))
    out.parent.mkdir(parents=True, exist_ok=True)
    draw().save(out, "PNG", optimize=True)


if __name__ == "__main__":
    main()
