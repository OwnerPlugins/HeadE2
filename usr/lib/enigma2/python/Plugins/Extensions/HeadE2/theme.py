# -*- coding: utf-8 -*-
#########################################################
#                                                       #
#  HeadE2 Plugin                                        #
#  Smart TV style interface for Enigma2                 #
#  Created by Lululla (https://github.com/Belfagor2005) #
#  License: GNU GPL v3                                  #
#  https://www.gnu.org/licenses/gpl-3.0.html            #
#                                                       #
#  Credits:                                             #
#  - Original concept by Lululla                        #
#  - Development by Lululla                             #
#  Usage of this code without proper attribution        #
#  is strictly prohibited.                              #
#  For modifications and redistribution,                #
#  please maintain this credit header.                  #
#########################################################
"""Colours, fonts and image paths shared by every HeadE2 screen.

Skins are written for 1920x1080 and carry resolution="1920,1080", so the
enigma2 skin engine scales them to HD (1280x720) and WQHD (2560x1440).
Images are shipped at WQHD size and drawn with scaling, so they stay sharp
on every resolution.
"""
from os.path import isfile, join

from enigma import addFont
from Tools.LoadPixmap import LoadPixmap

from . import PLUGIN_PATH
from .settings import cfg

FONT_REGULAR = "HeadE2Regular"
FONT_SEMI = "HeadE2Semi"
FONT_BOLD = "HeadE2Bold"

ACCENTS = {
    "blue": "#3DA5FF",
    "orange": "#FF7A1A",
    "magenta": "#E040A0",
    "green": "#2ED3A5"
}

# Colour themes.  BG: screen background, TOP: top of the header gradient, PANEL: side
# panels and icon boxes, PANEL_SEL: icon box of the focused card, TRACK: empty part of
# progress bars and scroll bars.  Images that contain the background exist
# once per theme.
THEMES = {
    "night": {
        "BG": "#0B1222",
        "TOP": "#132241",
        "PANEL": "#182340",
        "PANEL_SEL": "#2C3F6A",
        "TRACK": "#303C58"},
    "graphite": {
        "BG": "#0E0F12",
        "TOP": "#1C1E24",
        "PANEL": "#1A1C21",
        "PANEL_SEL": "#2E3138",
        "TRACK": "#34373F"},
    "purple": {
        "BG": "#120D27",
        "TOP": "#271C55",
        "PANEL": "#1E1740",
        "PANEL_SEL": "#352A66",
        "TRACK": "#3A3060"},
    "oled": {
        "BG": "#000000",
        "TOP": "#0D1015",
        "PANEL": "#101216",
        "PANEL_SEL": "#23272E",
        "TRACK": "#2A2D33"},
}

# Active palette (RGB hex, converted to enigma2 #AARRGGBB by e2()); set by
# applyTheme().
BG = "#0B1222"
TOP = "#132241"
PANEL = "#182340"
PANEL_SEL = "#2C3F6A"
TRACK = "#303C58"
TEXT = "#FFFFFF"
TEXT_2 = "#C9D6EC"
TEXT_3 = "#A9B8D3"
MUTED = "#6E80A3"

_fontsRegistered = False
_pixmapCache = {}


def registerFonts(force=False):
    """Registers the Inter fonts.  force=True after a skin reload, which clears all fonts."""
    global _fontsRegistered
    if _fontsRegistered and not force:
        return
    for name, fileName in ((FONT_REGULAR, "Inter-Regular.otf"),
                           (FONT_SEMI, "Inter-SemiBold.otf"), (FONT_BOLD, "Inter-Bold.otf")):
        path = join(PLUGIN_PATH, "fonts", fileName)
        if isfile(path):
            try:
                addFont(path, name, 100, False, 0)
            except Exception as err:
                print(
                    f"[HeadE2] Error: Unable to register font '{path}'!  ({err})")
    _fontsRegistered = True


def e2(rgb, alpha=0):
    """'#RRGGBB' -> enigma2 '#AARRGGBB' (alpha 0 = opaque, 255 = transparent)."""
    return f"#{alpha:02X}{rgb.lstrip('#').upper()}"


def themeName():
    value = cfg.theme.value
    return value if value in THEMES else "night"


def applyTheme():
    """Loads the palette of the configured theme into the module (call before building a skin)."""
    global BG, TOP, PANEL, PANEL_SEL, TRACK
    palette = THEMES[themeName()]
    BG, TOP, PANEL, PANEL_SEL, TRACK = palette["BG"], palette[
        "TOP"], palette["PANEL"], palette["PANEL_SEL"], palette["TRACK"]


def themedImagePath(name):
    """Images that contain the background colour, e.g. 'card_menu' -> images/card_menu_night.png."""
    return imagePath(f"{name}_{themeName()}.png")


def accentName():
    value = cfg.accent.value
    return value if value in ACCENTS else "blue"


def accent():
    return ACCENTS[accentName()]


def imagePath(name):
    return join(PLUGIN_PATH, "images", name)


def accentImagePath(name):
    """Images that exist once per accent colour, e.g. 'tile_ring' -> images/tile_ring_blue.png."""
    return imagePath(f"{name}_{accentName()}.png")


def iconPath(key, folder="icons"):
    path = join(PLUGIN_PATH, folder, f"{key}.png")
    return path if isfile(path) else join(PLUGIN_PATH, folder, "default.png")


def loadPixmap(path):
    """LoadPixmap with a small cache; returns None if the file is missing."""
    if not path:
        return None
    pixmap = _pixmapCache.get(path)
    if pixmap is None and isfile(path):
        try:
            pixmap = LoadPixmap(path, cached=False)
        except Exception as err:
            print(f"[HeadE2] Error: Unable to load image '{path}'!  ({err})")
            pixmap = None
        if pixmap is not None:
            _pixmapCache[path] = pixmap
    return pixmap


def clearPixmapCache():
    _pixmapCache.clear()
