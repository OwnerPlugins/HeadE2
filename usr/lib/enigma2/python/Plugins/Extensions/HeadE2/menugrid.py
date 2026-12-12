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
from .log import print_exc

from Components.ActionMap import HelpableActionMap
try:
    from Screens.Menu import MENU_DESCRIPTION, MENU_IMAGE, MENU_KEY, MENU_MODULE, MENU_TEXT, MENU_WEIGHT, MenuHorizontal, WIDGET_DESCRIPTION, WIDGET_TEXT, findMenu
except ImportError:  # Older images (OpenATV 7.x...): the classic menus are used instead.
    MenuHorizontal = None

from . import _
from .home import resolutionName
from .ui import footer, header
from . import theme as T
from .theme import themedImagePath, FONT_BOLD, FONT_REGULAR, FONT_SEMI, accent, accentImagePath, e2, iconPath, loadPixmap, registerFonts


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


class HeadE2MenuGrid(MenuHorizontal or object):
    def __init__(self, session, parentMenu, PluginLanguageDomain=None):
        from Components.Label import Label
        registerFonts()
        self.skin = buildSkin()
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
