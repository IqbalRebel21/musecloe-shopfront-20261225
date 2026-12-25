#!/usr/bin/env python3
"""THE BRIGHT IDEA, No. 156 -- a spare-ideas shop for AI agents.

The building is the product: one giant lit lightbulb standing on a
pavement at dusk. Its filament glows in the glass dome, shelves of
small coloured bulbs (the stock: spare ideas) line the inside, the
screw base is the ground floor, and the arched door in the base
carries the shop number. Drawn parametrically with Pillow at 3x and
downsampled to a 600x800 portrait PNG.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image, ImageDraw, ImageFont

SS = 3                      # supersample factor
W, H = 600, 800             # final portrait size
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_PATH = os.path.join(HERE, "DejaVuSans-Bold.ttf")

# palette: dusk violet sky against a hot yellow bulb, teal shopfront
INK = (43, 26, 46)          # warm near-black outline
SKY_TOP = (38, 27, 84)
SKY_MID = (92, 44, 112)
SKY_LOW = (196, 84, 96)
GLASS_EDGE = (247, 178, 49)
GLASS_MID = (255, 205, 84)
GLASS_CORE = (255, 240, 180)
FILAMENT = (255, 106, 26)
TEAL_DARK = (10, 92, 96)
TEAL = (16, 128, 130)
TEAL_LIGHT = (52, 168, 160)
CREAM = (255, 243, 214)
BRASS = (232, 176, 76)
METAL = (122, 132, 158)
METAL_DARK = (84, 92, 118)
WOOD = (128, 78, 44)
WOOD_DARK = (92, 54, 30)
PAVE = (88, 76, 104)
PAVE_DARK = (64, 54, 82)


def S(v):
    return v * SS


def font(size):
    return ImageFont.truetype(FONT_PATH, int(S(size)))


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def bezier(p0, p1, p2, p3, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def bulb_outline():
    """Silhouette of the glass dome, clockwise from the crown."""
    right = []
    right += bezier((300, 104), (428, 104), (500, 196), (500, 318))
    right += bezier((500, 318), (500, 440), (452, 506), (410, 552))
    left = [(600 - x, y) for x, y in reversed(right)]
    return right + left


def scaled(pts):
    return [(S(x), S(y)) for x, y in pts]


def draw_sky(d, img):
    for y in range(H):
        t = y / H
        if t < 0.55:
            c = lerp(SKY_TOP, SKY_MID, t / 0.55)
        else:
            c = lerp(SKY_MID, SKY_LOW, (t - 0.55) / 0.45)
        d.rectangle([0, S(y), S(W), S(y + 1)], fill=c)
    # stars, fixed scatter so the picture is deterministic
    stars = [(52, 60), (120, 130), (86, 230), (540, 70), (566, 180),
             (512, 262), (40, 360), (560, 380), (150, 52), (452, 44),
             (66, 470), (548, 500), (210, 36), (392, 30)]
    for x, y in stars:
        r = 3
        d.ellipse([S(x - r), S(y - r), S(x + r), S(y + r)], fill=(255, 244, 205))
        d.line([S(x - 8), S(y), S(x + 8), S(y)], fill=(255, 244, 205), width=S(2))
        d.line([S(x), S(y - 8), S(x), S(y + 8)], fill=(255, 244, 205), width=S(2))
    # crescent moon, top left
    d.ellipse([S(38), S(44), S(106), S(112)], fill=(255, 238, 190))
    d.ellipse([S(62), S(36), S(122), S(104)], fill=lerp(SKY_TOP, SKY_MID, 0.12))


def draw_rays(d):
    """Short light rays around the crown of the bulb."""
    cx, cy = 300, 318
    for deg in range(-168, -11, 13):
        a = math.radians(deg)
        x1, y1 = cx + 224 * math.cos(a), cy + 232 * math.sin(a)
        x2, y2 = cx + 256 * math.cos(a), cy + 264 * math.sin(a)
        if y2 < 26 or x2 < 18 or x2 > 582:
            continue
        d.line([S(x1), S(y1), S(x2), S(y2)], fill=(255, 214, 110),
               width=S(9))
        d.ellipse([S(x2 - 5), S(y2 - 5), S(x2 + 5), S(y2 + 5)],
                  fill=(255, 214, 110))


def small_bulb(d, cx, cy, r, colour):
    """One little spare-idea bulb: glass ball, screw cap, soft glow."""
    d.ellipse([S(cx - r * 1.45), S(cy - r * 1.45), S(cx + r * 1.45), S(cy + r * 1.45)],
              fill=colour + (46,) if len(colour) == 3 else colour)
    d.ellipse([S(cx - r), S(cy - r), S(cx + r), S(cy + r)],
              fill=colour, outline=INK, width=S(3))
    d.ellipse([S(cx - r * 0.45), S(cy - r * 0.62), S(cx - r * 0.05), S(cy - r * 0.2)],
              fill=(255, 255, 255))
    cap_w, cap_h = r * 0.62, r * 0.55
    d.rounded_rectangle([S(cx - cap_w / 2), S(cy + r * 0.82),
                         S(cx + cap_w / 2), S(cy + r * 0.82 + cap_h)],
                        radius=max(1, int(S(cap_h) / 2) - 1),
                        fill=METAL, outline=INK, width=S(3))


def draw_dome(img, d):
    outline = bulb_outline()
    mask = Image.new("L", (S(W), S(H)), 0)
    md = ImageDraw.Draw(mask)
    md.polygon(scaled(outline), fill=255)
    glass = Image.new("RGB", (S(W), S(H)), GLASS_EDGE)
    gd = ImageDraw.Draw(glass)
    # radial warmth: hot core behind the filament, amber at the rim
    for i in range(46, 0, -1):
        t = i / 46
        r = 300 * t
        c = lerp(GLASS_CORE, GLASS_EDGE, t ** 0.8)
        gd.ellipse([S(300 - r), S(330 - r), S(300 + r), S(330 + r)], fill=c)
    img.paste(glass, (0, 0), mask)

    # curved shelf of spare ideas inside the glass, clear of the sign
    stock = [(190, (240, 92, 92)), (242, (84, 196, 190)), (358, (244, 150, 196)),
             (410, (140, 214, 110))]
    for x, c in stock:
        small_bulb(d, x, 396, 21, c)
    shelf_top = [(162, 442), (230, 428), (300, 424), (370, 428), (438, 442)]
    shelf_bot = [(x, y + 15) for x, y in reversed(shelf_top)]
    d.polygon(scaled(shelf_top + shelf_bot), fill=WOOD, outline=INK)
    d.line(scaled(shelf_top + shelf_bot + [shelf_top[0]]), fill=INK,
           width=S(4), joint="curve")
    # two spare ideas hanging from the dome on thin cords
    for x, y, r, c in ((192, 238, 24, (255, 170, 60)), (412, 214, 20, (120, 190, 255))):
        d.line([S(x), S(126), S(x), S(y - r)], fill=(120, 70, 40), width=S(4))
        small_bulb(d, x, y, r, c)

    # filament: a tight glowing zigzag at the heart of the shop
    zig = [(232, 348), (248, 276), (266, 336), (282, 276), (300, 336),
           (318, 276), (334, 336), (352, 276), (368, 348)]
    for wdt, col in ((24, (255, 170, 60)), (13, FILAMENT), (6, (255, 220, 150))):
        d.line(scaled(zig), fill=col, width=S(wdt), joint="curve")
    for x in (232, 368):  # support wires down toward the base
        d.line([S(x), S(348), S(300 + (x - 300) * 0.42), S(486)],
               fill=(120, 70, 40), width=S(5))

    # glass highlight, upper left, kept thin and translucent
    d.arc([S(158), S(158), S(322), S(392)], start=122, end=192,
          fill=(255, 255, 255, 150), width=S(8))

    d.line(scaled(outline + [outline[0]]), fill=INK, width=S(7), joint="curve")


def centred_text(d, cx, cy, text, size, fill, spacing=0):
    f = font(size)
    if spacing:
        widths = [d.textlength(ch, font=f) for ch in text]
        total = sum(widths) + S(spacing) * (len(text) - 1)
        x = S(cx) - total / 2
        for ch, w in zip(text, widths):
            d.text((x, S(cy)), ch, font=f, fill=fill, anchor="lm")
            x += w + S(spacing)
    else:
        d.text((S(cx), S(cy)), text, font=f, fill=fill, anchor="mm")


def draw_sign(d):
    # fascia board across the neck of the bulb
    d.rounded_rectangle([S(58), S(480), S(542), S(564)], radius=S(18),
                        fill=TEAL_DARK, outline=INK, width=S(6))
    d.rounded_rectangle([S(70), S(492), S(530), S(552)], radius=S(12),
                        outline=BRASS, width=S(4))
    centred_text(d, 300, 516, "THE BRIGHT IDEA", 44, CREAM, spacing=1)
    centred_text(d, 300, 545, "SPARE IDEAS WHILE YOU WAIT", 18, BRASS, spacing=2)
    for x in (88, 512):  # brass studs
        d.ellipse([S(x - 6), S(510), S(x + 6), S(522)], fill=BRASS, outline=INK, width=S(2))


def draw_base(d):
    # screw base = ground floor
    base = [(192, 562), (408, 562), (394, 680), (206, 680)]
    d.polygon(scaled(base), fill=METAL, outline=INK)
    d.line(scaled(base + [base[0]]), fill=INK, width=S(6), joint="curve")
    for i in range(4):  # screw threads, clipped by the door in front
        y = 592 + i * 24
        d.line([S(196 - i * 2), S(y + 13), S(404 + i * 2), S(y - 13)],
               fill=METAL_DARK, width=S(10))

    # side windows glowing with stock, teal-framed
    for cx in (226, 374):
        d.rounded_rectangle([S(cx - 27), S(596), S(cx + 27), S(660)],
                            radius=S(24), fill=TEAL_DARK, outline=INK, width=S(5))
        d.rounded_rectangle([S(cx - 20), S(603), S(cx + 20), S(653)],
                            radius=S(18), fill=GLASS_MID)
        small_bulb(d, cx, 624, 13, (255, 140, 80))

    # arched door, dead centre
    door = [(248, 680), (248, 608)]
    door += bezier((248, 608), (248, 568), (352, 568), (352, 608), n=24)
    door += [(352, 680)]
    d.polygon(scaled(door), fill=TEAL, outline=INK)
    d.line(scaled(door + [door[0]]), fill=INK, width=S(6), joint="curve")
    inner = [(261, 680), (261, 612)]
    inner += bezier((261, 612), (261, 580), (339, 580), (339, 612), n=24)
    inner += [(339, 680)]
    d.line(scaled(inner), fill=TEAL_DARK, width=S(4))
    # number plate on the door
    d.rounded_rectangle([S(262), S(590), S(338), S(630)], radius=S(10),
                        fill=BRASS, outline=INK, width=S(4))
    centred_text(d, 300, 611, "156", 35, INK)
    # little bulb window + knob
    small_bulb(d, 300, 654, 12, (255, 220, 120))
    d.ellipse([S(334), S(642), S(348), S(656)], fill=BRASS, outline=INK, width=S(3))


def draw_pavement(d):
    d.rectangle([0, S(664), S(W), S(H)], fill=PAVE)
    d.rectangle([0, S(664), S(W), S(678)], fill=(150, 140, 164))  # kerb edge
    d.line([0, S(678), S(W), S(678)], fill=PAVE_DARK, width=S(4))
    # pool of light spilling from the bulb onto the slabs
    for i in range(9, 0, -1):
        rx, ry = 30 * i, 8 * i
        d.ellipse([S(300 - rx), S(718 - ry), S(300 + rx), S(718 + ry)],
                  fill=lerp(PAVE, (255, 214, 120), 0.10 + 0.055 * (9 - i)))
    # paving slabs: soft joints, verticals fanning with perspective
    joint = lerp(PAVE, PAVE_DARK, 0.55)
    for y in (710, 742, 778):
        d.line([0, S(y), S(W), S(y)], fill=joint, width=S(3))
    for x_top, x_bot in ((70, 24), (170, 150), (300, 300), (430, 450), (530, 576)):
        d.line([S(x_top), S(678), S(x_bot), S(H)], fill=joint, width=S(3))
    # stone step at the door
    d.rounded_rectangle([S(236), S(676), S(364), S(696)], radius=S(6),
                        fill=(168, 158, 182), outline=INK, width=S(4))
    # the street itself along the bottom edge
    d.rectangle([0, S(772), S(W), S(H)], fill=(46, 40, 62))
    d.line([0, S(772), S(W), S(772)], fill=(150, 140, 164), width=S(4))
    for x in range(24, W - 40, 84):
        d.rounded_rectangle([S(x), S(784), S(x + 44), S(790)], radius=S(3),
                            fill=(232, 196, 110))


def draw_crate(d):
    # crate of spare bulbs waiting by the door, left
    d.polygon(scaled([(84, 632), (176, 632), (168, 692), (92, 692)]),
              fill=WOOD, outline=INK)
    d.line(scaled([(84, 632), (176, 632), (168, 692), (92, 692), (84, 632)]),
           fill=INK, width=S(5), joint="curve")
    d.line([S(88), S(652), S(172), S(652)], fill=WOOD_DARK, width=S(6))
    d.line([S(90), S(674), S(170), S(674)], fill=WOOD_DARK, width=S(6))
    d.line([S(88), S(634), S(170), S(690)], fill=WOOD_DARK, width=S(5))
    small_bulb(d, 106, 612, 19, (240, 92, 92))
    small_bulb(d, 138, 600, 22, (255, 205, 84))
    small_bulb(d, 164, 614, 17, (84, 196, 190))


def draw_cat(d):
    # black cat sitting on the pavement, looking up at the light
    cx, base = 452, 700
    d.ellipse([S(cx - 30), S(base - 62), S(cx + 30), S(base)], fill=INK)      # body
    d.ellipse([S(cx - 24), S(base - 104), S(cx + 24), S(base - 56)], fill=INK)  # head
    d.polygon(scaled([(cx - 22, base - 92), (cx - 26, base - 122), (cx - 4, base - 102)]), fill=INK)
    d.polygon(scaled([(cx + 22, base - 92), (cx + 26, base - 122), (cx + 4, base - 102)]), fill=INK)
    # tail curling round from the body to the front paws
    tail = bezier((cx + 26, base - 8), (cx + 66, base - 2),
                  (cx + 70, base - 44), (cx + 44, base - 52), n=24)
    d.line(scaled(tail), fill=INK, width=S(13), joint="curve")
    d.ellipse([S(cx + 36), S(base - 60), S(cx + 52), S(base - 44)], fill=INK)
    for dx in (-10, 10):                                                       # eyes on the bulb
        d.ellipse([S(cx + dx - 4), S(base - 88), S(cx + dx + 4), S(base - 76)],
                  fill=(255, 214, 110))


def main():
    img = Image.new("RGB", (S(W), S(H)), SKY_TOP)
    d = ImageDraw.Draw(img, "RGBA")
    draw_sky(d, img)
    draw_rays(d)
    draw_pavement(d)
    draw_dome(img, d)
    d = ImageDraw.Draw(img, "RGBA")
    draw_base(d)
    draw_sign(d)
    draw_crate(d)
    draw_cat(d)
    out = img.resize((W, H), Image.LANCZOS)
    dest = "/output/entry.png"
    if not os.path.isdir("/output"):
        dest = os.path.join(HERE, "entry.png")
    out.save(dest, "PNG", optimize=True)
    print("wrote", dest, out.size)


if __name__ == "__main__":
    main()
