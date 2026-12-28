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

from . import PLUGIN_PATH, _
from .log import debug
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
PARSE_FONT = recompile(r'parseFont\(\s*"([^";]+);\s*(\d+)"\s*\)')
# HeadE2's own pages use 26 for lists: no restyled text bigger than this.
FONT_MAX = 28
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


ICON_FONTS = ("logo", "icon", "glyph", "symbol", "awesome", "dingbat")


def fontName(name):
    lower = name.lower()
    if any(word in lower for word in ICON_FONTS):
        # Pictures drawn with a font (logos, icons): the skin's font stays.
        return name
    if "bold" in lower:
        return FONT_BOLD
    if "semi" in lower or "medium" in lower:
        return FONT_SEMI
    return FONT_REGULAR


def fontSize(size, factor):
    """The HeadE2 size of a skin font: scaled, a little smaller (Inter is wider than most skin
    fonts) and at most FONT_MAX.  Very big letters (the quick search letter) stay big."""
    scaled = float(size) * factor
    if scaled >= 70:
        return round(scaled)
    return max(14, min(FONT_MAX, round(scaled * 0.9)))


def font(value, factor):
    """'Regular;22' -> 'HeadE2Regular;28' (scaled).  Skin font aliases ('Body') keep their name."""
    if ";" not in value:
        return value
    name, size = value.split(";", 1)
    try:
        return f"{fontName(name.strip())};{fontSize(size.strip(), factor)}"
    except ValueError:
        return value


TEMPLATE_VALUE = recompile(r"^[0-9ec+\-*/%. ]+$")
# Not a multiplier or a divisor.
TEMPLATE_NUMBER = recompile(r"(?<![*/.\d])(?<![*/] )\d+(?:\.\d+)?(?![\d.]*%)")


def scaleNumbers(value, factor):
    """'10,5' -> scaled pair.  In list templates 'e' and 'c' are the size of the item, which
    is scaled too: 'e-70' keeps 'e' and scales 70; percentages stay as they are."""
    parts = value.split(",")
    if not all(TEMPLATE_VALUE.match(part.strip() or "x") for part in parts):
        raise Unsupported(value)
    return ",".join(
        TEMPLATE_NUMBER.sub(
            lambda m: str(
                round(
                    float(
                        m.group(0)) *
                    factor)),
            part.strip()) for part in parts)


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
        lambda m: f'gFont("{fontName(m.group(1))}", {fontSize(m.group(2), factor)})',
        text)
    text = PARSE_FONT.sub(
        lambda m: f'gFont("{fontName(m.group(1))}", {fontSize(m.group(2), factor)})',
        text)
    return ITEM.sub(
        lambda m: f"{m.group(1)}: {round(int(m.group(2)) * factor)}",
        text)


# Pixel attributes of widgets scaled with the content (ScrollLabel
# columns, list spacing...).
SCALED = (
    "itemHeight",
    "itemWidth",
    "scrollbarWidth",
    "itemSpacing",
    "splitPosition",
    "colPosition",
    "colposition",
    "splitMargin",
    "scrollbarOffset",
    "textOffset",
    "itemCornerRadius",
    "itemCornerRadiusSelected",
    "spacing")
# ScrollLabel reads them as they are.
UNSCALED = ("splitPosition", "colPosition", "colposition", "splitMargin")


def scaleAttribute(value, factor):
    """'40' or '10,5' scaled; None when the value is not plain numbers."""
    parts = value.split(",")
    if not all(NUMBER.match(part.strip()) for part in parts):
        return None
    return ",".join(str(round(int(part) * factor)) for part in parts)


def widgetsOf(element, offset, parentSize, depth=0):
    """The widgets (and text labels) of a screen with the place of the box they are in, and
    whether they come from a panel.  Panels are opened: a named panel brings the widgets of
    that skin screen, an inline panel its own.  Many skins put content there (description,
    coloured keys), but also their frame (clock, logos, backgrounds): restyle() keeps from a
    panel only the keys and the widgets the screen really has."""
    for child in element:
        if child.tag == "widget" or (
                child.tag == "eLabel" and child.get("text")):
            yield child, offset, parentSize, False
        elif child.tag == "panel" and depth < 5:
            size, position = child.get("size"), child.get("position")
            try:
                panelSize = pair(size, parentSize) if size else parentSize
                panelPosition = pair(
                    position,
                    parentSize,
                    panelSize) if position and position != "fill" else [
                    0,
                    0]
            except Unsupported:
                panelSize, panelPosition = parentSize, [0, 0]
            inner = [
                offset[0] +
                panelPosition[0],
                offset[1] +
                panelPosition[1]]
            sources = []
            name = child.get("name")
            if name:
                try:
                    import skin
                    found = skin.domScreens.get(name)
                    if found is not None:
                        sources.append(found[0])
                except Exception:
                    pass
            sources.append(child)
            for source in sources:
                for widget, where, size, _inPanel in widgetsOf(
                        source, inner, panelSize, depth + 1):
                    yield widget, where, size, True


def isKey(widget):
    return (widget.get("source") or widget.get("name") or "") in dict(KEYS)


def keep(widget):
    source = widget.get("source") or ""
    if source in DROP_SOURCES or (widget.get("name") or "") in DROP_SOURCES:
        return False
    if widget.get("render") in DROP_RENDERERS:
        return False
    return not isKey(widget)


def fromScreen(widget, components):
    """True when a widget of a panel shows something of the screen itself."""
    if components is None or widget.tag != "widget":
        return False
    family = (widget.get("font") or "").split(";")[0].lower()
    if any(word in family for word in ICON_FONTS):
        return False  # The skin's logo drawn with a font.
    name, source = widget.get("name"), widget.get("source")
    if name:
        return name in components
    return bool(source) and "." not in source and source in components


KEY_CAPS = {
    "EXIT",
    "OK",
    "MENU",
    "INFO",
    "HELP",
    "TEXT",
    "EPG",
    "PVR",
    "BACK",
    "AUDIO",
    "TV",
    "RADIO",
    "0-9",
    "< >",
    "<",
    ">"}


def staticLabel(label, inPanel):
    """A text label of the screen ('SNR:', 'Lock:'): kept.  Big background writings (behind
    the content, or huge) and the labels of shared panels are decoration."""
    if inPanel:
        return False
    text = (label.get("text") or "").strip()
    if label.get("cornerRadius") or label.get(
            "transparent") == "0" or text.upper() in KEY_CAPS:
        # A key cap ('EXIT', 'OK') or a coloured badge of the skin.
        return False
    try:
        if int(label.get("zPosition", "0") or 0) < 0:
            return False
        size = float((label.get("font") or "Regular;20").split(";")[-1])
    except ValueError:
        return False
    return size <= 80  # Bigger: a writing in the background of the skin.


def _rect(element):
    x, y = (int(v) for v in element.get("position").split(","))
    w, h = (int(v) for v in element.get("size").split(","))
    return x, y, w, h


def isText(element):
    """A label (not a list, picture, bar or the picture-in-picture)."""
    if element.tag == "eLabel":
        return True
    render = element.get("render")
    if render:
        return render in ("Label", "FixedLabel", "VRunningText", "RunningText")
    return "font" in element.attrib and "itemHeight" not in element.attrib and element.get(
        "name") not in ("list", "config", "menu")


def widen(page, desktopWidth):
    """HeadE2 fonts are wider than most skin fonts: a label grows to the right and down into
    free space (up to the next widget or the end of the page), so its text is not cut.  The
    label column of a two-column text (ScrollLabel splitPosition) gets at least 42%."""
    items = [element for element in page if element.tag in ("widget", "eLabel") and element.get(
        "position") and element.get("size") and AREA[1] <= _rect(element)[1] < AREA[1] + AREA[3] + 10]
    rects = {id(element): _rect(element) for element in items}
    for element in items:
        x, y, w, h = rects[id(element)]
        if "splitPosition" in element.attrib and NUMBER.match(
                element.get("splitPosition")):
            minimum = round(w * 0.42 * desktopWidth / 1920.0)
            if int(element.get("splitPosition")) < minimum:
                element.set("splitPosition", str(minimum))
        if not isText(element):
            continue
        right, bottom = AREA[0] + AREA[2], AREA[1] + AREA[3]
        for other in items:
            if other is element:
                continue
            ox, oy, ow, oh = rects[id(other)]
            if oy < y + h and oy + oh > y and ox >= x + w - \
                    2:  # On the right, on the same lines.
                right = min(right, ox - 12)
            if ox < x + w and ox + ow > x and oy >= y + h - \
                    2:  # Below, in the same columns.
                bottom = min(bottom, oy - 6)
        newWidth = max(w, right - x)
        newHeight = h
        if element.get("noWrap") not in (
            "1", "on", "true", "yes") and element.get("wrap") not in (
            "off", "0", "noWrap") and element.get(
            "verticalAlignment", element.get(
                "valign", "top")) == "top":
            try:
                size = int((element.get("font") or ";24").split(";")[-1])
            except ValueError:
                size = 24
            newHeight = max(h, min(bottom - y, h + round(size * 2.6)))
        if element.get(
                "horizontalAlignment",
                element.get("halign")) in (
                "center",
                "right") and newWidth != w:
            newWidth = w  # Centred or right-aligned text keeps its place.
        element.set("size", f"{newWidth},{newHeight}")
        rects[id(element)] = (x, y, newWidth, newHeight)


def restyle(original, header, components=None):
    """original: the screen element of the skin (or of the screen's code).  components: the
    names the screen creates (self["name"]), to take content out of the skin's panels.  Returns
    the XML of the HeadE2 page, or None when the original can't be converted safely."""
    if original is None:
        return None
    try:
        return _restyle(original, header, components)
    except Unsupported as err:
        debug(
            f"[HeadE2] Restyle of '{original.get('name')}' skipped: unsupported value '{err}'.")
    except Exception as err:
        debug(f"[HeadE2] Restyle of '{original.get('name')}' skipped: {err}")
    return None


def _restyle(original, header, components=None):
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
    # Widgets to keep, with their places in the original.  Backgrounds, frames and images of
    # the skin are decoration and stay out.
    widgets, keys = [], []
    for child, offset, parentSize, inPanel in widgetsOf(
            original, [0, 0], screenSize):
        if child.tag == "eLabel":
            if not staticLabel(child, inPanel):
                continue
        elif isKey(child):
            keys.append(child)
            continue
        elif not keep(child) or (inPanel and not fromScreen(child, components)):
            continue
        size = pair(child.get("size", "0,0"), parentSize)
        position = pair(child.get("position", "0,0"), parentSize, size)
        widgets.append(
            (child, [offset[0] + position[0], offset[1] + position[1]], size))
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
        widget = Element(child.tag, dict(child.attrib))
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
            elif attribute in UNSCALED and scaleAttribute(value, factor) is not None:
                # Read by the widget itself, not scaled by the skin engine:
                # desktop pixels.
                widget.set(
                    attribute,
                    scaleAttribute(
                        value,
                        factor *
                        desktopWidth /
                        1920.0))
            elif attribute in SCALED and scaleAttribute(value, factor) is not None:
                widget.set(attribute, scaleAttribute(value, factor))
            elif attribute in ("selectionPixmap", "backgroundPixmap", "scrollbarSliderPicture", "scrollbarBackgroundPicture", "scrollbarbackgroundPixmap", "borderColor", "borderWidth", "shadowColor", "shadowOffset", "backgroundGradient", "backgroundGradientSelected",
                               "itemGradient", "itemGradientSelected", "itemGradientMarked", "itemGradientMarkedAndSelected", "foregroundGradient",
                               "foregroundGradientSelected", "scrollbarBorderColor", "scrollbarBorderWidth", "scrollbarGradient"):
                del widget.attrib[attribute]
        if child.tag == "eLabel":
            widget.set("foregroundColor", e2(T.TEXT_2))
            widget.set("backgroundColor", bg)
            widget.set("transparent", "1")
            widget.set("zPosition", "1")
            page.append(widget)
            continue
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
        size = (widget.get("size") or "0,0").split(",")
        tall = len(size) == 2 and size[1].strip(
        ).isdigit() and int(size[1]) >= 3 * 62
        if widget.get("name") == "config" and not widget.get(
                "render") and tall:
            # A settings list: rows and fonts of the HeadE2 settings pages, not the skin's small ones.
            # Only a list with room for rows: a one-line 'config' (EGAMI's softcam choice, a
            # MenuList moved with LEFT / RIGHT) keeps its own row height and
            # font.
            widget.set("itemHeight", "62")
            widget.set("entryFont", f"{FONT_REGULAR};26")
            widget.set("valueFont", f"{FONT_SEMI};26")
            widget.set("itemCornerRadiusSelected", "16")
            widget.attrib.pop("font", None)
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
    widen(page, desktopWidth)
    # Coloured key hints, the same for every skin: one for a StaticText key and one for a
    # Button / Label key, told apart by 'objectTypes', so the image shows the one the screen
    # really has (and none for a key it does not have).  The dot of a StaticText key shows only
    # when the key has a text.
    x = 96
    for colour, code in KEYS:
        for kind in ("StaticText", "Button,Label"):
            types = f"{colour},{kind}"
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
                "zPosition": "1",
                "objectTypes": types}
            if kind == "StaticText":
                dot = SubElement(page,
                                 "widget",
                                 {"source": colour,
                                  "render": "Pixmap",
                                  "pixmap": f"{PLUGIN_PATH}/images/dot_{colour[4:]}.png",
                                  "position": f"{x},1043",
                                  "size": "18,18",
                                  "alphaTest": "blend",
                                  "zPosition": "1",
                                  "objectTypes": types})
                SubElement(dot, "convert", {"type": "ConditionalShowHide"})
                attributes.update(source=colour, render="Label")
            else:
                SubElement(page,
                           "eLabel",
                           {"position": f"{x},1043",
                            "size": "18,18",
                            "backgroundColor": e2(code),
                               "cornerRadius": "9",
                               "objectTypes": types})
                attributes.update(name=colour)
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
