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
"""HeadE2 looks for screens of enigma2 itself: every settings page (Setup) and the InfoBar.

The screens are put into the skin engine (skin.domScreens) under the enigma2 names, so
they replace the look of the installed skin while the code of the screens stays the same.
Originals are kept and put back when the option is turned off.
"""
from traceback import print_exc
from xml.etree.ElementTree import fromstring

from . import PLUGIN_PATH, _
from . import theme as T
from .settings import cfg
from .ui import header
from .theme import FONT_BOLD, FONT_REGULAR, FONT_SEMI, TEXT, TEXT_2, TEXT_3, accent, e2

_originals = {}


def setupSkin(name="Setup", blue=False):
    """Skin for 'Setup': all settings pages that use the generic setup screen.  With blue=True
    (the HeadE2 settings) a BLUE key opens the About screen."""
    T.applyTheme()
    a = e2(accent())
    BACK = _("back")
    dots = ""
    keys = [(96, "key_red", "#E5484D"), (420, "key_green", "#30A46C")] + \
        ([(1110, "key_yellow", "#F5C343"), (1440, "key_blue", "#3E7BFA")] if blue else [])
    for x, key, colour in keys:
        dots += f"""
        <eLabel position="{x},1043" size="18,18" backgroundColor="{e2(colour)}" cornerRadius="9" />
        <widget source="{key}" render="Label" position="{x + 28},1032" size="280,40" font="{FONT_REGULAR};21" foregroundColor="{e2(TEXT_3)}" backgroundColor="{e2(T.BG)}" transparent="1" verticalAlignment="center" noWrap="1" zPosition="1" />"""
    return f"""
    <screen name="{name}" position="0,0" size="1920,1080" flags="wfNoBorder" backgroundColor="{e2(T.BG)}" resolution="1920,1080">
        {header()}
        <widget name="config" position="80,236" size="1180,786" itemHeight="62" entryFont="{FONT_REGULAR};26" valueFont="{FONT_SEMI};26" foregroundColor="{e2(TEXT)}" foregroundColorSelected="{e2(TEXT)}" backgroundColor="{e2(T.BG)}" backgroundColorSelected="{e2(T.PANEL_SEL)}" itemCornerRadiusSelected="16" scrollbarMode="showOnDemand" scrollbarWidth="6" scrollbarForegroundColor="{a}" scrollbarBackgroundColor="{e2(T.TRACK)}" scrollbarOffset="6" enableWrapAround="1" zPosition="1" />
        <eLabel position="1300,236" size="540,786" backgroundColor="{e2(T.PANEL)}" cornerRadius="24" />
        <eLabel position="1300,236" size="540,6" backgroundColor="{a}" cornerRadius="3" />
        <widget name="description" position="1332,272" size="476,600" font="{FONT_REGULAR};25" foregroundColor="{e2(TEXT_2)}" backgroundColor="{e2(T.PANEL)}" transparent="1" zPosition="1" />
        <widget name="footnote" position="1332,890" size="476,110" font="{FONT_REGULAR};20" foregroundColor="{e2(TEXT_3)}" backgroundColor="{e2(T.PANEL)}" transparent="1" zPosition="1" />
        <widget name="HelpWindow" position="1700,900" size="100,60" transparent="1" alphaTest="on" zPosition="5" />
        {dots}
        <eLabel text="EXIT" position="760,1034" size="76,36" font="{FONT_SEMI};19" foregroundColor="{e2(TEXT)}" backgroundColor="{e2(T.TRACK)}" cornerRadius="8" horizontalAlignment="center" verticalAlignment="center" />
        <eLabel text="{BACK}" position="846,1032" size="200,40" font="{FONT_REGULAR};21" foregroundColor="{e2(TEXT_3)}" backgroundColor="{e2(T.BG)}" transparent="1" verticalAlignment="center" noWrap="1" />
    </screen>"""


def infobarSkin():
    """Skin for 'InfoBar': a card at the bottom of the picture, smart TV style."""
    T.applyTheme()
    a = e2(accent())
    return f"""
    <screen name="InfoBar" position="0,736" size="1920,344" flags="wfNoBorder" backgroundColor="#FF000000" resolution="1920,1080">
        <eLabel position="60,20" size="1800,300" backgroundColor="{e2(T.BG)}" cornerRadius="30" />
        <eLabel position="60,20" size="1800,6" backgroundColor="{a}" cornerRadius="3" />
        <widget source="session.CurrentService" render="Picon" position="100,70" size="220,132" alphaTest="blend" zPosition="2">
            <convert type="ServiceName">Reference</convert>
        </widget>
        <widget source="session.CurrentService" render="Label" position="352,46" size="1150,52" font="{FONT_SEMI};36" foregroundColor="{a}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="2">
            <convert type="ServiceName">Name</convert>
        </widget>
        <widget source="global.CurrentTime" render="Label" position="1560,40" size="260,60" font="{FONT_SEMI};46" foregroundColor="{e2(TEXT)}" backgroundColor="{e2(T.BG)}" transparent="1" horizontalAlignment="right" zPosition="2">
            <convert type="ClockToText">Format:%H:%M</convert>
        </widget>
        <widget source="session.Event_Now" render="Label" position="352,112" size="110,46" font="{FONT_SEMI};28" foregroundColor="{e2(TEXT)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="2">
            <convert type="EventTime">StartTime</convert>
            <convert type="ClockToText">Format:%H:%M</convert>
        </widget>
        <widget source="session.Event_Now" render="Label" position="470,108" size="1100,52" font="{FONT_BOLD};34" foregroundColor="{e2(TEXT)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="2">
            <convert type="EventName">Name</convert>
        </widget>
        <widget source="session.Event_Now" render="Label" position="1580,112" size="240,46" font="{FONT_REGULAR};26" foregroundColor="{e2(TEXT_3)}" backgroundColor="{e2(T.BG)}" transparent="1" horizontalAlignment="right" noWrap="1" zPosition="2">
            <convert type="EventTime">Remaining</convert>
            <convert type="RemainingToText"></convert>
        </widget>
        <eLabel position="352,176" size="1468,8" backgroundColor="{e2(T.TRACK)}" cornerRadius="4" zPosition="2" />
        <widget source="session.Event_Now" render="Progress" position="352,176" size="1468,8" foregroundColor="{a}" backgroundColor="{e2(T.TRACK)}" borderWidth="0" cornerRadius="4" zPosition="3">
            <convert type="EventTime">Progress</convert>
        </widget>
        <widget source="session.Event_Next" render="Label" position="352,206" size="110,40" font="{FONT_REGULAR};25" foregroundColor="{e2(TEXT_3)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="2">
            <convert type="EventTime">StartTime</convert>
            <convert type="ClockToText">Format:%H:%M</convert>
        </widget>
        <widget source="session.Event_Next" render="Label" position="470,204" size="1100,44" font="{FONT_REGULAR};27" foregroundColor="{e2(TEXT_2)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="2">
            <convert type="EventName">Name</convert>
        </widget>
        <widget source="global.CurrentTime" render="Label" position="1420,256" size="400,40" font="{FONT_REGULAR};22" foregroundColor="{e2(TEXT_3)}" backgroundColor="{e2(T.BG)}" transparent="1" horizontalAlignment="right" noWrap="1" zPosition="2">
            <convert type="ClockToText">Format:%A %d %B</convert>
        </widget>
    </screen>"""


SKINS = {
    "Setup": ("setupSkin", setupSkin),
    "InfoBar": ("infobarSkin", infobarSkin),
}


def apply():
    """Puts the HeadE2 screens into the skin engine (or the originals back), as configured."""
    try:
        import skin
    except Exception:
        print_exc()
        return
    for name, (switch, builder) in SKINS.items():
        wanted = cfg.enabled.value and getattr(cfg, switch).value
        try:
            if wanted:
                if name not in _originals:
                    _originals[name] = skin.domScreens.get(name)
                skin.domScreens[name] = (
                    fromstring(builder()), f"{PLUGIN_PATH}/")
            elif name in _originals:
                original = _originals.pop(name)
                if original is None:
                    skin.domScreens.pop(name, None)
                else:
                    skin.domScreens[name] = original
        except Exception:
            print(
                f"[HeadE2] Error: Unable to apply the HeadE2 look to '{name}'.")
            print_exc()


def forget():
    """After a skin reload the engine has fresh originals."""
    _originals.clear()
