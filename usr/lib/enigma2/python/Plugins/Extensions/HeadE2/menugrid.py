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
"""Every menu of menu.xml shown as a grid of cards.

HeadE2MenuGrid inherits the whole logic of the enigma2 Menu screen (menu.xml
items, conditions, plugin entries, PIN protection, sorting) and changes only
the look.  Sub-menus are opened by Menu with self.__class__, so every level
below the first one is a card grid too.
"""
from .theme import themedImagePath, FONT_BOLD, FONT_REGULAR, FONT_SEMI, accent, accentImagePath, e2, iconPath, loadPixmap, registerFonts
from . import theme as T
from .ui import footer, header
from .home import resolutionName
from . import _
from .compat import fixSkin
from .log import print_exc

from Components.ActionMap import HelpableActionMap
EGAMI_MENU = False
try:
    # OpenATV / OE-Alliance.
    from Screens.Menu import MENU_DESCRIPTION, MENU_IMAGE, MENU_KEY, MENU_MODULE, MENU_TEXT, MENU_WEIGHT, MenuHorizontal, WIDGET_DESCRIPTION, WIDGET_TEXT, findMenu
    NATIVE_MENU = True
except ImportError:
    NATIVE_MENU = False
    from .compat import NATIVE_TEMPLATES, TEMPLATE_CHECK
    if TEMPLATE_CHECK.get("EGAMI"):
        # EGAMI: the OpenATV Menu of before MenuHorizontal (same columns, setMenuList, findMenu).
        # HeadE2MenuGridEgami makes it a card grid; the cards are drawn by
        # HeadE2 (HeadE2Template).
        try:
            from Screens.Menu import MENU_DESCRIPTION, MENU_IMAGE, MENU_KEY, MENU_MODULE, MENU_TEXT, MENU_WEIGHT, WIDGET_DESCRIPTION, WIDGET_TEXT, findMenu
            from Screens.Menu import Menu as MenuHorizontal
            EGAMI_MENU = True
        except ImportError:
            MenuHorizontal = None
    elif NATIVE_TEMPLATES:
        # Older OpenATV (7.x): no grid menu, the classic menus are used
        # instead.
        MenuHorizontal = None
    else:
        # OpenPLi: classic Menu, menu.xml read here (see HeadE2MenuGridPli).
        from Screens.Menu import Menu as MenuHorizontal


def buildSkin():
    T.applyTheme()
    a = e2(accent())
    keys = footer([("OK", _("open")), ("EXIT", _("back")),
                  ("1–9", _("go to entry")), ("MENU", _("OSD settings"))])
    ring = accentImagePath(f"ring_menu_{resolutionName()}")
    modes = ""
    # Menu.setStyle() picks one of these from config.usage.menuEntryStyle.
    for mode in ("default", "text", "number", "image", "both"):
        modes += f"""
                <mode name="{mode}">
                    <pixmap index="8" position="8,8" size="320,232" alpha="blend" scale="scale" />
                    <pixmap index="Image" position="36,34" size="68,68" alpha="blend" scale="scale" />
                    <text index="Text" position="36,120" size="268,64" font="0" verticalAlignment="top" wrap="on" foregroundColor="{e2(T.TEXT)}" foregroundColorSelected="{e2(T.TEXT)}" />
                    <text index="Description" position="36,186" size="268,44" font="1" verticalAlignment="top" wrap="ellipsis" foregroundColor="{e2(T.TEXT_3)}" foregroundColorSelected="{e2(T.TEXT_2)}" />
                </mode>"""
    return f"""
    <screen name="HeadE2MenuGrid" position="0,0" size="1920,1080" flags="wfNoBorder" backgroundColor="{e2(T.BG)}" ignoreWidgets="menuimage" resolution="1920,1080">
        {header()}
        <widget name="current" position="96,182" size="1100,56" font="{FONT_BOLD};44" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="1" />
        <widget source="description" render="Label" position="96,238" size="1700,40" font="{FONT_REGULAR};24" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="1" />
        <widget source="menu" render="Listbox" position="80,292" size="1760,744" listOrientation="grid" itemWidth="336" itemHeight="248" backgroundColor="{e2(T.BG)}" backgroundColorSelected="{e2(T.BG)}" selectionPixmap="{ring}" scrollbarMode="showOnDemand" scrollbarWidth="6" scrollbarForegroundColor="{a}" scrollbarBackgroundColor="{e2(T.TRACK)}" scrollbarOffset="4" zPosition="1">
            <template name="Default" fonts="{FONT_SEMI};25,{FONT_REGULAR};19" itemWidth="336" itemHeight="248">{modes}
            </template>
        </widget>
        {keys}
    </screen>"""


class MenuGridActions:
    """HeadE2 screens for some menu.xml items, for both versions of the grid."""

    def headE2Action(self, key):
        """menu.xml items that open a screen HeadE2 has its own version of."""
        from .hooks import hookManager
        from .settings import cfg
        infobar = hookManager.infobar
        if not cfg.enabled.value or infobar is None:
            return None
        if key == "plugin_selection" and cfg.pluginKey.value:
            return hookManager.onPlugins
        if key == "movie_selection" and cfg.recordingsKey.value:
            from .recordings import HeadE2Recordings
            return lambda: self.session.openWithCallback(
                self.headE2Closed, HeadE2Recordings, infobar)
        if key == "timer_edit" and cfg.timersKey.value:
            from .timers import HeadE2Timers
            return lambda: self.session.openWithCallback(
                self.headE2Closed, HeadE2Timers)
        return None

    def headE2Closed(self, result=None):
        """A recording to play or a classic list to open: close the menus first, then run it."""
        if result and result != "zapped":
            from .hooks import hookManager
            self.close(True)
            hookManager.runLater(result)


class HeadE2MenuGrid(MenuGridActions, MenuHorizontal or object):
    def __init__(self, session, parentMenu, PluginLanguageDomain=None):
        from Components.Label import Label
        registerFonts()
        self.skin = fixSkin(buildSkin())
        self.cardBackground = loadPixmap(themedImagePath("card_menu"))
        MenuHorizontal.__init__(
            self, session, parentMenu, PluginLanguageDomain)
        self.skinName = ["HeadE2MenuGrid"]
        self["current"] = Label("")
        self["navigationActions"] = HelpableActionMap(self, ["NavigationActions"], {
            "up": (self.keyUp, _("Move up a row")),
            "down": (self.keyDown, _("Move down a row")),
            "left": (self.keyLeft, _("Move left a item")),
            "right": (self.keyRight, _("Move right a item")),
            "first": (self.keyFirst, _("Move to first item")),
            "last": (self.keyLast, _("Move to last item")),
            "top": (self.keyTop, _("Move to the first item")),
            "bottom": (self.keyBottom, _("Move to the last item")),
            "pageUp": (self.keyPageUp, _("Move up a screen")),
            "pageDown": (self.keyPageDown, _("Move down a screen"))
        }, prio=0, description=_("Menu Navigation Actions"))

    def getMenuEntryImage(self, key, lastKey):
        return loadPixmap(iconPath(key, "chips"))

    def setMenuList(self, menuList):
        # Same columns as Menu.setMenuList plus the card background at index 8.
        menu = []
        for number, entry in enumerate(menuList, start=1):
            menu.append(
                (entry[MENU_TEXT],
                 entry[MENU_IMAGE],
                    str(number),
                    entry[MENU_TEXT],
                    entry[MENU_DESCRIPTION],
                    entry[MENU_KEY],
                    entry[MENU_WEIGHT],
                    self.headE2Action(
                    entry[MENU_KEY]) or entry[MENU_MODULE],
                    self.cardBackground))
        self["menu"].setList(menu)

    def selectionChanged(self):
        current = self["menu"].getCurrent()
        if current:
            if "current" in self:
                self["current"].setText(current[WIDGET_TEXT])
            self["description"].setText(current[WIDGET_DESCRIPTION])
            if self.sortMode:
                self["key_yellow"].setText(
                    _("Show") if self.subMenuSort.getConfigValue(
                        current[5], "hidden") else _("Hide"))
            else:
                self["key_yellow"].setText("")


if not NATIVE_MENU and not EGAMI_MENU and MenuHorizontal is not None:
    from Components.ActionMap import ActionMap
    from Components.Label import Label
    from Components.Sources.StaticText import StaticText
    from Screens.Menu import Menu, mdom
    from Tools.BoundFunction import boundFunction

    from .compat import List

    def findMenu(key):  # noqa: F811 - OpenPLi has none
        for menu in mdom.getroot().iter("menu"):
            if menu.get("key") == key:
                return menu
        return None

    class HeadE2MenuGridPli(MenuGridActions, Menu):
        """The same card grid on OpenPLi's Menu: menu.xml items, conditions, plugins,
        PIN protection and sorting stay those of the image."""

        def __init__(self, session, parentMenu, PluginLanguageDomain=None):
            registerFonts()
            self.skin = fixSkin(buildSkin())
            self.cardBackground = loadPixmap(themedImagePath("card_menu"))
            Menu.__init__(self, session, parentMenu, PluginLanguageDomain)
            self.skinName = ["HeadE2MenuGrid"]
            self["current"] = Label("")
            if "description" not in self:
                self["description"] = StaticText("")
            self["navigationActions"] = ActionMap(["DirectionActions"], {
                "up": lambda: self["menu"].goLineUp(),
                "down": lambda: self["menu"].goLineDown(),
                "left": lambda: self["menu"].goLeft(),
                "right": lambda: self["menu"].goRight(),
            }, prio=-1)
            self["menu"].onSelectionChanged.append(self.selectionChanged)
            self.onLayoutFinish.append(self.selectionChanged)

        def createMenuList(self, showNumericHelp=False):
            if not getattr(self["menu"], "indexNames", None):
                self["menu"] = List(
                    [],
                    indexNames={
                        "Text": 0,
                        "Description": 4,
                        "Image": 6})
            Menu.createMenuList(self, showNumericHelp)
            # Same first columns as Menu (text, function, key, weight, description,
            # image), then the HeadE2 icon, the number and the card background.
            self.list = [
                self.card(
                    entry, number) for number, entry in enumerate(
                    self.list, start=1)]
            self["menu"].setList(self.list)

        def card(self, entry, number):
            entry = tuple(entry) + (None,) * max(0, 6 - len(entry))
            text, function, key, weight, description, image = entry[:6]
            function = self.headE2Action(key) or self.subMenu(function)
            icon = loadPixmap(iconPath(key, "chips")) if key else None
            return (
                text,
                function,
                key,
                weight,
                description or "",
                image,
                icon,
                str(number),
                self.cardBackground)

        def subMenu(self, function):
            """Menu opens its sub-menus with Menu itself: here they are card grids too."""
            if isinstance(function, boundFunction) and len(
                    function.args) > 1 and function.args[1] is Menu:
                args = list(function.args)
                args[1] = self.__class__
                return boundFunction(function.fnc, *args, **function.kwargs)
            return function

        def selectionChanged(self):
            current = self["menu"].getCurrent()
            self["current"].setText(current[0] if current else "")
            self["description"].setText(
                current[4] if current and current[4] else "")

    HeadE2MenuGrid = HeadE2MenuGridPli  # noqa: F811


if EGAMI_MENU:
    from Components.ActionMap import ActionMap
    from Components.Label import Label
    from Components.Sources.StaticText import StaticText
    from Tools.BoundFunction import boundFunction

    from .compat import List

    class HeadE2MenuGridEgami(MenuGridActions, MenuHorizontal):
        """The card grid on EGAMI's Menu (OpenATV's of before MenuHorizontal): menu.xml items,
        conditions, plugins, PIN protection and sorting stay those of the image."""

        INDEX_NAMES = {
            "NumberText": 0,
            "Image": 1,
            "Number": 2,
            "Text": 3,
            "Description": 4,
            "Key": 5,
            "Weight": 6}

        def __init__(self, session, parentMenu, PluginLanguageDomain=None):
            registerFonts()
            self.skin = fixSkin(buildSkin())
            self.cardBackground = loadPixmap(themedImagePath("card_menu"))
            MenuHorizontal.__init__(
                self, session, parentMenu, PluginLanguageDomain)
            self.skinName = ["HeadE2MenuGrid"]
            self["current"] = Label("")
            if "description" not in self:
                self["description"] = StaticText("")
            self["navigationActions"] = ActionMap(["DirectionActions"], {
                "up": lambda: self["menu"].goLineUp(),
                "down": lambda: self["menu"].goLineDown(),
                "left": lambda: self["menu"].goLeft(),
                "right": lambda: self["menu"].goRight(),
            }, prio=-1)
            self.onLayoutFinish.append(self.selectionChanged)

        def headE2List(self):
            """The menu list as HeadE2's List (HeadE2Template draws it): once, before the first fill."""
            if not isinstance(self.get("menu"), List):
                menu = List([], indexNames=self.INDEX_NAMES)
                menu.onSelectionChanged.append(self.selectionChanged)
                self["menu"] = menu

        def createMenuList(self, *args, **kwargs):
            self.headE2List()
            return MenuHorizontal.createMenuList(self, *args, **kwargs)

        def getMenuEntryImage(self, key, *args):
            return loadPixmap(iconPath(key, "chips"))

        def setMenuList(self, menuList):
            # Same columns as Menu.setMenuList plus the card background at
            # index 8.
            self.headE2List()
            menu = []
            for number, entry in enumerate(menuList, start=1):
                menu.append(
                    (entry[MENU_TEXT],
                     entry[MENU_IMAGE],
                        str(number),
                        entry[MENU_TEXT],
                        entry[MENU_DESCRIPTION],
                        entry[MENU_KEY],
                        entry[MENU_WEIGHT],
                        self.headE2Action(
                        entry[MENU_KEY]) or self.subMenu(
                        entry[MENU_MODULE]),
                        self.cardBackground))
            self["menu"].setList(menu)

        def subMenu(self, function):
            """Menu opens its sub-menus with Menu itself: here they are card grids too."""
            if isinstance(
                    function, boundFunction) and len(
                    function.args) > 1 and function.args[1] is MenuHorizontal:
                args = list(function.args)
                args[1] = self.__class__
                return boundFunction(function.fnc, *args, **function.kwargs)
            return function

        def selectionChanged(self):
            menu = self.get("menu")
            current = menu.getCurrent() if menu is not None else None
            if "current" in self:
                self["current"].setText(
                    current[WIDGET_TEXT] if current else "")
            if "description" in self:
                self["description"].setText(
                    (current[WIDGET_DESCRIPTION] or "") if current else "")
            if "key_yellow" in self and getattr(
                    self,
                    "sortMode",
                    False) and current and hasattr(
                    self,
                    "subMenuSort"):
                self["key_yellow"].setText(
                    _("Show") if self.subMenuSort.getConfigValue(
                        current[5], "hidden") else _("Hide"))

    HeadE2MenuGrid = HeadE2MenuGridEgami  # noqa: F811


def openMenuGrid(session, key):
    """Opens the menu.xml menu 'key' as a card grid.  Returns False if it does not exist."""
    if MenuHorizontal is None:
        return False
    try:
        menu = findMenu(key)
        if menu is None:
            return False
        session.open(HeadE2MenuGrid, menu)
        return True
    except Exception:
        print_exc()
        return False
