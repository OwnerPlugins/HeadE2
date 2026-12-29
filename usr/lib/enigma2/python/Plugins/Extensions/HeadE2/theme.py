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

from . import PLUGIN_PATH, flatart
from .log import log
from .settings import cfg

FONT_REGULAR = "HeadE2Regular"
FONT_SEMI = "HeadE2Semi"
FONT_BOLD = "HeadE2Bold"

ACCENTS = {
    "blue": "#3DA5FF",
    "orange": "#FF7A1A",
    "magenta": "#E040A0",
    "green": "#2ED3A5",
    "red": "#FF4B5C",
    "gold": "#E8B04A",
}

# Text colours of the dark themes; a theme can set its own (the light one
# does).
DARK_TEXT = {
    "TEXT": "#FFFFFF",
    "TEXT_2": "#C9D6EC",
    "TEXT_3": "#A9B8D3",
    "MUTED": "#6E80A3"}

# Colour themes in the plugin (the others are downloaded, themes.py).  BG: screen background, TOP: top of the header gradient, PANEL: side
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
    "oled": {
        "BG": "#000000",
        "TOP": "#0D1015",
        "PANEL": "#101216",
        "PANEL_SEL": "#23272E",
        "TRACK": "#2A2D33"},
    # Light: dark text on white panels.
    "light": {
        "BG": "#E9EDF3",
        "TOP": "#FFFFFF",
        "PANEL": "#FFFFFF",
        "PANEL_SEL": "#CFD9E8",
        "TRACK": "#C3CDDC",
        "TEXT": "#0E1726",
        "TEXT_2": "#2E3B50",
        "TEXT_3": "#4F5D73",
        "MUTED": "#7D8A9E"},
}

BUILTIN_THEMES = tuple(THEMES)

# Themes downloaded from GitHub (themes.py): id -> theme.json with "path".  Their palette is
# added to THEMES, their images are in their own folder.
INSTALLED = {}


def loadInstalledThemes():
    """Reads the downloaded themes (at start and after installing / removing one)."""
    from .themes import installedThemes
    for themeId in list(INSTALLED):
        THEMES.pop(themeId, None)
    INSTALLED.clear()
    for themeId, info in installedThemes().items():
        if themeId in BUILTIN_THEMES:
            continue  # A built-in theme can't be replaced.
        INSTALLED[themeId] = info
        THEMES[themeId] = info["palette"]
    clearPixmapCache()


# Active palette (RGB hex, converted to enigma2 #AARRGGBB by e2()); set by
# applyTheme().
BG = "#0B1222"
TOP = "#132241"
PANEL = "#182340"
PANEL_SEL = "#2C3F6A"
TRACK = "#303C58"
TEXT = DARK_TEXT["TEXT"]
TEXT_2 = DARK_TEXT["TEXT_2"]
TEXT_3 = DARK_TEXT["TEXT_3"]
MUTED = DARK_TEXT["MUTED"]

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
                log(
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
    global BG, TOP, PANEL, PANEL_SEL, TRACK, TEXT, TEXT_2, TEXT_3, MUTED
    palette = dict(DARK_TEXT, **THEMES[themeName()])
    BG, TOP, PANEL, PANEL_SEL, TRACK = palette["BG"], palette[
        "TOP"], palette["PANEL"], palette["PANEL_SEL"], palette["TRACK"]
    TEXT, TEXT_2, TEXT_3, MUTED = palette["TEXT"], palette["TEXT_2"], palette["TEXT_3"], palette["MUTED"]


def isLight():
    return themeName() == "light"


def themedImagePath(name):
    """Images that contain the background colour, e.g. 'card_menu' -> images/card_menu_night.png.
    A downloaded theme has them in its folder (card_menu.png); one it lacks is the Night one."""
    theme = themeName()
    if theme in INSTALLED:
        path = join(INSTALLED[theme]["path"], f"{name}.png")
        return path if isfile(path) else imagePath(f"{name}_night.png")
    return imagePath(f"{name}_{theme}.png")


def fadeLayers(size, width, height, names):
    """Layers of flatart for a backdrop drawn at width x height in the skin and now size pixels.
    names: [(fade image, x, y, w, h)] in skin coordinates of the backdrop."""
    fx, fy = size[0] / float(width), size[1] / float(height)
    return [(themedImagePath(name), int(round(x * fx)), int(round(y * fy)),
             int(round(w * fx)), int(round(h * fy))) for name, x, y, w, h in names]


# The big backdrop (580,0 1340x760) of the home and of the event page, and
# its fades.
BACKDROP_FADES = [("fade_left", 0, 0, 1340, 760), ("fade_bottom", -
                                                   580, 520, 1920, 560), ("fade_top", 0, 0, 1340, 260)]


def fadesSkin():
    """The fades as separate layers: only without pillow, which blends them into the backdrop."""
    if flatart.AVAILABLE:
        return ""
    return "".join(f"""
        <ePixmap pixmap="{themedImagePath(name)}" position="{x + 580},{y}" size="{w},{h}" alphaTest="blend" scale="scale" zPosition="1" />""" for name, x, y, w, h in BACKDROP_FADES)


def themeDecorations():
    """Pictures of a downloaded theme on the home (theme.json): (fixed pictures
    [(path, x, y, w, h)], blinking picture (frames, x, y, w, h, interval ms) or None)."""
    theme = themeName()
    info = INSTALLED.get(theme)
    if not info:
        return [], None
    pictures = []
    for item in info.get("decorations", []):
        try:
            path = join(info["path"], str(item["file"]))
            (x, y), (w, h) = item["position"], item["size"]
            if isfile(path):
                pictures.append((path, int(x), int(y), int(w), int(h)))
        except Exception:
            pass
    blink = None
    try:
        item = info.get("blink")
        if item:
            frames = [join(info["path"], str(name)) for name in item["frames"]]
            (x, y), (w, h) = item["position"], item["size"]
            if len(frames) >= 2 and all(isfile(frame) for frame in frames):
                blink = (frames, int(x), int(y), int(w), int(h),
                         max(150, int(item.get("interval", 800))))
    except Exception:
        blink = None
    return pictures, blink


def accentName():
    value = cfg.accent.value
    return value if value in ACCENTS else "blue"


def accent():
    return ACCENTS[accentName()]


def imagePath(name):
    return join(PLUGIN_PATH, "images", name)


def accentImagePath(name):
    """Images that exist once per accent colour, e.g. 'tile_ring' -> images/tile_ring_blue.png.
    The light theme takes a '_light' variant when there is one (the wordmark with a dark 'Head')."""
    if isLight():
        path = imagePath(f"{name}_{accentName()}_light.png")
        if isfile(path):
            return path
    return imagePath(f"{name}_{accentName()}.png")


def weatherIconPath(name):
    """Weather icon; the light theme has grey clouds (weather_<name>_light.png)."""
    if isLight():
        path = imagePath(f"weather_{name}_light.png")
        if isfile(path):
            return path
    return imagePath(f"weather_{name}.png")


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
            log(f"[HeadE2] Error: Unable to load image '{path}'!  ({err})")
            pixmap = None
        if pixmap is not None:
            _pixmapCache[path] = pixmap
    return pixmap


def clearPixmapCache():
    _pixmapCache.clear()


PROGRESS_STEP = 5


def progressPixmap(percent):
    """Filled part of a card progress bar (images/progress_<step>_<accent>.png), or None for no bar.

    List templates can't take a <progress> value from the row, so the cards draw this image
    over the track rectangle."""
    try:
        percent = int(percent)
    except (TypeError, ValueError):
        return None
    if not 0 <= percent <= 100:
        return None
    step = int(round(percent / PROGRESS_STEP)) * PROGRESS_STEP
    if percent > 0 and step == 0:
        step = PROGRESS_STEP  # Just started: a dot rather than nothing.
    return loadPixmap(accentImagePath(f"progress_{step:03d}"))


# Downloaded themes, read once at start.
loadInstalledThemes()
