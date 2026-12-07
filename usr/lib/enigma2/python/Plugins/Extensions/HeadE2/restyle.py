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
"""HeadE2 look for any enigma2 screen, made from the screen's own skin.

The installed skin (or the skin written in the screen's code) already knows which widgets
the screen has and how its lists are drawn.  restyle() keeps exactly those widgets, lists
and converters, drops the decoration (backgrounds, frames, coloured key images), and puts
them on a HeadE2 page: top bar with title, picture and clock, the content scaled into the
page, HeadE2 fonts and colours, coloured key hints at the bottom.

Nothing is invented: a widget the screen does not have can't appear, so the result works
on any image.  When the original uses something restyle() does not understand, it gives up
(returns None) and the screen keeps the look of the skin.
"""
from re import compile as recompile
from xml.etree.ElementTree import Element, SubElement, fromstring, tostring

from . import _
from . import theme as T
from .theme import FONT_BOLD, FONT_REGULAR, FONT_SEMI, accent, e2

# x, y, width, height of the content on the 1920x1080 page.
AREA = (80, 236, 1760, 770)
KEYS = (("key_red", "#E5484D"), ("key_green", "#30A46C"),
        ("key_yellow", "#F5C343"), ("key_blue", "#3E7BFA"))
DROP_SOURCES = {
    "Title",
    "ScreenPath",
    "key_help",
    "key_menu",
    "key_info",
    "key_text",
    "VKeyIcon",
    "global.CurrentTime"}
DROP_RENDERERS = {"Pig"}  # The page has its own picture in the top bar.
NUMBER = recompile(r"^-?\d+$")
POS = recompile(r"(pos|size)\s*=\s*\(\s*(\d+)\s*,\s*(\d+)\s*\)")
FONT = recompile(r'gFont\(\s*"([^"]+)"\s*,\s*(\d+)\s*\)')
ITEM = recompile(r'("itemHeight"|"itemWidth")\s*:\s*(\d+)')


class Unsupported(Exception):
    pass


SAFE = recompile(r"^[0-9.+\-*/() ]+$")


def coordinate(value, parent, size=0):
    """A skin coordinate, as enigma2 reads it: numbers, 'e' (parent size), 'c' (half of it),
    'center', '%' and arithmetic ('e-40', 'c+10', 'e/2-5', '50%').  'w' / 'h' (font units),
    '*' and anything else are unsupported."""
    value = (value or "0").strip()
    if NUMBER.match(value):
        return int(value)
    if value in ("center", "c") and size:
        return max((parent - size) // 2, 0)
    expression = value.replace("center", str((parent - size) / 2.0))
    expression = expression.replace("e", str(parent)).replace(
        "c", str(parent / 2.0)).replace("%", f"*{parent / 100.0}")
    if not SAFE.match(expression):
        raise Unsupported(value)
    try:
        # Digits and + - * / ( ) only.
        return max(int(eval(expression, {"__builtins__": {}}, {})), 0)
    except Exception:
        raise Unsupported(value)


def pair(value, parent, size=None):
    parts = (value or "0,0").split(",")
    if len(parts) != 2:
        raise Unsupported(value)
    return [coordinate(part, parent[index], size[index] if size else 0)
            for index, part in enumerate(parts)]


def fontName(name):
    lower = name.lower()
    if "bold" in lower:
        return FONT_BOLD
    if "semi" in lower or "medium" in lower:
        return FONT_SEMI
    return FONT_REGULAR


def font(value, factor):
    """'Regular;22' -> 'HeadE2Regular;33' (scaled).  Skin font aliases ('Body') keep their name."""
    if ";" not in value:
        return value
    name, size = value.split(";", 1)
    try:
        return f"{fontName(name)};{max(12, round(float(size) * factor))}"
    except ValueError:
        return value


def scaleNumbers(value, factor):
    """'10,5' -> scaled pair."""
    try:
        return ",".join(str(round(int(part) * factor))
                        for part in value.split(","))
    except ValueError:
        raise Unsupported(value)


def restyleTemplate(template, factor):
    """XmlMultiContent templates: positions, sizes and fonts scaled, HeadE2 colours."""
    for element in template.iter():
        for attribute in ("position", "size"):
            if attribute in element.attrib:
                element.set(
                    attribute, scaleNumbers(
                        element.get(attribute), factor))
        for attribute in ("itemHeight", "itemWidth"):
            if attribute in element.attrib:
                element.set(attribute,
                            str(round(int(element.get(attribute)) * factor)))
        if "fonts" in element.attrib:
            element.set("fonts", ",".join(font(part, factor)
                        for part in element.get("fonts").split(",")))
        if "font" in element.attrib and ";" in element.get("font"):
            element.set("font", font(element.get("font"), factor))
        for attribute, colour in (
                ("foregroundColor", T.TEXT), ("foregroundColorSelected", T.TEXT)):
            if attribute in element.attrib and not element.get(
                    attribute).startswith("+"):
                element.set(attribute, e2(colour))
        if "backgroundColorSelected" in element.attrib and not element.get(
                "backgroundColorSelected").startswith("+"):
            element.set("backgroundColorSelected", e2(T.PANEL_SEL))


def restyleTemplatedMultiContent(text, factor):
    """Python templates (TemplatedMultiContent): positions, sizes, fonts and item sizes scaled."""
    text = POS.sub(
        lambda m: f"{m.group(1)}=({round(int(m.group(2)) * factor)}, {round(int(m.group(3)) * factor)})",
        text)
    text = FONT.sub(
        lambda m: f'gFont("{fontName(m.group(1))}", {max(12, round(int(m.group(2)) * factor))})',
        text)
    return ITEM.sub(
        lambda m: f"{m.group(1)}: {round(int(m.group(2)) * factor)}",
        text)


def isKey(widget):
    return (widget.get("source") or widget.get("name") or "") in dict(KEYS)


def keep(widget):
    source = widget.get("source") or ""
    if source in DROP_SOURCES or (widget.get("name") or "") in DROP_SOURCES:
        return False
    if widget.get("render") in DROP_RENDERERS:
        return False
    return not isKey(widget)


def restyle(original, header):
    """original: the screen element of the skin (or of the screen's code).  Returns the XML of
    the HeadE2 page, or None when the original can't be converted safely."""
    if original is None:
        return None
    try:
        return _restyle(original, header)
    except Unsupported as err:
        print(
            f"[HeadE2] Restyle of '{original.get('name')}' skipped: unsupported value '{err}'.")
    except Exception as err:
        print(f"[HeadE2] Restyle of '{original.get('name')}' skipped: {err}")
    return None


def _restyle(original, header):
    T.applyTheme()
    a = e2(accent())
    bg = e2(T.BG)
    try:
        from enigma import getDesktop
        desktopWidth = getDesktop(0).size().width()
    except Exception:
        desktopWidth = 1920
    resolution = original.get("resolution")
    baseWidth = int(resolution.split(",")[0]) if resolution else desktopWidth
    screenSize = pair(
        original.get(
            "size",
            f"{baseWidth},{baseWidth * 9 // 16}"),
        (baseWidth,
         baseWidth * 9 // 16))
    # Widgets to keep, with their places in the original.
    widgets, keys = [], []
    for child in original:
        if child.tag != "widget":
            # Backgrounds, frames, images, panels of the skin: decoration.
            continue
        if isKey(child):
            keys.append(child)
            continue
        if not keep(child):
            continue
        size = pair(child.get("size", "0,0"), screenSize)
        position = pair(child.get("position", "0,0"), screenSize, size)
        widgets.append((child, position, size))
    if not widgets:
        return None
    left = min(position[0] for _, position, _ in widgets)
    top = min(position[1] for _, position, _ in widgets)
    right = max(position[0] + size[0] for _, position, size in widgets)
    bottom = max(position[1] + size[1] for _, position, size in widgets)
    width, height = max(1, right - left), max(1, bottom - top)
    # Original skin units -> page units (1920), then fitted into the content
    # area.
    factor = min(1920 / baseWidth * 1.0, AREA[2] / width, AREA[3] / height)
    page = Element("screen",
                   {"name": original.get("name"),
                    "position": "0,0",
                    "size": "1920,1080",
                    "flags": "wfNoBorder",
                    "backgroundColor": bg,
                    "resolution": "1920,1080"})
    for attribute in ("title",):
        if attribute in original.attrib:
            page.set(attribute, original.get(attribute))
    page.extend(fromstring(f"<x>{header}</x>"))
    for child, position, size in widgets:
        widget = Element("widget", dict(child.attrib))
        widget.extend(list(child))
        widget.set(
            "position",
            f"{AREA[0] + round((position[0] - left) * factor)},{AREA[1] + round((position[1] - top) * factor)}")
        widget.set(
            "size",
            f"{max(1, round(size[0] * factor))},{max(1, round(size[1] * factor))}")
        for attribute, value in list(widget.attrib.items()):
            lower = attribute.lower()
            if lower.endswith("font") and ";" in value:
                widget.set(attribute, font(value, factor))
            elif attribute in ("itemHeight", "itemWidth", "scrollbarWidth", "itemSpacing") and NUMBER.match(value):
                widget.set(attribute, str(max(1, round(int(value) * factor))))
            elif attribute in ("selectionPixmap", "backgroundPixmap", "scrollbarSliderPicture", "scrollbarBackgroundPicture", "scrollbarbackgroundPixmap", "borderColor", "borderWidth", "shadowColor", "shadowOffset", "backgroundGradient", "backgroundGradientSelected"):
                del widget.attrib[attribute]
        isList = widget.get("render") == "Listbox" or "itemHeight" in widget.attrib or widget.get(
            "name") in ("list", "config", "menu")
        if widget.get("render") not in (
            "Pixmap",
            "Picon",
            "PiconUni",
            "XPicon",
                "Progress"):
            widget.set("foregroundColor", e2(T.TEXT))
            widget.set("backgroundColor", bg)
            if isList:
                # Opaque lists: no selection left behind when moving.
                widget.attrib.pop("transparent", None)
            else:
                widget.set("transparent", "1")
        if isList or "foregroundColorSelected" in widget.attrib:
            widget.set("foregroundColorSelected", e2(T.TEXT))
            widget.set("backgroundColorSelected", e2(T.PANEL_SEL))
        if widget.get("render") == "Progress":
            widget.set("foregroundColor", a)
            widget.set("backgroundColor", e2(T.TRACK))
        if "scrollbarMode" in widget.attrib:
            widget.set("scrollbarForegroundColor", a)
            widget.set("scrollbarBackgroundColor", e2(T.TRACK))
        for template in widget.iter("templates"):
            restyleTemplate(template, factor)
        for template in widget.iter("template"):
            restyleTemplate(template, factor)
        for convert in widget.iter("convert"):
            if convert.get("type") == "TemplatedMultiContent" and convert.text:
                convert.text = restyleTemplatedMultiContent(
                    convert.text, factor)
        widget.set("zPosition", str(
            max(1, int(child.get("zPosition", "1") or 1))))
        page.append(widget)
    # Coloured key hints, with the same widgets as the original (source or
    # name).
    x = 96
    for colour, code in KEYS:
        found = next(
            (key for key in keys if (
                key.get("source") or key.get("name")) == colour),
            None)
        if found is None:
            continue
        SubElement(page,
                   "eLabel",
                   {"position": f"{x},1043",
                    "size": "18,18",
                    "backgroundColor": e2(code),
                    "cornerRadius": "9"})
        attributes = {
            "position": f"{x + 28},1032",
            "size": "300,40",
            "font": f"{FONT_REGULAR};21",
            "foregroundColor": e2(
                T.TEXT_3),
            "backgroundColor": bg,
            "transparent": "1",
            "verticalAlignment": "center",
            "noWrap": "1",
            "zPosition": "1"}
        if found.get("source"):
            attributes.update(source=found.get("source"), render="Label")
        else:
            attributes.update(name=found.get("name"))
        SubElement(page, "widget", attributes)
        x += 360
    SubElement(page,
               "eLabel",
               {"text": "EXIT",
                "position": "1500,1034",
                "size": "76,36",
                "font": f"{FONT_SEMI};19",
                "foregroundColor": e2(T.TEXT),
                "backgroundColor": e2(T.TRACK),
                "cornerRadius": "8",
                "horizontalAlignment": "center",
                "verticalAlignment": "center"})
    SubElement(page,
               "eLabel",
               {"text": _("back"),
                "position": "1586,1032",
                "size": "240,40",
                "font": f"{FONT_REGULAR};21",
                "foregroundColor": e2(T.TEXT_3),
                "backgroundColor": bg,
                "transparent": "1",
                "verticalAlignment": "center",
                "noWrap": "1"})
    return tostring(page, encoding="unicode")
