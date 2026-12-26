#!/usr/bin/env python3
"""Local render script for THE BRIGHT IDEA, No. 156.

This script is NOT the graded entry point.  It runs locally with
Pillow and produces the committed ``assets/entry.png`` (600x800).
The graded ``main.py`` is standard-library only and simply copies
that asset to ``/output/entry.png``, because the grading
environment does not provide Pillow.

The building is the product: one giant lit lightbulb standing on a
pavement at dusk.  Its coiled filament glows in the glass dome,
shelves of small coloured bulbs (the stock: spare ideas) line the
inside, the screw base is a tall ground floor with lit windows and
the arched door carrying the shop number, and a teal fascia across
the neck carries the shop name.  Drawn parametrically at 3x and
downsampled to a 600x800 portrait PNG.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

SS = 3                      # supersample factor
W, H = 600, 800             # final portrait size
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_PATH = os.path.join(HERE, "DejaVuSans-Bold.ttf")
ASSET_PATH = os.path.join(HERE, "assets", "entry.png")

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
CREAM = (255, 243, 214)
BRASS = (232, 176, 76)
METAL = (122, 132, 158)
METAL_DARK = (84, 92, 118)
METAL_LIGHT = (158, 168, 192)
WOOD = (128, 78, 44)
WOOD_DARK = (92, 54, 30)
PAVE = (88, 76, 104)
PAVE_DARK = (64, 54, 82)
SHADOW = (30, 22, 44, 150)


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
    """Silhouette of the glass dome, clockwise from the crown.

    Slightly higher and narrower than the first version so the sign
    and the ground floor below it get real height: the neck ends at
    y=478 behind the fascia, leaving a 148px-tall screw-base floor.
    """
    right = []
    right += bezier((300, 96), (420, 96), (498, 186), (498, 302))
    right += bezier((498, 302), (498, 410), (452, 452), (404, 478))
    left = [(600 - x, y) for x, y in reversed(right)]
    return right + left


def scaled(pts):
    return [(S(x), S(y)) for x, y in pts]


def contact_shadow(d, cx, cy, rx, ry):
    """Soft dark ellipse anchoring an object to the pavement."""
    for i in range(4, 0, -1):
        t = i / 4
        alpha = int(52 * (1.15 - t))
        d.ellipse([S(cx - rx * t), S(cy - ry * t),
                   S(cx + rx * t), S(cy + ry * t)],
                  fill=(30, 22, 44, alpha))


def draw_sky(d):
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
    cx, cy = 300, 302
    for deg in range(-168, -11, 13):
        a = math.radians(deg)
        x1, y1 = cx + 218 * math.cos(a), cy + 226 * math.sin(a)
        x2, y2 = cx + 250 * math.cos(a), cy + 258 * math.sin(a)
        if y2 < 26 or x2 < 18 or x2 > 582:
            continue
        d.line([S(x1), S(y1), S(x2), S(y2)], fill=(255, 214, 110),
               width=S(9))
        d.ellipse([S(x2 - 5), S(y2 - 5), S(x2 + 5), S(y2 + 5)],
                  fill=(255, 214, 110))


def small_bulb(d, cx, cy, r, colour, cap="bottom"):
    """One little spare-idea bulb: glass ball, screw cap, soft glow.

    ``cap="bottom"`` is a bulb standing on a shelf or in the crate;
    ``cap="top"`` is a pendant bulb hanging from its cord, so the
    screw cap sits above the glass where the cord attaches.
    """
    d.ellipse([S(cx - r * 1.45), S(cy - r * 1.45), S(cx + r * 1.45), S(cy + r * 1.45)],
              fill=colour + (46,) if len(colour) == 3 else colour)
    cap_w, cap_h = r * 0.62, r * 0.55
    if cap == "top":
        cap_top = cy - r * 0.82 - cap_h
    else:
        cap_top = cy + r * 0.82
    d.rounded_rectangle([S(cx - cap_w / 2), S(cap_top),
                         S(cx + cap_w / 2), S(cap_top + cap_h)],
                        radius=max(1, int(S(cap_h) / 2) - 1),
                        fill=METAL, outline=INK, width=S(3))
    d.ellipse([S(cx - r), S(cy - r), S(cx + r), S(cy + r)],
              fill=colour, outline=INK, width=S(3))
    d.ellipse([S(cx - r * 0.45), S(cy - r * 0.62), S(cx - r * 0.05), S(cy - r * 0.2)],
              fill=(255, 255, 255))


def draw_filament(d):
    """Coiled glowing filament on a central glass stem.

    A smooth sine coil with rounded loops (not a flat zigzag), drawn
    in three passes -- wide amber halo, orange body, pale hot core --
    so it reads as a lit filament even at thumbnail size.  Support
    wires run from both coil ends down to the stem, and the stem
    rises from behind the shelf, the way a real bulb is built.
    """
    # central stem: a tapered glass mount rising from the base
    stem = [(286, 462), (292, 372), (308, 372), (314, 462)]
    d.polygon(scaled(stem), fill=(255, 226, 150), outline=(150, 96, 44))
    d.line(scaled(stem + [stem[0]]), fill=(150, 96, 44), width=S(3),
           joint="curve")
    d.ellipse([S(288), S(360), S(312), S(378)], fill=(255, 226, 150),
              outline=(150, 96, 44), width=S(3))

    # support wires from the stem head out to the coil ends
    for end_x in (240, 360):
        wire = bezier((300, 368), (300 + (end_x - 300) * 0.55, 352),
                      (end_x, 338), (end_x, 316), n=20)
        d.line(scaled(wire), fill=(120, 70, 40), width=S(5), joint="curve")

    # the coil itself: 5 tight rounded loops, sampled sine; thinner
    # passes than the first version so the loops stay separate and
    # read as a wound filament, not a letter
    coil = []
    x0, x1, cy, amp, loops = 240, 360, 292, 24, 5
    for i in range(201):
        t = i / 200
        x = x0 + (x1 - x0) * t
        y = cy - amp * math.sin(t * loops * 2 * math.pi - math.pi / 2)
        coil.append((x, y))
    # lead-in tails dropping from the coil ends to the support wires
    left_tail = bezier((240, 322), (238, 330), (239, 312), (240, 292), n=12)
    right_tail = bezier((360, 292), (361, 312), (362, 330), (360, 322), n=12)
    path = left_tail + coil + right_tail
    for wdt, col in ((20, (255, 170, 60)), (11, FILAMENT), (5, (255, 224, 160))):
        d.line(scaled(path), fill=col, width=S(wdt), joint="curve")
    # bright nodes at each loop crest
    for k in range(loops):
        cx = x0 + (x1 - x0) * (k + 0.5) / loops
        d.ellipse([S(cx - 5), S(cy - amp - 5), S(cx + 5), S(cy - amp + 5)],
                  fill=(255, 236, 190))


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
        gd.ellipse([S(300 - r), S(312 - r), S(300 + r), S(312 + r)], fill=c)
    img.paste(glass, (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")

    # two spare ideas hanging from the dome on cords; each cord starts
    # at a small ceiling rosette on the inside of the glass and ends
    # at the bulb's screw cap on top of the glass
    for x, ceil_y, y, r, c in ((188, 138, 238, 24, (255, 170, 60)),
                               (414, 146, 216, 20, (120, 190, 255))):
        cap_top = y - r * 0.82 - r * 0.55
        d.line([S(x), S(ceil_y), S(x), S(cap_top)], fill=(120, 70, 40),
               width=S(4))
        d.ellipse([S(x - 9), S(ceil_y - 6), S(x + 9), S(ceil_y + 6)],
                  fill=BRASS, outline=INK, width=S(3))
        small_bulb(d, x, y, r, c, cap="top")

    draw_filament(d)

    # curved shelf of spare ideas inside the glass, clear of the sign
    stock = [(188, (240, 92, 92)), (242, (84, 196, 190)), (358, (244, 150, 196)),
             (412, (140, 214, 110))]
    for x, c in stock:
        small_bulb(d, x, 388, 21, c)
    shelf_top = [(158, 434), (230, 420), (300, 416), (370, 420), (442, 434)]
    shelf_bot = [(x, y + 15) for x, y in reversed(shelf_top)]
    d.polygon(scaled(shelf_top + shelf_bot), fill=WOOD, outline=INK)
    d.line(scaled(shelf_top + shelf_bot + [shelf_top[0]]), fill=INK,
           width=S(4), joint="curve")

    # glass highlight, upper left, kept thin and translucent
    d.arc([S(156), S(150), S(320), S(384)], start=122, end=192,
          fill=(255, 255, 255, 150), width=S(8))

    d.line(scaled(outline + [outline[0]]), fill=INK, width=S(7), joint="curve")
    return d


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
    # fascia board across the neck of the bulb, taller than before so
    # the name and subtitle both sit well inside the brass border
    d.rounded_rectangle([S(52), S(456), S(548), S(544)], radius=S(18),
                        fill=TEAL_DARK, outline=INK, width=S(6))
    d.rounded_rectangle([S(64), S(467), S(536), S(533)], radius=S(12),
                        outline=BRASS, width=S(4))
    centred_text(d, 300, 490, "THE BRIGHT IDEA", 42, CREAM, spacing=1)
    centred_text(d, 300, 519, "SPARE IDEAS WHILE YOU WAIT", 17, BRASS, spacing=1)
    # brass studs in the four corners, clear of every letter
    for x, y in ((79, 481), (521, 481), (79, 519), (521, 519)):
        d.ellipse([S(x - 5), S(y - 5), S(x + 5), S(y + 5)], fill=BRASS,
                  outline=INK, width=S(2))


def draw_base(d):
    # screw base = a tall ground floor, y 540..688
    base = [(164, 540), (436, 540), (420, 688), (180, 688)]
    d.polygon(scaled(base), fill=METAL, outline=INK)
    # screw threads: diagonal ridges across the whole floor, drawn
    # before the windows and door so they frame them at the edges
    for i in range(5):
        y = 566 + i * 27
        inset = 4 + i * 3
        d.line([S(164 + inset), S(y + 12), S(436 - inset), S(y - 12)],
               fill=(68, 76, 102), width=S(11))
        d.line([S(164 + inset), S(y + 7), S(436 - inset), S(y - 17)],
               fill=METAL_LIGHT, width=S(3))
    d.line(scaled(base + [base[0]]), fill=INK, width=S(6), joint="curve")

    # side windows glowing with stock, teal-framed, fully visible
    for cx, colour in ((212, (255, 140, 80)), (388, (120, 220, 200))):
        d.rounded_rectangle([S(cx - 27), S(576), S(cx + 27), S(666)],
                            radius=S(24), fill=TEAL_DARK, outline=INK, width=S(5))
        d.rounded_rectangle([S(cx - 20), S(583), S(cx + 20), S(659)],
                            radius=S(18), fill=GLASS_MID)
        small_bulb(d, cx, 620, 14, colour)
        d.line([S(cx - 20), S(644), S(cx + 20), S(644)], fill=WOOD,
               width=S(5))

    # arched door, dead centre, taller than before
    door = [(250, 688), (250, 606)]
    door += bezier((250, 606), (250, 560), (350, 560), (350, 606), n=24)
    door += [(350, 688)]
    d.polygon(scaled(door), fill=TEAL, outline=INK)
    d.line(scaled(door + [door[0]]), fill=INK, width=S(6), joint="curve")
    inner = [(263, 688), (263, 610)]
    inner += bezier((263, 610), (263, 574), (337, 574), (337, 610), n=24)
    inner += [(337, 688)]
    d.line(scaled(inner), fill=TEAL_DARK, width=S(4))
    # number plate on the door, big enough to read at thumbnail size
    d.rounded_rectangle([S(262), S(590), S(338), S(634)], radius=S(10),
                        fill=BRASS, outline=INK, width=S(4))
    centred_text(d, 300, 613, "156", 37, INK)
    # little bulb window + knob below the plate
    small_bulb(d, 300, 660, 12, (255, 220, 120))
    d.ellipse([S(334), S(648), S(348), S(662)], fill=BRASS, outline=INK, width=S(3))


def draw_pavement(d):
    d.rectangle([0, S(684), S(W), S(H)], fill=PAVE)
    d.rectangle([0, S(684), S(W), S(698)], fill=(150, 140, 164))  # kerb edge
    d.line([0, S(698), S(W), S(698)], fill=PAVE_DARK, width=S(4))
    # pool of light spilling from the bulb onto the slabs
    for i in range(9, 0, -1):
        rx, ry = 30 * i, 8 * i
        d.ellipse([S(300 - rx), S(724 - ry), S(300 + rx), S(724 + ry)],
                  fill=lerp(PAVE, (255, 214, 120), 0.10 + 0.055 * (9 - i)))
    # paving slabs: soft joints, verticals fanning with perspective
    joint = lerp(PAVE, PAVE_DARK, 0.55)
    for y in (722, 750, 778):
        d.line([0, S(y), S(W), S(y)], fill=joint, width=S(3))
    for x_top, x_bot in ((70, 24), (170, 150), (300, 300), (430, 450), (530, 576)):
        d.line([S(x_top), S(698), S(x_bot), S(H)], fill=joint, width=S(3))
    # the street itself along the bottom edge
    d.rectangle([0, S(772), S(W), S(H)], fill=(46, 40, 62))
    d.line([0, S(772), S(W), S(772)], fill=(150, 140, 164), width=S(4))
    for x in range(24, W - 40, 84):
        d.rounded_rectangle([S(x), S(784), S(x + 44), S(790)], radius=S(3),
                            fill=(232, 196, 110))


def draw_step(d):
    # stone step at the door, sitting on the pavement
    contact_shadow(d, 300, 710, 84, 9)
    d.rounded_rectangle([S(234), S(688), S(366), S(708)], radius=S(6),
                        fill=(168, 158, 182), outline=INK, width=S(4))
    d.line([S(246), S(698), S(354), S(698)], fill=(140, 130, 156), width=S(3))


def draw_crate(d):
    # crate of spare bulbs waiting by the door, left, grounded by a
    # contact shadow on the slabs
    contact_shadow(d, 130, 706, 62, 10)
    d.polygon(scaled([(84, 634), (176, 634), (168, 700), (92, 700)]),
              fill=WOOD, outline=INK)
    d.line(scaled([(84, 634), (176, 634), (168, 700), (92, 700), (84, 634)]),
           fill=INK, width=S(5), joint="curve")
    d.line([S(88), S(656), S(172), S(656)], fill=WOOD_DARK, width=S(6))
    d.line([S(90), S(678), S(170), S(678)], fill=WOOD_DARK, width=S(6))
    d.line([S(88), S(636), S(170), S(696)], fill=WOOD_DARK, width=S(5))
    small_bulb(d, 106, 614, 19, (240, 92, 92))
    small_bulb(d, 138, 602, 22, (255, 205, 84))
    small_bulb(d, 164, 616, 17, (84, 196, 190))


def draw_cat(d):
    # black cat sitting on the pavement, looking up at the light,
    # anchored by a contact shadow and a warm pool of light
    cx, base = 452, 712
    d.ellipse([S(cx - 52), S(base - 8), S(cx + 58), S(base + 10)],
              fill=(255, 214, 120, 70))
    contact_shadow(d, cx + 4, base + 3, 48, 9)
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
    draw_sky(d)
    draw_rays(d)
    draw_pavement(d)
    # the building's own contact shadow on the slabs
    contact_shadow(d, 300, 694, 152, 12)
    d = draw_dome(img, d)
    draw_base(d)
    draw_sign(d)
    draw_step(d)
    draw_crate(d)
    draw_cat(d)
    out = img.resize((W, H), Image.LANCZOS)
    os.makedirs(os.path.dirname(ASSET_PATH), exist_ok=True)
    out.save(ASSET_PATH, "PNG", optimize=True)
    print("wrote", ASSET_PATH, out.size, os.path.getsize(ASSET_PATH))


if __name__ == "__main__":
    main()
