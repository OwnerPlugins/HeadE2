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
"""Quick settings panel on the right side, over the TV picture (like a smart TV)."""
from .log import print_exc

from Components.ActionMap import ActionMap
from Components.config import config
from Components.Label import Label
from .compat import List
from Screens.Screen import Screen

from .compat import fixSkin
from . import _
from . import theme as T
from .home import resolutionName
from .theme import FONT_BOLD, FONT_REGULAR, FONT_SEMI, accent, accentImagePath, e2, iconPath, loadPixmap, registerFonts

ITEMS = (
    ("audio", _("Audio"), "audio_menu"),
    ("subtitles", _("Subtitles"), "subtitle_setup"),
    ("aspect", _("Aspect ratio"), "video_menu"),
    ("sleep", _("Sleep timer"), "sleep"),
    ("record", _("Record now"), "movies"),
    ("video", _("Video settings"), "video_setup"),
    ("info", _("Channel information"), "service_info_screen"),
)


def buildSkin():
    T.applyTheme()
    a = e2(accent())
    return f"""
    <screen name="HeadE2Quick" position="1300,0" size="620,1080" flags="wfNoBorder" backgroundColor="#FF000000" resolution="1920,1080">
        <eLabel position="0,24" size="596,1032" backgroundColor="{e2(T.BG)}" cornerRadius="28" />
        <eLabel position="0,24" size="596,6" backgroundColor="{a}" cornerRadius="3" />
        <widget source="Title" render="Label" position="40,60" size="520,52" font="{FONT_BOLD};36" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="1" />
        <widget name="hint" position="40,112" size="520,30" font="{FONT_REGULAR};20" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="1" />
        <widget source="list" render="Listbox" position="24,170" size="548,868" itemHeight="122" backgroundColor="{e2(T.BG)}" backgroundColorSelected="{e2(T.BG)}" selectionPixmap="{accentImagePath(f'ring_quick_{resolutionName()}')}" scrollbarMode="showNever" zPosition="1">
            <template name="Default" fonts="{FONT_SEMI};26,{FONT_REGULAR};20" itemWidth="548" itemHeight="122">
                <mode name="default">
                    <rectangle index="Title" position="8,8" size="532,106" backgroundColor="{e2(T.PANEL_SEL)}" backgroundColorSelected="{e2(T.PANEL_SEL)}" cornerRadius="20" />
                    <pixmap index="Icon" position="26,23" size="76,76" alpha="blend" scale="scale" />
                    <text index="Title" position="122,18" size="400,44" font="0" verticalAlignment="center" foregroundColor="{e2(T.TEXT)}" foregroundColorSelected="{e2(T.TEXT)}" />
                    <text index="Value" position="122,62" size="400,36" font="1" verticalAlignment="center" foregroundColor="{a}" foregroundColorSelected="{a}" />
                </mode>
            </template>
        </widget>
    </screen>"""


class HeadE2Quick(Screen):
    def __init__(self, session, infobar):
        registerFonts()
        self.skin = fixSkin(buildSkin())
        Screen.__init__(self, session)
        self.skinName = "HeadE2Quick"
        self.setTitle(_("Quick settings"))
        self.infobar = infobar
        self["hint"] = Label(_("OK open   ·   EXIT close"))
        self["list"] = List(
            [],
            indexNames={
                "Title": 0,
                "Icon": 1,
                "Value": 2,
                "Key": 3})
        self["actions"] = ActionMap(["OkCancelActions", "DirectionActions", "MenuActions"], {
            "ok": self.keyOk,
            "cancel": self.close,
            "menu": self.close,
            "up": lambda: self["list"].goLineUp(),
            "down": lambda: self["list"].goLineDown(),
        }, prio=-1)
        self.onLayoutFinish.append(self.load)
        self.onExecBegin.append(self.refresh)

    def load(self):
        self["list"].enableAutoNavigation(False)
        self.refresh()

    def value(self, key):
        try:
            if key == "aspect":
                # OpenPLi's toggle changes the 16:9 policy (see
                # compat.toggleAspectRatio).
                setting = config.av.aspect if hasattr(
                    self.infobar, "toggleAspectRatio") else config.av.policy_169
                return setting.getText()
            if key == "sleep":
                timer = self.session.nav.SleepTimer if hasattr(
                    self.session.nav, "SleepTimer") else None
                if timer is not None and timer.isActive():
                    return _("On")
                return _("Off")
            if key == "audio":
                service = self.session.nav.getCurrentService()
                audio = service and service.audioTracks()
                if audio and audio.getNumberOfTracks():
                    info = audio.getTrackInfo(audio.getCurrentTrack())
                    return f"{info.getDescription()} {info.getLanguage()}".strip()
        except Exception:
            print_exc()
        return ""

    def refresh(self):
        index = self["list"].getIndex() if self["list"].count() else 0
        self["list"].setList([(title, loadPixmap(iconPath(icon, "chips")), self.value(
            key), key) for key, title, icon in ITEMS])
        self["list"].setIndex(index)

    def keyOk(self):
        current = self["list"].getCurrent()
        if not current:
            return
        key = current[3]
        infobar = self.infobar
        try:
            if key == "audio":
                infobar.audioSelection()
            elif key == "subtitles":
                infobar.subtitleSelection()
            elif key == "aspect":
                from .compat import toggleAspectRatio
                toggleAspectRatio(self.session, infobar)
                self.refresh()
            elif key == "sleep":
                from .compat import openSleepTimer
                openSleepTimer(self.session, infobar)
            elif key == "record":
                # The opener starts it once this panel has closed.
                self.close("record")
            elif key == "video":
                from .compat import openVideoSettings
                openVideoSettings(self.session)
            elif key == "info":
                from .compat import openServiceInformation
                openServiceInformation(self.session)
        except Exception:
            print_exc()
