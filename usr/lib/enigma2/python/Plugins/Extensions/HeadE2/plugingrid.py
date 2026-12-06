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
"""Installed plugins as a grid of app cards."""
from traceback import print_exc

from Components.ActionMap import ActionMap
from Components.Label import Label
from Components.Sources.List import List
from Components.Sources.StaticText import StaticText
from Screens.Screen import Screen

from . import _
from .data import pluginEntries
from .home import resolutionName
from .ui import footer, header
from . import theme as T
from .theme import themedImagePath, FONT_BOLD, FONT_REGULAR, FONT_SEMI, TEXT, TEXT_2, TEXT_3, accent, accentImagePath, e2, iconPath, loadPixmap, registerFonts


def buildSkin():
    T.applyTheme()
    a = e2(accent())
    ring = accentImagePath(f"ring_menu_{resolutionName()}")
    keys = footer([("OK", _("open")), ("red", _("remove")), ("green", _("download")),
                  ("yellow", _("update")), ("blue", _("classic browser")), ("EXIT", _("back"))])
    return f"""
    <screen name="HeadE2Plugins" position="0,0" size="1920,1080" flags="wfNoBorder" backgroundColor="{e2(T.BG)}" resolution="1920,1080">
        {header()}
        <widget name="current" position="96,182" size="1100,56" font="{FONT_BOLD};44" foregroundColor="{e2(TEXT)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="1" />
        <widget source="description" render="Label" position="96,238" size="1100,40" font="{FONT_REGULAR};24" foregroundColor="{e2(TEXT_2)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="1" />
        <widget name="position" position="1224,244" size="600,32" font="{FONT_REGULAR};21" foregroundColor="{e2(TEXT_3)}" backgroundColor="{e2(T.BG)}" transparent="1" horizontalAlignment="right" noWrap="1" zPosition="1" />
        <widget source="list" render="Listbox" position="80,292" size="1760,744" listOrientation="grid" itemWidth="336" itemHeight="248" backgroundColor="{e2(T.BG)}" backgroundColorSelected="{e2(T.BG)}" selectionPixmap="{ring}" scrollbarMode="showOnDemand" scrollbarWidth="6" scrollbarForegroundColor="{a}" scrollbarBackgroundColor="{e2(T.TRACK)}" scrollbarOffset="4" zPosition="1">
            <template name="Default" fonts="{FONT_SEMI};23,{FONT_REGULAR};18" itemWidth="336" itemHeight="248">
                <mode name="default">
                    <pixmap index="Background" position="8,8" size="320,232" alpha="blend" scale="scale" />
                    <rectangle index="Name" position="24,22" size="288,108" backgroundColor="{e2(T.PANEL)}" backgroundColorSelected="{e2(T.PANEL_SEL)}" cornerRadius="14" />
                    <pixmap index="Icon" position="88,44" size="160,64" alpha="blend" scale="centerScaled" />
                    <text index="Name" position="28,142" size="280,34" font="0" verticalAlignment="center" wrap="ellipsis" foregroundColor="{e2(TEXT)}" foregroundColorSelected="{e2(TEXT)}" />
                    <text index="Description" position="28,178" size="280,52" font="1" verticalAlignment="top" wrap="on" foregroundColor="{e2(TEXT_3)}" foregroundColorSelected="{e2(TEXT_2)}" />
                </mode>
            </template>
        </widget>
        {keys}
    </screen>"""


class HeadE2Plugins(Screen):
    def __init__(self, session):
        registerFonts()
        self.skin = buildSkin()
        Screen.__init__(self, session)
        self.skinName = "HeadE2Plugins"
        self.setTitle(_("Apps and plugins"))
        self["current"] = Label("")
        self["description"] = StaticText("")
        self["position"] = Label("")
        self["list"] = List(
            [],
            indexNames={
                "Background": 0,
                "Icon": 1,
                "Name": 2,
                "Description": 3})
        self["list"].onSelectionChanged.append(self.selectionChanged)
        self["actions"] = ActionMap(["OkCancelActions",
                                     "DirectionActions",
                                     "ColorActions",
                                     "MenuActions"],
                                    {"ok": self.keyOk,
                                     "cancel": self.close,
                                     "menu": self.close,
                                     "up": self.keyUp,
                                     "down": self.keyDown,
                                     "left": self.keyLeft,
                                     "right": self.keyRight,
                                     "red": self.keyRemove,
                                     "green": self.keyInstall,
                                     "yellow": self.keyUpdate,
                                     "blue": self.keyClassic,
                                     },
                                    prio=-1)
        self.plugins = []
        self.onLayoutFinish.append(self.buildList)

    def buildList(self):
        self["list"].enableAutoNavigation(False)
        background = loadPixmap(themedImagePath("card_menu"))
        fallbackIcon = loadPixmap(iconPath("plugins", "chips"))
        # Same order and hidden plugins as the classic plugin browser.
        entries = pluginEntries()
        self.plugins = [entry[3] for entry in entries]
        self["list"].setList([(background,
                               icon or fallbackIcon,
                               name,
                               description) for name,
                              description,
                              icon,
                              plugin in entries])
        self.selectionChanged()

    def selectionChanged(self):
        current = self["list"].getCurrent()
        if current:
            self["current"].setText(current[2])
            self["description"].setText(current[3])
            self["position"].setText(_("%d of %d plugins") % (
                self["list"].getIndex() + 1, len(self.plugins)))
        else:
            self["position"].setText("")
            self["current"].setText(_("No plugins installed"))
            self["description"].setText("")

    def keyUp(self):
        self["list"].goLineUp()

    def keyDown(self):
        self["list"].goLineDown()

    def keyLeft(self):
        self["list"].goLeft()

    def keyRight(self):
        self["list"].goRight()

    def keyOk(self):
        index = self["list"].getIndex()
        if 0 <= index < len(self.plugins):
            try:
                self.plugins[index](session=self.session)
            except Exception:
                print_exc()

    def packageAction(self, mode):
        from Screens.PluginBrowser import PackageAction
        self.session.openWithCallback(
            lambda *args: self.buildList(),
            PackageAction,
            getattr(
                PackageAction,
                mode))

    def keyRemove(self):
        self.packageAction("MODE_REMOVE")

    def keyInstall(self):
        self.packageAction("MODE_INSTALL")

    def keyUpdate(self):
        self.packageAction("MODE_UPDATE")

    def keyClassic(self):
        from Screens.PluginBrowser import PluginBrowser
        self.session.openWithCallback(
            lambda *args: self.buildList(), PluginBrowser)
