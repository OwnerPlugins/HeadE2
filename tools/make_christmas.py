#!/usr/bin/env python3
"""Christmas theme decorations: a string of lights (two frames, they blink) and a small tree.
Drawn at WQHD size (4/3 of the 1920x1080 skin), like the other HeadE2 images.
Usage: make_christmas.py <plugin dir>
"""
import math
import random
import sys
from os.path import join

from PIL import Image, ImageDraw, ImageFilter

K = 4 / 3
COLOURS = [(255, 70, 70), (255, 196, 64), (70, 220, 120),
           (90, 160, 255), (255, 245, 225)]


def px(v):
    return int(round(v * K))


def lights(frame):
    """1920x64 strip: a wire sagging between hooks, bulbs along it; frame 0/1 light alternate bulbs."""
    w, h = px(1920), px(64)
    span, sag = px(240), px(26)
    wire = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(wire)
    points = []
    for x in range(0, w + 1, 2):
        t = (x % span) / span
        points.append((x, px(6) + sag * 4 * t * (1 - t)))
    draw.line(points, fill=(30, 40, 30, 255), width=px(2))
    bulbs = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    bd, gd = ImageDraw.Draw(bulbs), ImageDraw.Draw(glow)
    step = span // 4
    for index, x in enumerate(range(step // 2, w, step)):
        t = (x % span) / span
        y = px(6) + sag * 4 * t * (1 - t)
        colour = COLOURS[index % len(COLOURS)]
        on = (index + frame) % 2 == 0
        r = px(7)
        bd.rectangle((x - px(2), y, x + px(2), y + px(4)),
                     fill=(60, 60, 60, 255))  # socket
        body = colour if on else tuple(int(c * 0.45) for c in colour)
        bd.ellipse((x - r, y + px(3), x + r, y +
                   px(3) + r * 2.6), fill=body + (255,))
        if on:
            gr = px(18)
            gd.ellipse((x - gr, y + px(8) - gr, x + gr, y +
                       px(8) + gr), fill=colour + (170,))
    glow = glow.filter(ImageFilter.GaussianBlur(px(7)))
    return Image.alpha_composite(Image.alpha_composite(glow, wire), bulbs)


def tree():
    """96x128 tree with a star, baubles and small lights."""
    w, h = px(96), px(128)
    scale = 4
    big = Image.new("RGBA", (w * scale, h * scale), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    W, H = w * scale, h * scale
    cx = W / 2
    d.rectangle(
        (cx - W * 0.07,
         H * 0.84,
         cx + W * 0.07,
         H * 0.98),
        fill=(
            110,
            70,
            40,
            255))
    tiers = [(0.16, 0.42, 0.30), (0.32, 0.62, 0.40), (0.50, 0.86, 0.48)]
    for top, bottom, half in tiers:
        d.polygon([(cx, H * top), (cx - W * half, H * bottom),
                  (cx + W * half, H * bottom)], fill=(28, 120, 66, 255))
        d.polygon([(cx, H * top), (cx - W * half * 0.25, H * bottom),
                  (cx + W * half, H * bottom)], fill=(22, 98, 54, 255))
    # Star.
    sx, sy, R = cx, H * 0.11, W * 0.11
    star = [(sx + (R if i %
                   2 == 0 else R * 0.45) * math.sin(i * math.pi / 5), sy - (R if i %
                                                                            2 == 0 else R * 0.45) * math.cos(i * math.pi / 5)) for i in range(10)]
    d.polygon(star, fill=(255, 205, 70, 255))
    rnd = random.Random(7)
    for _ in range(14):
        tier = rnd.choice(tiers)
        y = rnd.uniform(H * (tier[0] + 0.08), H * (tier[1] - 0.02))
        spread = W * tier[2] * (y / H - tier[0]) / (tier[1] - tier[0])
        x = cx + rnd.uniform(-spread * 0.8, spread * 0.8)
        r = W * rnd.uniform(0.035, 0.05)
        d.ellipse((x - r, y - r, x + r, y + r),
                  fill=rnd.choice(COLOURS) + (255,))
    image = big.resize((w, h), Image.LANCZOS)
    halo = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(halo).ellipse(
        (w / 2 - px(14),
         px(2),
            w / 2 + px(14),
            px(30)),
        fill=(
            255,
            205,
            70,
            110))
    return Image.alpha_composite(
        halo.filter(
            ImageFilter.GaussianBlur(
                px(5))), image)


target = join(sys.argv[1], "images")
for frame in (0, 1):
    lights(frame).save(
        join(
            target,
            f"lights_{frame}_christmas.png"),
        optimize=True)
tree().save(join(target, "tree_christmas.png"), optimize=True)
print("Christmas decorations written.")
