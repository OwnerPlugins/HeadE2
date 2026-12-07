#!/usr/bin/env python3
"""Builds images/progress_<step>_<accent>.png (the filled part of the progress bars in the card
lists) and images/dot_<colour>.png (colour key dots for skins of enigma2 screens).

enigma2 list templates can't draw a <progress> with a value from the row (XmlMultiContent passes the
index as a fixed percent), so the cards show one of these images over the track rectangle.
Usage: make_progress.py <plugin dir>
"""
import sys
from os.path import join

from PIL import Image, ImageDraw

ACCENTS = {
    "blue": "#3DA5FF",
    "orange": "#FF7A1A",
    "magenta": "#E040A0",
    "green": "#2ED3A5",
    "red": "#FF4B5C",
    "gold": "#E8B04A"}
WIDTH, HEIGHT, STEP = 290, 6, 5
SCALE = 4  # Drawn larger and reduced, for smooth round ends.

for name, colour in ACCENTS.items():
    for percent in range(0, 101, STEP):
        image = Image.new(
            "RGBA", (WIDTH * SCALE, HEIGHT * SCALE), (0, 0, 0, 0))
        filled = round(WIDTH * SCALE * percent / 100)
        if filled:
            ImageDraw.Draw(image).rounded_rectangle((0,
                                                     0,
                                                     max(filled,
                                                         HEIGHT * SCALE) - 1,
                                                     HEIGHT * SCALE - 1),
                                                    radius=HEIGHT * SCALE // 2,
                                                    fill=colour)
        image.resize(
            (WIDTH,
             HEIGHT),
            Image.LANCZOS).save(
            join(
                sys.argv[1],
                "images",
                f"progress_{percent:03d}_{name}.png"),
            optimize=True)
KEYS = {
    "red": "#E5484D",
    "green": "#30A46C",
    "yellow": "#F5C343",
    "blue": "#3E7BFA"}
for name, colour in KEYS.items():
    image = Image.new("RGBA", (18 * SCALE, 18 * SCALE), (0, 0, 0, 0))
    ImageDraw.Draw(image).ellipse(
        (0, 0, 18 * SCALE - 1, 18 * SCALE - 1), fill=colour)
    image.resize(
        (18,
         18),
        Image.LANCZOS).save(
        join(
            sys.argv[1],
            "images",
            f"dot_{name}.png"),
        optimize=True)
print("Progress and key dot images written.")

# Mute symbol for the HeadE2 'Mute' screen: speaker with a cross, white.
try:
    import cairosvg
    from io import BytesIO
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="80" height="80" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" '
           'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 5L6 9H3v6h3l5 4zM16 9l5 6M21 9l-5 6"/></svg>')
    Image.open(
        BytesIO(
            cairosvg.svg2png(
                bytestring=svg.encode()))).save(
        join(
            sys.argv[1],
            "images",
            "mute.png"),
        optimize=True)
except ImportError:
    print("cairosvg missing: mute.png not written.")
