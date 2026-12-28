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
"""Differences between images, in one place.

HeadE2 is written for OpenATV / OE-Alliance.  Images without OpenATV's XML list
templates (OpenPLi and its derivatives) get here what they miss:

- fixSkin(xml): every <widget render="Listbox"> with a <template> becomes a
  <convert type="HeadE2Template">, and the OpenATV-only attributes are renamed
  (horizontalAlignment -> halign, ...) or dropped.  With native templates the
  skin is returned unchanged.
- HeadE2Template: converter that turns the XML template into a
  TemplatedMultiContent template.  Grid lists (listOrientation="grid") are
  shown as rows of cards, with the cursor and its ring drawn by the converter.
- List: Components.Sources.List with the OpenATV methods HeadE2 uses
  (indexNames, updateEntry, goLeft, goRight, goLineUp, ...).
- Small helpers for screens and functions with other names or arguments.

The checks are on what the image has (modules, attributes), not on its name.
"""
import sys
from json import dumps, loads
try:
    # Errors in the HeadE2 log too (the testers send that one).
    from .log import print_exc
except ImportError:
    from traceback import print_exc
from xml.etree.ElementTree import fromstring, tostring


def _moduleExists(module):
    try:
        from importlib.util import find_spec
        return find_spec(module) is not None
    except Exception:
        return False


def _skinTemplates():
    """skin.py turns <template> inside a list widget into XmlMultiContent (OpenATV 7.4 and later).
    OpenATV 7.3 and the images built on it (EGAMI 11) ignore it: the lists stay empty."""
    try:
        import skin
        return hasattr(skin, "loadSkinTemplates")
    except Exception:
        print_exc()
        return False


def _egami():
    """EGAMI (built on an older OpenATV): its lists do not draw HeadE2's XML templates."""
    from os.path import isdir
    if isdir("/usr/lib/enigma2/python/EGAMI"):
        return True
    try:
        from Components.SystemInfo import BoxInfo
        return str(BoxInfo.getItem("distro", "")).lower() == "egami"
    except Exception:
        return False


# OpenATV / OE-Alliance: XML list templates, grid lists, goLeft() & co.
# EGAMI always takes the HeadE2Template lists (drawn by HeadE2 itself, as
# on OpenPLi).
TEMPLATE_CHECK = {
    "XmlMultiContent": _moduleExists("Components.Converter.XmlMultiContent"),
    "skin templates": _skinTemplates(),
    "EGAMI": _egami()}
NATIVE_TEMPLATES = TEMPLATE_CHECK["XmlMultiContent"] and TEMPLATE_CHECK["skin templates"] and not TEMPLATE_CHECK["EGAMI"]


# ---------------------------------------------------------------------------
# Skin
# ---------------------------------------------------------------------------

ATTRIBUTE_NAMES = {
    "horizontalAlignment": "halign",
    "verticalAlignment": "valign",
    "scrollbarForegroundColor": "scrollbarSliderForegroundColor",
    "alphaTest": "alphatest",
}
ATTRIBUTES_DROPPED = {
    "listOrientation",
    "selectionZoom",
    "scrollbarBackgroundColor",
    "scrollbarOffset",
    "entryFont",
    "valueFont",
    # OpenATV screen attribute (no animation): OpenPLi has none.
    "animationMode",
}
# OpenATV 'scale' values -> OpenPLi 'scaleFlags' values.
SCALE_FLAGS = {
    "keepAspect": "scaleKeepAspect",
    "leftTop": "scaleLeftTop",
    "leftCenter": "scaleLeftCenter",
    "leftMiddle": "scaleLeftCenter",
    "leftBottom": "scaleLeftBottom",
    "centerTop": "scaleCenterTop",
    "middleTop": "scaleCenterTop",
    "centerScaled": "scaleCenter",
    "middleScaled": "scaleCenter",
    "centerBottom": "scaleCenterBottom",
    "middleBottom": "scaleCenterBottom",
    "rightTop": "scaleRightTop",
    "rightCenter": "scaleRightCenter",
    "rightMiddle": "scaleRightCenter",
    "rightBottom": "scaleRightBottom",
}


def _pair(value, default=(0, 0)):
    try:
        a, b = value.split(",")
        return int(a), int(b)
    except Exception:
        return default


def _fixAttributes(element):
    for name in list(element.attrib):
        value = element.attrib[name]
        if name in ATTRIBUTES_DROPPED:
            del element.attrib[name]
        elif name in ("backgroundColor", "foregroundColor") and "," in value:
            # OpenATV gradient "#top,#bottom,vertical": OpenPLi takes one
            # colour.
            element.set(name, value.split(",")[0].strip())
        elif name in ATTRIBUTE_NAMES:
            del element.attrib[name]
            element.set(ATTRIBUTE_NAMES[name], value)
        elif name == "scale" and element.tag != "screen":
            if value in ("1", "scale", "on", "true"):
                element.set("scale", "1")
            elif value in ("0", "off", "none", "false"):
                element.set("scale", "0")
            else:
                del element.attrib["scale"]
                element.set("scaleFlags", SCALE_FLAGS.get(value, value))


def _fixListbox(widget, template):
    orientation = widget.get("listOrientation", "vertical")
    width, height = _pair(widget.get("size", "0,0"))
    itemWidth = int(template.get("itemWidth")
                    or widget.get("itemWidth") or width or 1)
    itemHeight = int(template.get("itemHeight")
                     or widget.get("itemHeight") or 1)
    spec = {
        "o": orientation,
        "c": max(1, width // max(1, itemWidth)),
        "w": width,
        "h": height,
        "s": widget.get("selectionDisabled", "0") not in ("1", "true"),
        "t": tostring(template, encoding="unicode"),
    }
    if orientation == "grid":
        # The rows are as wide as the list; the converter draws the ring of
        # the selected card itself.
        spec["r"] = widget.attrib.pop("selectionPixmap", None)
        widget.attrib.pop("itemWidth", None)
    widget.set("itemHeight", str(itemHeight))
    widget.remove(template)
    convert = widget.makeelement("convert", {"type": "HeadE2Template"})
    convert.text = dumps(spec)
    widget.append(convert)


def _walk(element):
    _fixAttributes(element)
    for child in list(element):
        if element.tag == "widget" and child.tag == "template":
            continue
        _walk(child)


def fixSkin(xml):
    """The skin (string) for this image: unchanged where OpenATV's templates exist."""
    if NATIVE_TEMPLATES or not xml:
        return xml
    try:
        root = fromstring(xml)
        # Listboxes first: they still need listOrientation.
        for widget in root.iter("widget"):
            template = widget.find("template")
            if template is not None and widget.get("render") == "Listbox":
                _fixListbox(widget, template)
        _walk(root)
        return tostring(root, encoding="unicode")
    except Exception:
        print("[HeadE2] Error: Unable to adapt a skin to this image.")
        print_exc()
        return xml


# ---------------------------------------------------------------------------
# List source
# ---------------------------------------------------------------------------

from Components.Sources.List import List as _List  # noqa: E402

if NATIVE_TEMPLATES:
    List = _List
else:
    class List(_List):
        """OpenPLi List with the OpenATV extras HeadE2 uses."""

        def __init__(self, list=None, enableWrapAround=None, item_height=25,
                     fonts=None, templateName=None, indexNames=None):
            # Wrap-around on unless the screen turns it off, like OpenATV (eListbox.DefaultWrapAround):
            # LEFT on the first card goes to the last one.
            wrap = True if enableWrapAround is None else bool(enableWrapAround)
            _List.__init__(
                self,
                [] if list is None else list,
                wrap,
                item_height,
                fonts or [])
            self.enableWrapAround = wrap
            try:
                self.indexNames = dict(indexNames or {})
            # OpenATV 7.4+: a read-only property over listIndexNames.
            except AttributeError:
                self.listIndexNames = dict(indexNames or {})

        def updateEntry(self, index, data):
            # OpenATV 7.4+ (EGAMI): List has its own updateEntry, and its modifyEntry calls it
            # (calling modifyEntry here looped for ever).  OpenPLi: only modifyEntry.
            if hasattr(_List, "updateEntry"):
                _List.updateEntry(self, index, data)
            else:
                self.modifyEntry(index, data)

        def enableAutoNavigation(self, enabled):
            pass  # OpenPLi lists never move by themselves.

        def selectionEnabled(self, enabled):
            master = self.master
            if hasattr(master, "setUserSelection"):
                master.setUserSelection(enabled)
                return
            try:
                master.master.instance.setSelectionEnable(enabled)
            except AttributeError:
                pass

        def _go(self, how):
            master = self.master
            if hasattr(master, "headE2Move"):
                master.headE2Move(how)
                return
            count = self.count()
            if not count or master is None:
                return  # List not shown (yet): nothing to move.
            if how in ("pageUp", "pageDown"):
                self.pageUp() if how == "pageUp" else self.pageDown()
                return
            index = self.getIndex() or 0
            new = {
                "left": index -
                1,
                "up": index -
                1,
                "right": index +
                1,
                "down": index +
                1,
                "top": 0,
                "bottom": count -
                1}.get(
                how,
                index)
            if how in (
                "left",
                "right",
                "up",
                    "down") and self.enableWrapAround:
                new %= count
            new = max(0, min(new, count - 1))
            if new != index:
                self.setIndex(new)

        def goLeft(self):
            self._go("left")

        def goRight(self):
            self._go("right")

        def goLineUp(self):
            self._go("up")

        def goLineDown(self):
            self._go("down")

        def goPageUp(self):
            self._go("pageUp")

        def goPageDown(self):
            self._go("pageDown")

        def goTop(self):
            self._go("top")

        def goBottom(self):
            self._go("bottom")

        def moveToIndex(self, index):
            self.setIndex(index)


# ---------------------------------------------------------------------------
# Converter for the XML templates (images without XmlMultiContent)
# ---------------------------------------------------------------------------

if not NATIVE_TEMPLATES:
    from enigma import (BT_HALIGN_CENTER, BT_HALIGN_LEFT, BT_HALIGN_RIGHT,
                        BT_KEEP_ASPECT_RATIO, BT_SCALE, BT_VALIGN_BOTTOM,
                        BT_VALIGN_CENTER, BT_VALIGN_TOP, eListbox,
                        eListboxPythonMultiContent, gFont)

    from Components.Converter.StringList import StringList
    from Components.Converter.TemplatedMultiContent import TemplatedMultiContent
    from Components.Renderer.Listbox import Listbox

    _KEEP = BT_SCALE | BT_KEEP_ASPECT_RATIO
    PIXMAP_SCALE = {
        "none": 0, "off": 0, "0": 0,
        "scale": BT_SCALE, "1": BT_SCALE, "on": BT_SCALE,
        "keepAspect": _KEEP, "scaleKeepAspect": _KEEP,
        "leftTop": _KEEP | BT_HALIGN_LEFT | BT_VALIGN_TOP,
        "leftCenter": _KEEP | BT_HALIGN_LEFT | BT_VALIGN_CENTER,
        "leftMiddle": _KEEP | BT_HALIGN_LEFT | BT_VALIGN_CENTER,
        "leftBottom": _KEEP | BT_HALIGN_LEFT | BT_VALIGN_BOTTOM,
        "centerTop": _KEEP | BT_HALIGN_CENTER | BT_VALIGN_TOP,
        "centerScaled": _KEEP | BT_HALIGN_CENTER | BT_VALIGN_CENTER,
        "middleScaled": _KEEP | BT_HALIGN_CENTER | BT_VALIGN_CENTER,
        "centerBottom": _KEEP | BT_HALIGN_CENTER | BT_VALIGN_BOTTOM,
        "rightTop": _KEEP | BT_HALIGN_RIGHT | BT_VALIGN_TOP,
        "rightCenter": _KEEP | BT_HALIGN_RIGHT | BT_VALIGN_CENTER,
        "rightBottom": _KEEP | BT_HALIGN_RIGHT | BT_VALIGN_BOTTOM,
    }
    # Same defaults as OpenATV's TemplateParser: left, top, no wrap.
    HALIGN = {"left": 1, "center": 4, "right": 2, "block": 8}
    VALIGN = {"top": 0, "center": 16, "middle": 16, "bottom": 32}
    WRAP = {"wrap": 64, "on": 64, "1": 64, "ellipsis": 128}
    COLOR_KINDS = (("foregroundColor", "foregroundColorSelected"),
                   ("backgroundColor", "backgroundColorSelected"))

    def _color(value):
        if value is None:
            return None
        try:
            from skin import parseColor
            return parseColor(value).argb()
        except Exception:
            print(
                f"[HeadE2] Error: Unknown colour '{value}' in a list template.")
            return None

    def _templateColor(index):
        return 0xFF000000 | index

    class HeadE2Template(TemplatedMultiContent):
        """TemplatedMultiContent built from an OpenATV XML template.

        args: JSON from fixSkin(): o orientation (vertical, horizontal, grid),
        c columns, w/h list size, s selection shown, r ring of the selected
        card (grid), t the <template> element.
        """

        def __init__(self, args):
            StringList.__init__(self, args)
            spec = loads(args)
            self.orientationName = spec.get("o", "vertical")
            self.grid = self.orientationName == "grid"
            self.cols = max(1, int(spec.get("c", 1))) if self.grid else 1
            self.listSize = (int(spec.get("w", 0)), int(spec.get("h", 0)))
            self.baseSelection = bool(spec.get("s", True))
            self.userSelection = True
            self.ringPath = spec.get("r")
            self.ring = None
            root = fromstring(spec["t"])
            self.itemWidth = int(root.get("itemWidth", 0) or 0)
            self.itemHeight = int(root.get("itemHeight", 0) or 0)
            fonts = []
            for font in (root.get("fonts") or "").split(","):
                if ";" in font:
                    family, size = font.rsplit(";", 1)
                    fonts.append(gFont(family.strip(), int(size)))
            self.modes = {}
            modeElements = root.findall("mode") or [root]
            for mode in modeElements:
                name = mode.get(
                    "name", "default") if mode is not root else "default"
                self.modes[name] = [
                    (item.tag, dict(
                        item.attrib)) for item in mode if item.tag in (
                        "pixmap", "text", "rectangle")]
            self.template = {
                "fonts": fonts,
                "itemHeight": self.itemHeight,
                "template": []}
            self.scale = None
            self.active_style = None
            self.orientations = {"orHorizontal": eListbox.orHorizontal,
                                 "orVertical": eListbox.orVertical}
            self.selectionEnabled = self.baseSelection and not self.grid
            self.scrollbarMode = "showOnDemand"
            # (stride of the item data, colour slots), grid only.
            self.layout = None
            self.plan = []  # Colour slots of the active mode, grid only.
            self.cursor = 0
            self.rows = []
            self.moving = False

        # Template ---------------------------------------------------------

        def indexOf(self, value):
            if value is None:
                return None
            value = value.strip()
            if value.lstrip("-+").isdigit():
                return int(value)
            names = getattr(self.source, "indexNames", None) or {}
            return names.get(value)

        def colorSpec(self, value):
            """('index', n) for '+Name' (colour from the item data), ('value', argb) or None."""
            if value is None:
                return None
            if value.startswith("+"):
                index = self.indexOf(value[1:])
                return ("index", index) if index is not None else None
            color = _color(value)
            return ("value", color) if color is not None else None

        def ensureLayout(self):
            if self.layout is not None:
                return
            stride, slots = 0, 0
            for items in self.modes.values():
                count = 0
                for tag, attrib in items:
                    index = self.indexOf(attrib.get("index"))
                    if index is not None:
                        stride = max(stride, index + 1)
                    for kinds in COLOR_KINDS:
                        for kind in kinds:
                            spec = self.colorSpec(attrib.get(kind))
                            if spec and spec[0] == "index":
                                stride = max(stride, spec[1] + 1)
                        if attrib.get(
                                kinds[0]) is not None or attrib.get(
                                kinds[1]) is not None:
                            count += 1
                slots = max(slots, count)
            self.layout = (stride, slots)

        def currentMode(self):
            style = getattr(self.source, "style", None) or "default"
            mode = self.modes.get(style)
            if mode is None:
                mode = self.modes.get("default") or next(
                    iter(self.modes.values()), [])
            return style, mode

        def entries(self, mode, column=0):
            """MultiContent tuples of one template (one card when column is given)."""
            template = []
            stride, slots = self.layout if self.grid else (0, 0)
            cell = stride + 2 + slots  # data, ring, "present" marker, colours
            offset = column * cell
            dx = column * self.itemWidth
            plan = []
            if self.grid:
                if self.ring is None and self.ringPath:
                    try:
                        from Tools.LoadPixmap import LoadPixmap
                        self.ring = LoadPixmap(self.ringPath)
                    except Exception:
                        print_exc()
                template.append(
                    (eListboxPythonMultiContent.TYPE_PIXMAP_ALPHABLEND,
                     dx,
                     0,
                     self.itemWidth,
                     self.itemHeight,
                     offset + stride,
                     None,
                     None,
                     BT_SCALE))
            for tag, attrib in mode:
                x, y = _pair(attrib.get("position", "0,0"))
                w, h = _pair(attrib.get("size", "0,0"))
                x += dx
                index = self.indexOf(attrib.get("index"))
                colors = []
                for normal, selected in COLOR_KINDS:
                    normalSpec = self.colorSpec(attrib.get(normal))
                    selectedSpec = self.colorSpec(
                        attrib.get(selected)) or normalSpec
                    if attrib.get(normal) is None and attrib.get(
                            selected) is None:
                        colors += [None, None]
                    elif self.grid:
                        # The cursor is drawn by the converter: one slot per colour,
                        # filled with the normal or the selected value of each
                        # card.
                        slot = offset + stride + 2 + len(plan)
                        plan.append((normalSpec, selectedSpec))
                        colors += [_templateColor(slot), _templateColor(slot)]
                    else:
                        colors += [self.flatColor(normalSpec),
                                   self.flatColor(selectedSpec)]
                radius = int(
                    attrib.get(
                        "cornerRadius",
                        "0").split(";")[0] or 0)
                if tag == "pixmap":
                    if index is None:
                        continue
                    alpha = attrib.get("alpha", "")
                    kind = eListboxPythonMultiContent.TYPE_PIXMAP_ALPHABLEND if alpha == "blend" else \
                        eListboxPythonMultiContent.TYPE_PIXMAP_ALPHATEST if alpha == "test" else \
                        eListboxPythonMultiContent.TYPE_PIXMAP
                    flags = PIXMAP_SCALE.get(
                        attrib.get(
                            "scale",
                            "off"),
                        _KEEP | BT_HALIGN_CENTER | BT_VALIGN_CENTER)
                    template.append(
                        (kind, x, y, w, h, offset + index, colors[2], colors[3], flags))
                    continue
                if tag == "rectangle":
                    # A text without text: background colour and rounded
                    # corners.
                    text = offset + stride + 1 if self.grid else ""
                    flags = 0
                    font = 0
                    colors[0] = colors[1] = None
                else:
                    if index is None:
                        literal = attrib.get("text")
                        if literal is None:
                            continue
                        text = literal
                    else:
                        text = offset + index
                    flags = HALIGN.get(attrib.get("horizontalAlignment"), 1) + \
                        VALIGN.get(attrib.get("verticalAlignment"), 0) + \
                        WRAP.get(attrib.get("wrap"), 0)
                    font = int(attrib.get("font", "0") or 0)
                template.append(
                    (eListboxPythonMultiContent.TYPE_TEXT,
                     x,
                     y,
                     w,
                     h,
                     font,
                     flags,
                     text,
                     colors[0],
                        colors[1],
                        colors[2],
                        colors[3],
                        None,
                        None,
                        radius,
                        15 if radius else 0))
            return template, plan

        def flatColor(self, spec):
            if spec is None:
                return None
            return _templateColor(spec[1]) if spec[0] == "index" else spec[1]

        def buildTemplate(self, mode):
            if not self.grid:
                return self.entries(mode)[0]
            self.ensureLayout()
            template = []
            for column in range(self.cols):
                entries, plan = self.entries(mode, column)
                template += entries
                if column == 0:
                    self.plan = plan
            return template

        def setTemplate(self):
            if not self.source:
                return
            style, mode = self.currentMode()
            if style == self.active_style and self.template["template"]:
                return
            template = self.buildTemplate(mode)
            self.template["template"] = template
            itemheight = self.itemHeight
            itemwidth = self.itemWidth if self.orientationName == "horizontal" else None
            if self.scale is not None and (
                    self.scale[0][0] != self.scale[0][1] or self.scale[1][0] != self.scale[1][1]):
                template, itemheight, itemwidth, fonts = self.scaleTemplate(
                    template, itemheight, itemwidth)
                for index, font in enumerate(fonts):
                    self.content.setFont(index, font)
            self.content.setTemplate(template)
            if itemwidth is not None:
                self.content.setOrientation(eListbox.orHorizontal)
                self.content.setItemWidth(int(itemwidth))
            self.content.setItemHeight(int(itemheight))
            self.selectionEnabled = self.baseSelection and self.userSelection and not self.grid
            changedStyle = self.active_style is not None
            self.active_style = style
            if self.grid and changedStyle:
                # The colour slots belong to the mode.
                self.buildRows()
                self.content.setList(self.rows)

        # Data -------------------------------------------------------------

        def changed(self, what):
            try:
                self._changed(what)
            except Exception:
                print_exc()  # In the HeadE2 log, then as before.
                raise

        def _changed(self, what):
            if not self.content:
                self.content = eListboxPythonMultiContent()
                for index, font in enumerate(self.template["fonts"]):
                    self.content.setFont(index, font)
            if what[0] == self.CHANGED_SPECIFIC and what[1] == "style":
                pass
            elif self.source:
                if self.scale is None and isinstance(
                    self.master,
                    Listbox) and (
                    scale := getattr(
                        self.master,
                        "scale",
                        None)):
                    self.scale = scale
                    self.active_style = None
                if self.grid:
                    self.ensureLayout()
                    if not self.template["template"]:
                        self.buildTemplate(self.currentMode()[1])
                    self.buildRows()
                    self.content.setList(self.rows)
                else:
                    self.content.setList(self.source.list)
            self.setTemplate()
            self.downstream_elements.changed(what)

        def items(self):
            return self.source.list if self.source is not None else []

        def cellData(self, index):
            stride, slots = self.layout
            items = self.items()
            if index >= len(items):
                return [None] * (stride + 2 + slots)
            item = items[index]
            data = list(item[:stride]) + [None] * max(0, stride - len(item))
            selected = index == self.cursor and self.userSelection
            data.append(self.ring if selected else None)
            data.append("")
            for normal, chosen in self.plan:
                spec = chosen if selected else normal
                if spec is None:
                    data.append(None)
                elif spec[0] == "value":
                    data.append(spec[1])
                else:
                    data.append(item[spec[1]] if spec[1] < len(item) else None)
            data += [None] * (slots - len(self.plan))
            return data

        def rowData(self, row):
            data = []
            for column in range(self.cols):
                data += self.cellData(row * self.cols + column)
            return tuple(data)

        def buildRows(self):
            count = len(self.items())
            if self.cursor >= count:
                self.cursor = max(0, count - 1)
            self.rows = [
                self.rowData(row) for row in range(
                    (count + self.cols - 1) // self.cols)]

        def refreshRow(self, row):
            if 0 <= row < len(self.rows):
                self.rows[row] = self.rowData(row)
                self.content.invalidateEntry(row)

        def entry_changed(self, index):
            if self.grid:
                self.refreshRow(index // self.cols)
            elif self.content:
                self.content.invalidateEntry(index)

        # Selection --------------------------------------------------------

        def moveCursor(self, index, scroll=True):
            count = len(self.items())
            if not count:
                self.cursor = 0
                return
            index = max(0, min(int(index), count - 1))
            old, self.cursor = self.cursor, index
            for row in {old // self.cols, index // self.cols}:
                self.refreshRow(row)
            if scroll and self.master is not None:
                self.moving = True
                try:
                    self.master.index = index // self.cols
                finally:
                    self.moving = False

        def selectionChanged(self, index):
            if self.grid:
                if self.moving:
                    return
                # The listbox moved by itself: same column, new row.
                self.moveCursor(
                    index *
                    self.cols +
                    self.cursor %
                    self.cols,
                    scroll=False)
                self.source.selectionChanged(self.cursor)
                return
            self.source.selectionChanged(index)

        def getIndex(self):
            if self.grid:
                return self.cursor
            return self.master.index if self.master is not None else None

        def setIndex(self, index):
            if self.grid:
                self.moveCursor(index)
            elif self.master is not None:
                self.master.index = index

        index = property(getIndex, setIndex)

        def getCurrent(self):
            items = self.items()
            index = self.index
            if index is None or not 0 <= index < len(items):
                return None
            return items[index]

        current = property(getCurrent)

        def setUserSelection(self, enabled):
            self.userSelection = bool(enabled)
            if self.grid:
                self.refreshRow(self.cursor // self.cols)
                return
            self.selectionEnabled = self.baseSelection and self.userSelection
            if self.master is not None:
                self.master.selection_enabled = self.selectionEnabled

        def pageSize(self):
            width, height = self.listSize
            if self.orientationName == "horizontal":
                return max(1, width // max(1, self.itemWidth))
            rows = max(1, height // max(1, self.itemHeight))
            return rows * self.cols

        def headE2Move(self, how):
            count = len(self.items())
            if not count or self.source is None:
                return
            index = self.index or 0
            step = self.cols if self.grid else 1
            if how == "left":
                new = index - 1
            elif how == "right":
                new = index + 1
            elif how == "up":
                new = index - step
            elif how == "down":
                new = index + step
                if self.grid and new >= count:
                    # Last row shorter than the others: its last card.
                    new = count - \
                        1 if (count - 1) // self.cols > index // self.cols else index
            elif how == "pageUp":
                new = index - self.pageSize()
            elif how == "pageDown":
                new = index + self.pageSize()
            elif how == "top":
                new = 0
            elif how == "bottom":
                new = count - 1
            else:
                return
            if getattr(
                self.source,
                "enableWrapAround",
                True) and how in (
                ("left",
                 "right") if self.grid else (
                    "left",
                    "right",
                    "up",
                    "down")):
                # As on OpenATV: LEFT on the first card goes to the last one
                # (grids: LEFT / RIGHT only).
                new %= count
            new = max(0, min(new, count - 1))
            if new != index:
                self.source.setIndex(new)

    # The skin engine imports converters by name from Components.Converter, with
    # __import__ and getattr: the module must also be an attribute of the
    # package.
    def _register():
        import Components.Converter as package
        module = sys.modules[__name__]
        sys.modules["Components.Converter.HeadE2Template"] = module
        setattr(package, "HeadE2Template", module)

    _register()


# ---------------------------------------------------------------------------
# Key maps
# ---------------------------------------------------------------------------

from Components.ActionMap import ActionMap as _ActionMap  # noqa: E402

# OpenATV action -> (OpenPLi context, OpenPLi action) of the same key.
KEY_ALIASES = {
    "InfoPressed": ("InfobarEPGActions", "showEventInfo"),  # INFO
    "EPGPressed": ("InfobarEPGActions", "showEventInfoSingleEPG"),  # EPG
    "chplus": ("NavigationActions", "pageUp"),  # CH+
    "chminus": ("NavigationActions", "pageDown"),  # CH-
}

if NATIVE_TEMPLATES:
    ActionMap = _ActionMap
else:
    class ActionMap(_ActionMap):
        """ActionMap that also answers to OpenPLi's names of the same keys."""

        def __init__(self, contexts=None, actions=None, prio=0):
            contexts = list(contexts or [])
            actions = dict(actions or {})
            for name, (context, alias) in KEY_ALIASES.items():
                if name in actions and alias not in actions:
                    actions[alias] = actions[name]
                    if context not in contexts:
                        contexts.append(context)
            _ActionMap.__init__(self, contexts, actions, prio)


# ---------------------------------------------------------------------------
# MultiContent
# ---------------------------------------------------------------------------

def MultiContentEntryText(**kwargs):
    """OpenATV takes cornerRadius/cornerEdges, OpenPLi corner_radius/corner_edges."""
    from Components.MultiContent import MultiContentEntryText as entry
    try:
        return entry(**kwargs)
    except TypeError:
        for atv, pli in (("cornerRadius", "corner_radius"),
                         ("cornerEdges", "corner_edges")):
            if atv in kwargs:
                kwargs[pli] = kwargs.pop(atv)
        return entry(**kwargs)


# ---------------------------------------------------------------------------
# Services
# ---------------------------------------------------------------------------

def serviceRefAppendPath(ref, path):
    try:
        from ServiceReference import serviceRefAppendPath as append
        return append(ref, path)
    except ImportError:
        # OpenPLi: no copy constructor, only eServiceReference(string).
        from enigma import eServiceReference
        new = eServiceReference(
            ref if isinstance(
                ref, str) else ref.toString())
        new.setPath(new.getPath() + path)
        return new


def serviceTypesRef(radio=False):
    """Reference of every TV (or radio) service, without ORDER BY."""
    try:
        import ServiceReference as SR
        return SR.service_types_radio_ref if radio else SR.service_types_tv_ref
    except (ImportError, AttributeError):
        pass
    from enigma import eServiceReference
    from Screens import ChannelSelection as CS
    return eServiceReference(
        CS.service_types_radio if radio else CS.service_types_tv)


def listTypesRef(servicelist, radio=False):
    """The channel list's service types reference (OpenATV keeps it on the list)."""
    ref = getattr(servicelist, "service_types_ref", None)
    return ref if ref is not None else serviceTypesRef(radio)


def bouquetRoot(radio=False):
    """Root of the bouquets (multibouquet) or the favourites (single bouquet)."""
    from enigma import eServiceReference
    from Components.config import config
    from Screens import ChannelSelection as CS
    multibouquet = config.usage.multibouquet.value
    name = ("multibouquet_" if multibouquet else "singlebouquet_") + \
        ("radio_ref" if radio else "tv_ref")
    if hasattr(CS, name):
        return eServiceReference(getattr(CS, name))
    kind = "radio" if radio else "tv"
    if multibouquet:
        query = f'FROM BOUQUET "bouquets.{kind}" ORDER BY bouquet'
    else:
        query = f'FROM BOUQUET "userbouquet.favourites.{kind}" ORDER BY bouquet'
    return eServiceReference(f"1:7:{2 if radio else 1}:0:0:0:0:0:0:0:{query}")


def resumePoints():
    """Resume points of the recordings: {service reference string: [lru, position, length]}."""
    try:
        from Screens.InfoBarGenerics import resumePointCache
        return resumePointCache
    except ImportError:
        pass
    try:
        from Screens.InfoBarGenerics import resumePointsInstance
        return resumePointsInstance.resumePointCache
    except ImportError:
        return {}


# ---------------------------------------------------------------------------
# Timers
# ---------------------------------------------------------------------------

def parseEvent(event, zap=False):
    from RecordTimer import parseEvent as parse
    try:
        return parse(event, isZapTimer=zap)
    except TypeError:
        return parse(event)


def timerEditScreen():
    """Timer editor: both answer (True, timer) or (False, ...)."""
    try:
        from Screens.Timers import RecordTimerEdit
        return RecordTimerEdit
    except ImportError:
        from Screens.TimerEntry import TimerEntry
        return TimerEntry


# ---------------------------------------------------------------------------
# Other screens
# ---------------------------------------------------------------------------

def openPackageAction(session, mode, callback):
    """Remove, download or update plugins.  mode: MODE_REMOVE, MODE_INSTALL, MODE_UPDATE."""
    try:
        from Screens.PluginBrowser import PackageAction
        session.openWithCallback(
            callback, PackageAction, getattr(
                PackageAction, mode))
        return
    except ImportError:
        pass
    if mode == "MODE_UPDATE":
        from Screens.SoftwareUpdate import UpdatePlugin
        session.openWithCallback(callback, UpdatePlugin)
        return
    from Screens.PluginBrowser import PluginDownloadBrowser
    session.openWithCallback(
        callback,
        PluginDownloadBrowser,
        PluginDownloadBrowser.REMOVE if mode == "MODE_REMOVE" else PluginDownloadBrowser.DOWNLOAD)


def openVideoSettings(session):
    try:
        from Screens.VideoMode import VideoSetup
        session.open(VideoSetup)
    except ImportError:
        from Plugins.SystemPlugins.Videomode.plugin import VideoSetup
        from Plugins.SystemPlugins.Videomode.VideoHardware import video_hw
        session.open(VideoSetup, video_hw)


def hasSubservices(session):
    try:
        service = session.nav.getCurrentService()
        subservices = service and service.subServices()
        return bool(subservices and subservices.getNumberOfSubservices() > 0)
    except Exception:
        return False


def callInfoBar(infobar, *names):
    """Runs the first of these InfoBar functions the image has.  True if one ran."""
    for name in names:
        function = getattr(infobar, name, None)
        if callable(function):
            function()
            return True
    return False


def openMediaPlayer(session, infobar):
    if callInfoBar(infobar, "showMediaPlayer"):
        return
    try:
        from Plugins.Extensions.MediaPlayer.plugin import MediaPlayer
        session.open(MediaPlayer)
    except ImportError:
        print("[HeadE2] Warning: MediaPlayer is not installed.")


def toggleAspectRatio(session, infobar):
    """OpenATV: InfoBar.toggleAspectRatio().  OpenPLi: the next 16:9 policy, as its VMODE key."""
    if callInfoBar(infobar, "toggleAspectRatio"):
        return
    from Components.config import config
    try:
        config.av.policy_169.selectNext()
        config.av.policy_169.save()
    except Exception:
        callInfoBar(infobar, "vmodeSelection")


def openSleepTimer(session, infobar):
    if callInfoBar(infobar, "openSleepTimer"):
        return
    from Screens.SleepTimerEdit import SleepTimerEdit
    session.open(SleepTimerEdit)


def openClassicGuide(infobar):
    callInfoBar(infobar, "EPGPressed", "showSingleEPG", "showDefaultEPG")


def openServiceInformation(session):
    try:
        from Screens.Information import InformationService
        session.open(InformationService)
    except ImportError:
        from Screens.ServiceInfo import ServiceInfo
        session.open(ServiceInfo)
