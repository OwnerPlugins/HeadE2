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
"""HeadE2 looks for screens of enigma2 itself: every settings page (Setup), the InfoBar, the
audio track screen and the dialogs (messages, choices, input, volume, mute, pause / fast forward).

The screens are put into the skin engine (skin.domScreens) under the enigma2 names, so
they replace the look of the installed skin while the code of the screens stays the same.
Originals are kept and put back when the option is turned off.
"""
from .log import debug, log, print_exc
from xml.etree.ElementTree import fromstring, tostring

from . import PLUGIN_PATH, _
from . import theme as T
from .settings import cfg
from .screenlist import INFORMATION_SCREENS, SETTINGS_SCREENS
from .ui import header
from .theme import FONT_BOLD, FONT_REGULAR, FONT_SEMI, accent, accentImagePath, e2

_originals = {}
_built = {}  # name -> (element, path) that HeadE2 put into the skin engine.
_suspended = [False]
# Screens apply() could not make: tried again once the plugins are loaded.
_skipped = set()


_names = {}


def screenNames(moduleName, className):
    """Every text written in the code of the screen class (and its bases): a superset of the
    names it creates (self["name"]).  None when the screen can't be read."""
    key = (moduleName, className)
    if key not in _names:
        def strings(code):
            for constant in code.co_consts:
                if isinstance(constant, str):
                    yield constant
                elif hasattr(constant, "co_consts"):
                    yield from strings(constant)
        try:
            from importlib import import_module
            screen = getattr(import_module(moduleName), className)
            found = set()
            for cls in screen.__mro__:
                for member in vars(cls).values():
                    code = getattr(member, "__code__", None)
                    if code is not None:
                        found.update(strings(code))
            _names[key] = found
        except Exception:
            # Not readable now (a plugin not loaded yet): asked again next
            # time.
            return None
    return _names[key]


def screenHas(moduleName, className, widget):
    """True when the screen class of this image creates the widget (self["widget"]).

    Images differ (OpenATV, OpenViX, OpenBH, teamblue...): a skin that names a widget the screen
    does not have makes the screen fail, so optional widgets are added only when present.
    Reads the compiled code, so it works where only .pyc files are installed."""
    def strings(code):
        for constant in code.co_consts:
            if isinstance(constant, str):
                yield constant
            elif hasattr(constant, "co_consts"):
                yield from strings(constant)
    try:
        from importlib import import_module
        screen = getattr(import_module(moduleName), className)
        for cls in screen.__mro__:
            for member in vars(cls).values():
                code = getattr(member, "__code__", None)
                if code is not None and widget in strings(code):
                    return True
    except ImportError:
        pass  # Screen (or plugin) not in this image.
    except Exception:
        print_exc()
    return False


def setupSkin(
        name="Setup",
        blue=False,
        extraKeys=(),
        widgets=(
            "description",
            "footnote",
            "HelpWindow"),
    preview=False,
        keyWidget="source"):
    """Skin for 'Setup': all settings pages that use the generic setup screen.  With blue=True
    (the HeadE2 settings) a BLUE key opens the About screen.  extraKeys: 'key_yellow' and / or
    'key_blue' of a settings screen that has them.  widgets: the optional widgets the screen has
    ('info': the softcam information under the description)."""
    T.applyTheme()
    a = e2(accent())
    BACK = _("back")
    dots = ""
    # All four keys, for a StaticText key and for a Button / Label key ('objectTypes': the image
    # shows the one the screen has, none for a key it does not have).  A StaticText key shows
    # its dot only when it has a text, so a settings page with a yellow or blue key (EPG import:
    # BLUE sources) shows it and the others don't.
    for x, key, colour in ((96, "key_red", "#E5484D"), (420, "key_green", "#30A46C"),
                           (1110, "key_yellow", "#F5C343"), (1440, "key_blue", "#3E7BFA")):
        label = f'position="{x + 28},1032" size="280,40" font="{FONT_REGULAR};21" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{e2(T.BG)}" transparent="1" verticalAlignment="center" noWrap="1" zPosition="1"'
        dots += f"""
        <widget source="{key}" render="Pixmap" pixmap="{PLUGIN_PATH}/images/dot_{key[4:]}.png" position="{x},1043" size="18,18" alphaTest="blend" zPosition="1" objectTypes="{key},StaticText">
            <convert type="ConditionalShowHide" />
        </widget>
        <widget source="{key}" render="Label" {label} objectTypes="{key},StaticText" />
        <eLabel position="{x},1043" size="18,18" backgroundColor="{e2(colour)}" cornerRadius="9" objectTypes="{key},Button,Label" />
        <widget name="{key}" {label} objectTypes="{key},Button,Label" />"""
    optional = "".join(line for widget, line in (
        ("preview", '<widget name="preview" position="1332,272" size="476,268" alphaTest="blend" scale="1" zPosition="2" />'),
        ("description", f'<widget name="description" position="1332,{560 if preview else 272}" size="476,{312 if preview or "info" in widgets else 600}" font="{FONT_REGULAR};25" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{e2(T.PANEL)}" transparent="1" zPosition="1" />'),
        ("info", f'<eLabel position="1332,598" size="476,2" backgroundColor="{e2(T.TRACK)}" zPosition="1" /><widget name="info" position="1332,612" size="476,268" font="{FONT_REGULAR};19" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{e2(T.PANEL)}" scrollbarMode="showOnDemand" scrollbarWidth="6" scrollbarForegroundColor="{a}" scrollbarBackgroundColor="{e2(T.TRACK)}" transparent="1" zPosition="1" />'),
        ("footnote", f'<widget name="footnote" position="1332,890" size="476,110" font="{FONT_REGULAR};20" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{e2(T.PANEL)}" transparent="1" zPosition="1" />'),
        ("HelpWindow", '<widget name="HelpWindow" position="1700,900" size="100,60" transparent="1" alphaTest="on" zPosition="5" />'),
    ) if widget in widgets or (widget == "preview" and preview))
    return f"""
    <screen name="{name}" position="0,0" size="1920,1080" flags="wfNoBorder" backgroundColor="{e2(T.BG)}" resolution="1920,1080">
        {header()}
        <widget name="config" position="80,236" size="1180,786" itemHeight="62" entryFont="{FONT_REGULAR};26" valueFont="{FONT_SEMI};26" foregroundColor="{e2(T.TEXT)}" foregroundColorSelected="{e2(T.TEXT)}" backgroundColor="{e2(T.BG)}" backgroundColorSelected="{e2(T.PANEL_SEL)}" itemCornerRadiusSelected="16" scrollbarMode="showOnDemand" scrollbarWidth="6" scrollbarForegroundColor="{a}" scrollbarBackgroundColor="{e2(T.TRACK)}" scrollbarOffset="6" enableWrapAround="1" zPosition="1" />
        <eLabel position="1300,236" size="540,786" backgroundColor="{e2(T.PANEL)}" cornerRadius="24" />
        <eLabel position="1300,236" size="540,6" backgroundColor="{a}" cornerRadius="3" />
        {optional}
        {dots}
        <eLabel text="EXIT" position="760,1034" size="76,36" font="{FONT_SEMI};19" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.TRACK)}" cornerRadius="8" horizontalAlignment="center" verticalAlignment="center" />
        <eLabel text="{BACK}" position="846,1032" size="200,40" font="{FONT_REGULAR};21" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{e2(T.BG)}" transparent="1" verticalAlignment="center" noWrap="1" />
    </screen>"""


def aglareSetupSkin():
    """The settings of the Aglare skin (its own plugin): HeadE2 settings look, with its preview
    and colour sample on the right.  Its keys are Labels (name), not StaticText."""
    xml = setupSkin(
        "AglareSetup",
        blue=True,
        widgets=(
            "description",
            "HelpWindow"),
        preview=True,
        keyWidget="name")
    extra = (
        f'<widget name="ColorPreview" position="1708,896" size="100,100" zPosition="3" />'
        f'<widget name="update_status" position="1332,900" size="360,90" font="{FONT_REGULAR};20" foregroundColor="{e2(accent())}" backgroundColor="{e2(T.PANEL)}" transparent="1" zPosition="1" />')
    return xml.replace(
        'name="preview"',
        'name="Preview"').replace(
        "</screen>",
        extra + "\n    </screen>")


def atileSetupSkin():
    """'<skin> - Setup' (OpenATV's AtileHD_Config, the settings of skins like Aglare): HeadE2
    settings look with the skin's preview ('Picture') on the right."""
    return setupSkin(
        "AtileHD_Config",
        preview=True).replace(
        'name="preview"',
        'name="Picture"')


def infobarSkin():
    """Skin for 'InfoBar': a card at the bottom of the picture, smart TV style, with poster,
    progress, next programme and the technical data of the channel (video, audio, tuner,
    signal, encryption).  The data come from the HeadE2Info converter (infobar.py)."""
    T.applyTheme()
    a = e2(accent())
    bg = e2(T.BG)
    try:
        from .infobar import register
        extras = register()
    except Exception:
        print_exc()
        extras = False
    small = f'font="{FONT_REGULAR};22" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{bg}" transparent="1" noWrap="1" zPosition="2"'
    if extras:
        poster = f"""
        <eLabel position="70,36" size="214,320" backgroundColor="{e2(T.PANEL)}" cornerRadius="12" zPosition="2" />
        <ePixmap pixmap="{accentImagePath('logo')}" position="147,166" size="60,60" alphaTest="blend" scale="scale" zPosition="2" />
        <widget source="session.Event_Now" render="HeadE2Poster" position="70,36" size="214,320" alphaTest="blend" zPosition="3" />"""
        technical = f"""
        <eLabel position="400,254" size="1420,2" backgroundColor="{e2(T.TRACK)}" zPosition="2" />
        <widget source="session.CurrentService" render="Label" position="400,268" size="88,34" font="{FONT_BOLD};24" foregroundColor="{a}" backgroundColor="{bg}" transparent="1" verticalAlignment="center" noWrap="1" zPosition="2">
            <convert type="HeadE2Info">Quality</convert>
        </widget>
        <widget source="session.CurrentService" render="Label" position="500,268" size="610,34" {small}>
            <convert type="HeadE2Info">Video</convert>
        </widget>
        <widget source="session.CurrentService" render="Label" position="1130,268" size="370,34" {small}>
            <convert type="HeadE2Info">Audio</convert>
        </widget>
        <widget source="session.CurrentService" render="Label" position="400,310" size="710,34" {small}>
            <convert type="HeadE2Info">Tuner</convert>
        </widget>
        <widget source="session.CurrentService" render="Label" position="1130,310" size="370,34" {small}>
            <convert type="HeadE2Info">Crypt</convert>
        </widget>
        <widget source="global.CurrentTime" render="HeadE2WeatherIcon" position="1522,262" size="48,48" alphaTest="blend" zPosition="2" />
        <widget source="global.CurrentTime" render="Label" position="1574,254" size="86,64" font="{FONT_SEMI};36" foregroundColor="{e2(T.TEXT)}" backgroundColor="{bg}" transparent="1" verticalAlignment="center" noWrap="1" zPosition="2">
            <convert type="HeadE2Info">Temperature</convert>
        </widget>
        <widget source="global.CurrentTime" render="Label" position="1130,350" size="370,36" font="{FONT_REGULAR};21" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{bg}" transparent="1" noWrap="1" zPosition="2">
            <convert type="HeadE2Info">WeatherDetail</convert>
        </widget>
        <eLabel position="400,364" size="220,8" backgroundColor="{e2(T.TRACK)}" cornerRadius="4" zPosition="2" />
        <widget source="session.CurrentService" render="Progress" position="400,364" size="220,8" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{e2(T.TRACK)}" borderWidth="0" cornerRadius="4" zPosition="3">
            <convert type="HeadE2Info">SignalValue</convert>
        </widget>
        <widget source="session.CurrentService" render="Label" position="636,350" size="480,36" font="{FONT_REGULAR};21" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{bg}" transparent="1" noWrap="1" zPosition="2">
            <convert type="HeadE2Info">Signal</convert>
        </widget>"""
    else:
        poster = technical = ""
    return f"""
    <screen name="InfoBar" position="0,656" size="1920,424" flags="wfNoBorder" backgroundColor="#FF000000" resolution="1920,1080">
        <eLabel position="40,10" size="1840,394" backgroundColor="{bg}" cornerRadius="30" />
        <eLabel position="40,10" size="1840,6" backgroundColor="{a}" cornerRadius="3" />
        <widget source="session.CurrentService" render="Picon" position="300,64" size="150,90" alphaTest="blend" zPosition="2">
            <convert type="ServiceName">Reference</convert>
        </widget>
        {poster}
        <widget source="session.CurrentService" render="Label" position="300,160" size="160,30" font="{FONT_REGULAR};19" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{bg}" transparent="1" zPosition="2">
            <convert type="ServiceName">Provider</convert>
        </widget>
        <widget source="session.CurrentService" render="Label" position="464,30" size="1356,50" font="{FONT_SEMI};34" foregroundColor="{a}" backgroundColor="{bg}" transparent="1" noWrap="1" zPosition="2">
            <convert type="ServiceName">Name</convert>
        </widget>
        <widget source="global.CurrentTime" render="Label" position="1660,254" size="160,64" font="{FONT_SEMI};46" foregroundColor="{e2(T.TEXT)}" backgroundColor="{bg}" transparent="1" horizontalAlignment="right" verticalAlignment="center" zPosition="2">
            <convert type="ClockToText">Format:%H:%M</convert>
        </widget>
        <widget source="session.Event_Now" render="Label" position="464,94" size="104,46" font="{FONT_SEMI};28" foregroundColor="{e2(T.TEXT)}" backgroundColor="{bg}" transparent="1" noWrap="1" zPosition="2">
            <convert type="EventTime">StartTime</convert>
            <convert type="ClockToText">Format:%H:%M</convert>
        </widget>
        <widget source="session.Event_Now" render="Label" position="574,90" size="1000,52" font="{FONT_BOLD};34" foregroundColor="{e2(T.TEXT)}" backgroundColor="{bg}" transparent="1" noWrap="1" zPosition="2">
            <convert type="EventName">Name</convert>
        </widget>
        <widget source="session.Event_Now" render="Label" position="1580,94" size="240,46" font="{FONT_REGULAR};26" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{bg}" transparent="1" horizontalAlignment="right" noWrap="1" zPosition="2">
            <convert type="EventTime">Remaining</convert>
            <convert type="RemainingToText"></convert>
        </widget>
        <eLabel position="464,154" size="1356,8" backgroundColor="{e2(T.TRACK)}" cornerRadius="4" zPosition="2" />
        <widget source="session.Event_Now" render="Progress" position="464,154" size="1356,8" foregroundColor="{a}" backgroundColor="{e2(T.TRACK)}" borderWidth="0" cornerRadius="4" zPosition="3">
            <convert type="EventTime">Progress</convert>
        </widget>
        <widget source="session.Event_Next" render="Label" position="464,184" size="104,40" font="{FONT_REGULAR};25" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{bg}" transparent="1" noWrap="1" zPosition="2">
            <convert type="EventTime">StartTime</convert>
            <convert type="ClockToText">Format:%H:%M</convert>
        </widget>
        <widget source="session.Event_Next" render="Label" position="574,182" size="1000,44" font="{FONT_REGULAR};27" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{bg}" transparent="1" noWrap="1" zPosition="2">
            <convert type="EventName">Name</convert>
        </widget>
        <widget source="session.RecordState" render="Pixmap" pixmap="{PLUGIN_PATH}/images/dot_red.png" position="1600,195" size="18,18" alphaTest="blend" zPosition="2">
            <convert type="ConditionalShowHide" />
        </widget>
        <widget source="session.RecordState" render="FixedLabel" text="REC" position="1626,186" size="80,36" font="{FONT_BOLD};24" foregroundColor="#E5484D" backgroundColor="{bg}" transparent="1" noWrap="1" zPosition="2">
            <convert type="ConditionalShowHide" />
        </widget>
        <widget source="global.CurrentTime" render="Label" position="1500,350" size="320,36" font="{FONT_REGULAR};21" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{bg}" transparent="1" horizontalAlignment="right" noWrap="1" zPosition="2">
            <convert type="ClockToText">Format:%A %d %B</convert>
        </widget>
        {technical}
    </screen>"""


def audioSkin():
    """Skin for 'AudioSelection' (audio key, also used for subtitles): a card on the right of
    the picture.  The screen is OpenATV's own, so every function stays as in the image."""
    T.applyTheme()
    a = e2(accent())
    bg, sel = e2(T.BG), e2(T.PANEL_SEL)
    dots = "".join(f"""
        <widget source="key_{name}" render="Pixmap" pixmap="{PLUGIN_PATH}/images/dot_{name}.png" position="60,{179 + i * 56}" size="18,18" alphaTest="blend" zPosition="2">
            <convert type="ConditionalShowHide" />
        </widget>""" for i, name in enumerate(("red", "green", "yellow", "blue")))
    rows = ""
    for mode, selected in (("default", sel), ("notselected", bg)):
        rows += f"""
                <mode name="{mode}">
                    <rectangle index="2" position="4,4" size="712,62" backgroundColor="{bg}" backgroundColorSelected="{selected}" cornerRadius="16" />
                    <text index="2" position="20,4" size="56,62" font="1" horizontalAlignment="center" verticalAlignment="center" foregroundColor="{e2(T.TEXT_3)}" foregroundColorSelected="{e2(T.TEXT_2)}" />
                    <text index="3" position="90,10" size="530,30" font="0" verticalAlignment="center" wrap="ellipsis" foregroundColor="{e2(T.TEXT)}" foregroundColorSelected="{e2(T.TEXT)}" />
                    <text index="4" position="90,38" size="530,26" font="2" verticalAlignment="center" wrap="ellipsis" foregroundColor="{e2(T.TEXT_3)}" foregroundColorSelected="{e2(T.TEXT_2)}" />
                    <text index="5" position="636,4" size="64,62" font="0" horizontalAlignment="center" verticalAlignment="center" foregroundColor="{a}" foregroundColorSelected="{a}" />
                </mode>"""
    # OpenViX, OpenBH and teamblue have no 'switchdescription'.
    switch = f'<widget name="switchdescription" position="60,108" size="700,32" font="{FONT_REGULAR};20" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{bg}" transparent="1" noWrap="1" zPosition="1" />' \
        if screenHas("Screens.AudioSelection", "AudioSelection", "switchdescription") else ""
    hint = _("OK select  ·  AUDIO audio / subtitles  ·  MENU languages  ·  EXIT close").replace(
        "&",
        "&amp;").replace(
        "<",
        "&lt;").replace(
            '"',
        "&quot;")
    return f"""
    <screen name="AudioSelection" position="1100,0" size="820,1080" flags="wfNoBorder" backgroundColor="#FF000000" resolution="1920,1080">
        <eLabel position="20,20" size="780,1040" backgroundColor="{bg}" cornerRadius="28" />
        <eLabel position="20,20" size="780,6" backgroundColor="{a}" cornerRadius="3" zPosition="1" />
        <ePixmap pixmap="{accentImagePath('logo')}" position="60,56" size="40,40" alphaTest="blend" scale="scale" zPosition="1" />
        <widget source="Title" render="Label" position="116,50" size="650,52" font="{FONT_SEMI};32" foregroundColor="{e2(T.TEXT)}" backgroundColor="{bg}" transparent="1" verticalAlignment="center" noWrap="1" zPosition="1" />
        {switch}
        <widget name="config" position="96,160" size="670,224" itemHeight="56" entryFont="{FONT_REGULAR};24" valueFont="{FONT_SEMI};24" foregroundColor="{e2(T.TEXT)}" foregroundColorSelected="{e2(T.TEXT)}" backgroundColor="{bg}" backgroundColorSelected="{sel}" itemCornerRadiusSelected="14" scrollbarMode="showOnDemand" scrollbarWidth="6" scrollbarForegroundColor="{a}" scrollbarBackgroundColor="{e2(T.TRACK)}" transparent="1" zPosition="1" />
        {dots}
        <eLabel position="60,398" size="700,2" backgroundColor="{e2(T.TRACK)}" zPosition="1" />
        <widget source="streams" render="Listbox" position="50,412" size="720,560" itemHeight="70" backgroundColor="{bg}" backgroundColorSelected="{bg}" scrollbarMode="showOnDemand" scrollbarWidth="6" scrollbarForegroundColor="{a}" scrollbarBackgroundColor="{e2(T.TRACK)}" transparent="1" zPosition="1">
            <template name="Default" fonts="{FONT_SEMI};26,{FONT_REGULAR};22,{FONT_REGULAR};20" itemWidth="720" itemHeight="70">{rows}
            </template>
        </widget>
        <eLabel text="{hint}" position="60,992" size="700,40" font="{FONT_REGULAR};19" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{bg}" transparent="1" verticalAlignment="center" noWrap="1" zPosition="1" />
    </screen>"""


def _card(width, bg, a):
    """Accent line at the top of a dialog.  The dialog window itself is the rounded panel
    (backgroundColor and cornerRadius on the screen), so it stays rounded when it is resized."""
    return f"""
        <eLabel position="0,0" size="{width},6" backgroundColor="{a}" zPosition="1" />"""


# Sizes the message box to its text and its answers, then centres it (skin coordinates are
# 1920x1080: the factor scales them to the desktop).  Run by the skin engine, like the applets
# of the enigma2 default skin.
MESSAGE_APPLET = """
from enigma import eSize, ePoint, getDesktop
desktop = getDesktop(0).size()
f = desktop.width() / 1920.0
text = self["text"]
width = self.instance.size().width()
textWidth = text.instance.size().width()
textHeight = max(int(44 * f), min(text.getSize()[1] + int(10 * f), int(560 * f)))
text.instance.resize(eSize(textWidth, textHeight))
rows = len(self.list) if getattr(self, "list", None) else 0
top = int(100 * f) + textHeight + int(18 * f)
if rows:
    listHeight = min(rows, 6) * int(64 * f)
    self["list"].instance.move(ePoint(int(48 * f), top))
    self["list"].instance.resize(eSize(textWidth, listHeight))
    top += listHeight
height = top + int(34 * f)
self.instance.resize(eSize(width, height))
self.instance.move(ePoint((desktop.width() - width) // 2, (desktop.height() - height) // 2))
"""


# Icons of the message types, in the order of MessageBox.TYPE_YESNO ...
# TYPE_MESSAGE.
MESSAGE_ICONS = ("question", "info", "warning", "error", "message")


def messageSkin(name="MessageBox"):
    """Messages and questions (Yes / No): a card in the middle that takes the size of the text.
    'icon', 'list' and 'text' are there: OpenATV rejects a MessageBox skin without them."""
    T.applyTheme()
    a, bg = e2(accent()), e2(T.BG)
    applet = MESSAGE_APPLET.replace(
        "&",
        "&amp;").replace(
        "<",
        "&lt;").replace(
            ">",
        "&gt;")
    pixmaps = ",".join(
        f"{PLUGIN_PATH}/images/message_{icon}.png" for icon in MESSAGE_ICONS)
    return f"""
    <screen name="{name}" position="center,center" size="1100,1000" flags="wfNoBorder" backgroundColor="{bg}" cornerRadius="26" resolution="1920,1080">{_card(1100, bg, a)}
        <widget source="Title" render="Label" position="48,30" size="1004,50" font="{FONT_SEMI};30" foregroundColor="{a}" backgroundColor="{bg}" transparent="1" noWrap="1" zPosition="1" />
        <widget name="icon" pixmaps="{pixmaps}" position="48,104" size="64,64" alphaTest="blend" scale="1" conditional="icon" transparent="1" zPosition="2" />
        <widget name="text" position="136,100" size="916,560" font="{FONT_REGULAR};27" foregroundColor="{e2(T.TEXT)}" backgroundColor="{bg}" transparent="1" zPosition="1" />
        <widget name="list" position="48,680" size="1004,128" conditional="list" itemHeight="64" font="{FONT_SEMI};27" foregroundColor="{e2(T.TEXT_2)}" foregroundColorSelected="{e2(T.TEXT)}" backgroundColor="{bg}" backgroundColorSelected="{e2(T.PANEL_SEL)}" itemCornerRadiusSelected="16" scrollbarMode="showNever" transparent="1" zPosition="1" />
        <applet type="onLayoutFinish">{applet}</applet>
    </screen>"""


def choiceSkin(name="ChoiceBox"):
    """Lists of choices (ChoiceBox, also the extensions list on long BLUE)."""
    T.applyTheme()
    a, bg = e2(accent()), e2(T.BG)
    return f"""
    <screen name="{name}" position="center,center" size="1100,800" flags="wfNoBorder" backgroundColor="{bg}" cornerRadius="26" resolution="1920,1080">{_card(1100, bg, a)}
        <widget source="Title" render="Label" position="48,30" size="1004,50" font="{FONT_SEMI};30" foregroundColor="{a}" backgroundColor="{bg}" transparent="1" noWrap="1" zPosition="1" />
        <widget name="text" position="48,90" size="1004,76" font="{FONT_REGULAR};24" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{bg}" transparent="1" zPosition="1" />
        <widget name="list" position="40,176" size="1020,590" foregroundColor="{e2(T.TEXT)}" foregroundColorSelected="{e2(T.TEXT)}" backgroundColor="{bg}" backgroundColorSelected="{e2(T.PANEL_SEL)}" itemCornerRadiusSelected="12" scrollbarMode="showOnDemand" scrollbarWidth="6" scrollbarForegroundColor="{a}" scrollbarBackgroundColor="{e2(T.TRACK)}" transparent="1" zPosition="1" />
    </screen>"""


def processingSkin():
    """'Please wait' with a progress bar (plugin and package management, network...).  The screen
    grows with its text by itself."""
    T.applyTheme()
    a, bg = e2(accent()), e2(T.BG)
    return f"""
    <screen name="Processing" position="center,center" size="900,128" flags="wfNoBorder" backgroundColor="{bg}" cornerRadius="26" zPosition="+99" resolution="1920,1080">{_card(900, bg, a)}
        <widget source="Title" render="Label" position="40,22" size="820,40" font="{FONT_SEMI};26" foregroundColor="{a}" backgroundColor="{bg}" transparent="1" noWrap="1" zPosition="1" />
        <widget name="progress" position="40,72" size="820,8" foregroundColor="{a}" backgroundColor="{e2(T.TRACK)}" borderWidth="0" cornerRadius="4" zPosition="1" />
        <widget name="description" position="40,88" size="820,32" font="{FONT_REGULAR};22" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{bg}" horizontalAlignment="center" transparent="1" zPosition="1" />
    </screen>"""


def inputSkin():
    """Text and number input (InputBox)."""
    T.applyTheme()
    a, bg = e2(accent()), e2(T.BG)
    return f"""
    <screen name="InputBox" position="center,center" size="1100,300" flags="wfNoBorder" backgroundColor="{bg}" cornerRadius="26" resolution="1920,1080">{_card(1100, bg, a)}
        <widget source="Title" render="Label" position="48,30" size="1004,50" font="{FONT_SEMI};30" foregroundColor="{a}" backgroundColor="{bg}" transparent="1" noWrap="1" zPosition="1" />
        <widget name="text" position="48,92" size="1004,70" font="{FONT_REGULAR};24" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{bg}" transparent="1" zPosition="1" />
        <eLabel position="48,180" size="1004,80" backgroundColor="{e2(T.PANEL_SEL)}" cornerRadius="16" zPosition="1" />
        <widget name="input" position="72,190" size="956,60" font="{FONT_SEMI};34" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.PANEL_SEL)}" transparent="1" verticalAlignment="center" zPosition="2" />
    </screen>"""


def volumeSkin():
    """Volume: a slim pill at the top right, with the level."""
    T.applyTheme()
    a, bg = e2(accent()), e2(T.BG)
    bar = f'<widget name="Volume" position="82,30" size="260,10" foregroundColor="{a}" backgroundColor="{e2(T.TRACK)}" borderWidth="0" cornerRadius="5" zPosition="2" />' \
        if screenHas("Screens.VolumeControl", "Volume", "Volume") else ""
    return f"""
    <screen name="Volume" position="1420,60" size="440,70" flags="wfNoBorder" backgroundColor="#FF000000" zPosition="10" resolution="1920,1080">
        <eLabel position="0,0" size="440,70" backgroundColor="{bg}" cornerRadius="35" />
        <ePixmap pixmap="{PLUGIN_PATH}/icons/audio.png" position="26,17" size="36,36" alphaTest="blend" scale="scale" zPosition="1" />
        <eLabel position="82,30" size="260,10" backgroundColor="{e2(T.TRACK)}" cornerRadius="5" zPosition="1" />
        {bar}
        <widget name="VolumeText" position="352,15" size="68,40" font="{FONT_SEMI};24" horizontalAlignment="center" verticalAlignment="center" foregroundColor="{e2(T.TEXT)}" backgroundColor="{bg}" transparent="1" zPosition="2" />
    </screen>"""


def muteSkin():
    T.applyTheme()
    return f"""
    <screen name="Mute" position="1790,60" size="70,70" flags="wfNoBorder" backgroundColor="#FF000000" zPosition="10" resolution="1920,1080">
        <eLabel position="0,0" size="70,70" backgroundColor="{e2('#E5484D')}" cornerRadius="35" />
        <ePixmap pixmap="{PLUGIN_PATH}/images/mute.png" position="15,15" size="40,40" alphaTest="blend" scale="scale" zPosition="1" />
    </screen>"""


def stateSkin(name="PVRState", module="Screens.PVRState"):
    """Pause / fast forward / slow motion (PVRState, TimeshiftState): a pill at the top left."""
    T.applyTheme()
    a, bg = e2(accent()), e2(T.BG)
    speed = f'<widget name="speed" position="200,10" size="120,50" font="{FONT_SEMI};26" foregroundColor="{a}" backgroundColor="{bg}" transparent="1" verticalAlignment="center" noWrap="1" zPosition="1" />' \
        if screenHas(module, name, "speed") else ""
    return f"""
    <screen name="{name}" position="60,60" size="340,70" flags="wfNoBorder" backgroundColor="#FF000000" zPosition="2" resolution="1920,1080">
        <eLabel position="0,0" size="340,70" backgroundColor="{bg}" cornerRadius="35" />
        <widget name="state" position="30,10" size="170,50" font="{FONT_BOLD};28" foregroundColor="{e2(T.TEXT)}" backgroundColor="{bg}" transparent="1" verticalAlignment="center" noWrap="1" zPosition="1" />
        {speed}
    </screen>"""


# Settings screens of the image (Setup subclasses): HeadE2 settings look.
# name: (module, class).  Yellow / blue keys are shown when the screen has
# them.
SETUP_SCREENS = {
    "InputDeviceSetup": ("Screens.InputDeviceSetup", "InputDeviceSetup"),
    "KeyboardSelection": ("Screens.InputDeviceSetup", "KeyboardSelection"),
    "RemoteControlType": ("Screens.InputDeviceSetup", "RemoteControlType"),
    "LocaleSettings": ("Screens.LocaleSelection", "LocaleSettings"),
    "NetworkAdapterSetup": ("Screens.NetworkSetup", "NetworkAdapterSetup"),
    "NetworkWiFiSetup": ("Screens.NetworkSetup", "NetworkWiFiSetup"),
    "DNSSettings": ("Screens.NetworkSetup", "DNSSettings"),
    "NetworkMountSetup": ("Screens.NetworkMounts", "NetworkMountSetup"),
    "NetworkCredentials": ("Screens.NetworkMounts", "NetworkCredentials"),
    "NetworkPassword": ("Screens.NetworkServices", "NetworkPassword"),
    "ParentalControlSetup": ("Screens.ParentalControlSetup", "ParentalControlSetup"),
    "ParentalControlChangePin": ("Screens.ParentalControlSetup", "ParentalControlChangePin"),
    "DeviceManagerSetup": ("Screens.DeviceManager", "DeviceManagerSetup"),
    "DeviceManagerMountPoints": ("Screens.DeviceManager", "DeviceManagerMountPoints"),
    "StorageDeviceAction": ("Screens.DeviceManager", "StorageDeviceAction"),
    "PluginBrowserSetup": ("Screens.PluginBrowser", "PluginBrowserSetup"),
    "ChkrootSlotManager": ("Screens.MultiBootManager", "ChkrootSlotManager"),
    "GPTSlotManager": ("Screens.MultiBootManager", "GPTSlotManager"),
    "KexecSlotManager": ("Screens.MultiBootManager", "KexecSlotManager"),
    "NativeSlotManager": ("Screens.MultiBootManager", "NativeSlotManager"),
    "UBISlotManager": ("Screens.MultiBootManager", "UBISlotManager"),
    "BlindscanScreen": ("Plugins.SystemPlugins.Blindscan.plugin", "Blindscan"),
    "HDMICECSetup": ("Screens.HDMICEC", "HDMICECSetup"),
    "VideoSetup": ("Screens.VideoMode", "VideoSetup"),
}
# Skin Settings: settings with the preview picture of the chosen skin.
PREVIEW_SCREENS = {"SkinSelection": ("Screens.SkinSelection", "SkinSelection")}

# The catalog first: no module run at boot.
SETUP_SCREENS = dict(SETUP_SCREENS, **SETTINGS_SCREENS)

# Other screens of the image: made from their own skin by restyle.py.
# name: (other skin names to start from, module, class with the skin in
# its code).
RESTYLED_SCREENS = {
    "InformationService": (("ServiceInformation", "Information"), "Screens.Information", "InformationService"),
    "ButtonSetup": ((), "Screens.ButtonSetup", "ButtonSetup"),
    "ButtonSetupSelect": ((), "Screens.ButtonSetup", "ButtonSetupSelect"),
    "InputDeviceSelection": ((), "Screens.InputDeviceSetup", "InputDeviceSelection"),
    "LocaleSelection": ((), "Screens.LocaleSelection", "LocaleSelection"),
    "NimSelection": ((), "Screens.Satconfig", "NimSelection"),
    "NimSetup": ((), "Screens.Satconfig", "NimSetup"),
    "ScanSimple": ((), "Screens.ScanSetup", "ScanSimple"),
    "ScanSetup": ((), "Screens.ScanSetup", "ScanSetup"),
    "Satfinder": ((), "Plugins.SystemPlugins.Satfinder.plugin", "Satfinder"),
    "PluginAction": (("PackageAction",), "Screens.PluginBrowser", "PluginAction"),
    "PackageAction": (("PluginAction",), "Screens.PluginBrowser", "PackageAction"),
    "SoftwareUpdate": ((), "Screens.SoftwareUpdate", "SoftwareUpdate"),
    "RunSoftwareUpdate": ((), "Screens.SoftwareUpdate", "RunSoftwareUpdate"),
    "FlashManager": (("FlashOnline",), "Screens.FlashManager", "FlashManager"),
    "FlashImage": ((), "Screens.FlashManager", "FlashImage"),
    "ImageBackup": ((), "Screens.ImageBackup", "ImageBackup"),
    "MultiBootManager": ((), "Screens.MultiBootManager", "MultiBootManager"),
    "BackupScreen": ((), "Screens.BackupRestore", "BackupScreen"),
    "BackupSelection": ((), "Screens.BackupRestore", "BackupSelection"),
    "RestoreMenu": ((), "Screens.BackupRestore", "RestoreMenu"),
    "NetworkOverview": ((), "Screens.NetworkSetup", "NetworkOverview"),
    "NetworkMountsOverview": ((), "Screens.NetworkMounts", "NetworkMountsOverview"),
    "NetworkShares": ((), "Screens.NetworkMounts", "NetworkShares"),
    "DeviceManager": ((), "Screens.DeviceManager", "DeviceManager"),
    "ScriptRunner": ((), "Screens.ScriptRunner", "ScriptRunner"),
    "Console": ((), "Screens.Console", "Console"),
    "PowerTimerOverview": (("SchedulerOverview", "TimerOverview"), "Screens.Timers", "SchedulerOverview"),
    "SchedulerOverview": (("TimerOverview",), "Screens.Timers", "SchedulerOverview"),
    "CronTimers": ((), "Screens.CronTimer", "CronTimers"),
    "AutoTimerOverview": ((), "Plugins.Extensions.AutoTimer.AutoTimerOverview", "AutoTimerOverview"),
    "RecordTimerOverview": (("TimerOverview", "TimerEditList"), "Screens.Timers", "RecordTimerOverview"),
    "ServiceScan": ((), "Screens.ServiceScan", "ServiceScan"),
    "SDswap": ((), "Screens.SDswap", "SDswap"),
    "PackageFeedSelection": ((), "Screens.Opkg", "PackageFeedSelection"),
    "KexecInit": ((), "Screens.MultiBootManager", "KexecInit"),
    "ChkrootInit": (("KexecInit",), "Screens.MultiBootManager", "ChkrootInit"),
    "CCcamInfoMain": ((), "Screens.CCcamInfo", "CCcamInfoMain"),
    "OSCamInfo": ((), "Screens.OScamInfo", "OSCamInfo"),
    "QuickMenu": ((), "Screens.QuickMenu", "QuickMenu"),
    "AtileHDScreens": ((), "Plugins.Extensions.AtileHD.plugin", "AtileHDScreens"),
    "PluginBrowserList": (("PluginBrowser",), "Screens.PluginBrowser", "PluginBrowser"),
    "PluginBrowserGrid": (("PluginBrowser",), "Screens.PluginBrowser", "PluginBrowser"),
    "PluginBrowser": ((), "Screens.PluginBrowser", "PluginBrowser"),
    "PackageActionLog": (("PluginActionLog",), "Screens.PluginBrowser", "PackageActionLog"),
    "IpkgInstaller": ((), "Screens.Opkg", "IpkgInstaller"),
    "TimerLog": ((), "Screens.Timers", "TimerLog"),
    "TaskList": ((), "Screens.TaskList", "TaskList"),
    "LogManager": ((), "Screens.LogManager", "LogManager"),
    "HarddiskSelection": ((), "Screens.HarddiskSetup", "HarddiskSelection"),
    "NetworkWiFiScan": ((), "Screens.NetworkSetup", "NetworkWiFiScan"),
    "NetworkTest": ((), "Screens.NetworkSetup", "NetworkTest"),
    "NetworkLogScreen": ((), "Screens.NetworkServices", "NetworkLogScreen"),
    "OSCamEntitlements": ((), "Screens.OScamInfo", "OSCamEntitlements"),
    "OSCamInfoLog": ((), "Screens.OScamInfo", "OSCamInfoLog"),
    "OSCamInfoCapability": ((), "Screens.OScamInfo", "OSCamInfoCapability"),
    "SoftwareManagerInfo": ((), "Screens.BackupRestore", "SoftwareManagerInfo"),
    "installedPlugins": ((), "Screens.BackupRestore", "installedPlugins"),
    "RestorePlugins": ((), "Screens.BackupRestore", "RestorePlugins"),
    # Plugins found on most images.
    "MainSettingsView": ((), "Plugins.Extensions.MyMetrixLite.MainSettingsView", "MainSettingsView"),
    "MetrixSettingsView": ((), "Plugins.Extensions.MyMetrixLite.OtherSettingsView", "OtherSettingsView"),
    "ColorsSettingsView": ((), "Plugins.Extensions.MyMetrixLite.ColorsSettingsView", "ColorsSettingsView"),
    "EPGImportSources": ((), "Plugins.Extensions.EPGImport.plugin", "EPGImportSources"),
    "EPGImportLog": ((), "Plugins.Extensions.EPGImport.plugin", "EPGImportLog"),
    "filtersServicesSetup": ((), "Plugins.Extensions.EPGImport.filtersServices", "filtersServicesSetup"),
}
RESTYLED_SCREENS.update({name: (("Information",), module, className)
                        for name, (module, className) in INFORMATION_SCREENS.items()})

# Softcam / cardserver settings: Setup look with the yellow (restart) key, and for the softcam
# the blue (info) key and the ECM information under the description.
SOFTCAM_SCREENS = {
    "SoftcamSetup": ("key_yellow", "key_blue", "info"),
    "CardserverSetup": ("key_yellow",),
}

# Choice lists that some images and plugins open with their own skin name.
CHOICE_SCREENS = (
    "ExtensionsList",
    "EPGExtensionsList",
    "RecordTimerQuestion",
    "EventViewContextMenuChoiceBox")

# Groups of screens the user can leave with the skin's look (HeadE2 settings, under
# "System screens with HeadE2 look").  Found from the screen's module.
GROUP_MODULES = {
    "information": (
        "Screens.Information",
    ),
    "network": (
        "Screens.NetworkSetup",
        "Screens.NetworkMounts",
        "Screens.NetworkServices",
        "Screens.RestartNetwork"),
    "devices": (
        "Screens.DeviceManager",
        "Screens.HarddiskSetup",
        "Screens.SDswap",
        "Screens.SwapManager",
        "Screens.FlashExpander",
        "Screens.InputDeviceSetup"),
    "software": (
        "Screens.PluginBrowser",
        "Screens.SoftwareUpdate",
        "Screens.FlashManager",
        "Screens.ImageBackup",
        "Screens.MultiBootManager",
        "Screens.BackupRestore",
        "Screens.Opkg",
        "Screens.FactoryReset",
        "Screens.TaskList",
        "Screens.LogManager"),
    "tuner": (
        "Screens.Satconfig",
        "Screens.ScanSetup",
        "Screens.ServiceScan",
        "Screens.SetupFallbacktuner",
        "Plugins.SystemPlugins.Satfinder",
        "Plugins.SystemPlugins.Blindscan",
        "Plugins.SystemPlugins.FastScan",
        "Plugins.SystemPlugins.LCNScanner",
        "Plugins.SystemPlugins.SatelliteEquipmentControl",
        "Plugins.SystemPlugins.DiseqcTester"),
    "timers": (
        "Screens.Timers",
        "Screens.CronTimer",
        "Screens.TimerEntry",
        "Screens.DateTimeInput",
        "RecordTimer",
        "Scheduler",
        "Plugins.Extensions.AutoTimer"),
    "softcam": (
        "Screens.SoftcamSetup",
        "Screens.CCcamInfo",
        "Screens.OScamInfo"),
    "plugins": (
        "Plugins.",
    ),
}
GROUPS = (
    "settings",
    "information",
    "network",
    "devices",
    "software",
    "tuner",
    "timers",
    "softcam",
    "plugins",
    "other")


def screenGroup(name):
    """The group of a system screen: 'settings' for other settings pages, 'other' for the rest."""
    module = (SETUP_SCREENS.get(name) or PREVIEW_SCREENS.get(name)
              or RESTYLED_SCREENS.get(name, (None, ""))[1:] or ("",))[0]
    if name in SOFTCAM_SCREENS:
        module = "Screens.SoftcamSetup"
    if name == "AglareSetup":
        module = "Plugins.Extensions.Aglare.plugin"
    if name == "AtileHD_Config":
        return "settings"
    for group, modules in GROUP_MODULES.items():
        if any(
            module == prefix or module.startswith(
                prefix if prefix.endswith(".") else prefix +
                ".") for prefix in modules):
            return group
    return "settings" if name in SETUP_SCREENS or name in PREVIEW_SCREENS else "other"


def groupSwitch(group):
    """config.plugins.HeadE2.skin<Group>: off leaves that group of screens with the skin's look."""
    return getattr(cfg, "skin" + group.capitalize(), None)


def moduleExists(module):
    """True when the module is installed, without running it (no side effects at boot): its
    file is looked for under enigma2's python folder; find_spec() only when that can't say."""
    try:
        from os.path import abspath, exists, join
        root = abspath(join(PLUGIN_PATH, "..", "..", ".."))
        base = join(root, *module.split("."))
        if any(
            exists(
                base +
                ending) for ending in (
                ".py",
                ".pyc",
                ".so",
                "/__init__.py",
                "/__init__.pyc")):
            return True
        if module.startswith(
            ("Plugins.",
             "Screens.",
             "Components.")) and exists(
            join(
                root,
                module.split(".")[0])):
            # enigma2's own folders are there and the file is not: not
            # installed.
            return False
    except Exception:
        pass
    try:
        from importlib.util import find_spec
        return find_spec(module) is not None
    except Exception:
        return False


def settingsScreenSkin(name):
    """Setup look for a settings screen of the image, with only the widgets that screen has.
    The catalog says which widgets (base classes included); the screen's own module is not run."""
    entry = SETUP_SCREENS[name]
    module, className = entry[:2]
    if len(entry) > 2:
        if not moduleExists(module):
            return None  # Not in this image: the skin's look stays.
        has = set(entry[2])
    else:
        has = {
            widget for widget in (
                "description",
                "footnote",
                "HelpWindow",
                "key_yellow",
                "key_blue") if screenHas(
                module,
                className,
                widget)}
        if not screenHas(module, className, "config"):
            return None
    return setupSkin(
        name,
        extraKeys=sorted(
            has & {
                "key_yellow",
                "key_blue"}),
        widgets=has)


_defaultScreens = {}


def defaultScreens():
    """The screens of OpenATV's skin_default.xml (the same on every box, whatever the skin)."""
    if not _defaultScreens:
        try:
            from Tools.Directories import SCOPE_SKINS, resolveFilename
            from xml.etree.ElementTree import parse
            root = parse(
                resolveFilename(
                    SCOPE_SKINS,
                    "skin_default.xml")).getroot()
            for screen in root.iter("screen"):
                if screen.get("name"):
                    _defaultScreens.setdefault(screen.get("name"), screen)
        except Exception:
            _defaultScreens["-"] = None  # Not there: don't look again.
    return _defaultScreens


def originalScreens(name, alternatives, module, className):
    """The screen elements to start from, best first, with their folders.  The look must not
    depend on the installed skin (every skin builds its screens its own way: panels, templates,
    key variants...), so first come the sources that are the same on every box: the skin
    written in the screen's code, then OpenATV's skin_default.xml.  The installed skin's own
    screen (kept by apply() before HeadE2 replaces it) is the last resort, for screens that
    have neither."""
    try:
        from importlib import import_module
        code = getattr(getattr(import_module(module), className), "skin", None)
        if isinstance(code, str) and code.strip():
            element = fromstring(code.strip())
            element.set("name", name)
            yield element, "/usr/share/enigma2/", "code"
    except ImportError:
        pass  # Screen (or plugin) not in this image.
    except Exception:
        print_exc()
    defaults = defaultScreens()
    for candidate in (name,) + tuple(alternatives):
        if defaults.get(candidate) is not None:
            yield defaults[candidate], "/usr/share/enigma2/", "default"
    try:
        import skin
        for candidate in (name,) + tuple(alternatives):
            found = _originals.get(
                candidate) if candidate in _originals else skin.domScreens.get(candidate)
            if found is not None:
                yield found[0], found[1], "skin"
    except Exception:
        print_exc()


NO_ANIMATION = (
    "PackageAction",
    "PluginAction",
    "PluginBrowser",
    "PluginBrowserList",
    "PluginBrowserGrid")


def restyledSkin(name):
    """Every source is converted and the one that shows most of what the screen has wins
    (OpenATV's own skins first when equal).  A source written with expressions restyle() does
    not know is skipped."""
    from .restyle import restyle
    alternatives, module, className = RESTYLED_SCREENS[name]
    T.applyTheme()
    names = screenNames(module, className)
    best, bestScore = None, (-1, False, -1)
    for element, path, kind in originalScreens(
            name, alternatives, module, className):
        # A copy: the original stays as it is.
        element = fromstring(tostring(element))
        element.set("name", name)
        xml = restyle(element, header(), names)
        if not xml:
            continue
        if names is None:
            # The screen can't be read: the first that converts.
            return xml, path
        page = fromstring(xml)
        shown = [widget.get("name") or widget.get("source") for widget in page.iter(
            "widget") if not widget.get("objectTypes")]
        labels = sum(1 for label in page.iter("eLabel") if label.get(
            "text") and not label.get("objectTypes"))
        # What the screen has first; with the same, OpenATV's own skin in the code (the same on
        # every box); then how much of it (several bars of one source, text
        # labels).
        score = (len({item for item in shown if item in names}),
                 kind == "code", len(shown) + labels)
        debug(
            f"{name}: source {kind} ({path}) shows {score[0]} of the screen's widgets, {score[2]} items")
        if score > bestScore:
            best, bestScore = (xml, path), score
    if best and name in NO_ANIMATION:
        # They show the 'please wait' bar while they open: no opening animation
        # under it.
        best = (
            best[0].replace(
                f'<screen name="{name}"',
                f'<screen name="{name}" animationMode="disable"',
                1),
            best[1])
    return best


# Screens left with the skin's look while the classic menu (BLUE in the HeadE2 home) is open:
# the TV overlays stay HeadE2's, everything opened from the classic menu
# is the image's.
OVERLAYS = (
    "InfoBar",
    "AudioSelection",
    "Volume",
    "Mute",
    "PVRState",
    "TimeshiftState")

SKINS = {
    "Setup": ("setupSkin", setupSkin),
    "InfoBar": ("infobarSkin", infobarSkin),
    "AudioSelection": ("audioSkin", audioSkin),
    "MessageBox": ("dialogSkin", messageSkin),
    "MessageBoxSimple": ("dialogSkin", lambda: messageSkin("MessageBoxSimple")),
    "MessageBoxModal": ("dialogSkin", lambda: messageSkin("MessageBoxModal")),
    "ChoiceBox": ("dialogSkin", choiceSkin),
    "InputBox": ("dialogSkin", inputSkin),
    "Processing": ("dialogSkin", processingSkin),
    "Volume": ("osdSkin", volumeSkin),
    "Mute": ("osdSkin", muteSkin),
    "PVRState": ("osdSkin", stateSkin),
    "TimeshiftState": ("osdSkin", lambda: stateSkin("TimeshiftState")),
}
SKINS.update({name: ("dialogSkin", lambda name=name: choiceSkin(name))
             for name in CHOICE_SCREENS})
SKINS.update({name: ("systemSkin", lambda name=name: settingsScreenSkin(name))
             for name in SETUP_SCREENS})
SKINS.update({name: ("systemSkin", lambda name=name: restyledSkin(name))
             for name in RESTYLED_SCREENS})
SKINS.update({name: ("systemSkin", lambda name=name: setupSkin(name, preview=True))
             for name in PREVIEW_SCREENS if moduleExists(PREVIEW_SCREENS[name][0])})
if moduleExists("Plugins.Extensions.AtileHD.plugin"):
    SKINS["AtileHD_Config"] = ("systemSkin", atileSetupSkin)
if moduleExists("Plugins.Extensions.Aglare.plugin"):
    SKINS["AglareSetup"] = ("systemSkin", aglareSetupSkin)
SKINS.update({name: ("systemSkin",
                     lambda name=name,
                     has=has: setupSkin(name,
                                        extraKeys=has[:-1] if "info" in has else has,
                                        widgets=("description",
                                                 "footnote",
                                                 "HelpWindow") + has)) for name,
              has in SOFTCAM_SCREENS.items()})


def wanted(name, switch):
    """True when the screen is to have the HeadE2 look: plugin on, its switch on and, for a
    system screen, its group on."""
    option = getattr(cfg, switch, None)
    if not cfg.enabled.value or option is None or not option.value:
        return False
    if switch == "systemSkin":
        group = groupSwitch(screenGroup(name))
        return group is None or group.value
    return True


def _restore(skin, name):
    original = _originals.pop(name, None)
    if original is None:
        skin.domScreens.pop(name, None)
    else:
        skin.domScreens[name] = original


_repaint = []
_started = []


def logStart():
    """Once: version, image, skin and screen size, the first lines to look at in the log."""
    if _started:
        return
    _started.append(True)
    try:
        from . import PLUGIN_VERSION
        details = [f"HeadE2 {PLUGIN_VERSION}"]
        try:
            from Components.SystemInfo import BoxInfo
            details.append(
                f"image {BoxInfo.getItem('distro', '?')} {BoxInfo.getItem('imageversion', '')} {BoxInfo.getItem('imagebuild', '')}".rstrip())
            details.append(f"box {BoxInfo.getItem('machinebuild', '?')}")
        except Exception:
            pass
        try:
            from Components.config import config
            details.append(f"skin {config.skin.primary_skin.value}")
        except Exception:
            pass
        try:
            from enigma import getDesktop
            size = getDesktop(0).size()
            details.append(f"screen {size.width()}x{size.height()}")
        except Exception:
            pass
        details.append(f"debug log {'on' if cfg.debug.value else 'off'}")
        log(", ".join(details) + ".  Log: /tmp/HeadE2.log")
    except Exception:
        print_exc()


def repaintBehindProcessing():
    """The 'please wait' bar (Processing) is shown while a screen opens (plugin and package
    management...).  On some boxes the screen under it is then left unpainted (black, only the
    widgets that change appear).  After the bar hides, the screen on top is painted again."""
    try:
        from Screens.Processing import Processing
    except ImportError:
        return
    if getattr(Processing, "headE2Repaint", False):
        return
    original = Processing.hideProgress

    def hideProgress(self, *args, **kwargs):
        result = original(self, *args, **kwargs)
        try:
            session = self.processingDialog.session
            dialog = getattr(session, "current_dialog", None)

            def repaint():
                for screen in (
                    dialog,
                    getattr(
                        session,
                        "current_dialog",
                        None)):
                    instance = getattr(screen, "instance", None)
                    if instance is not None:
                        instance.invalidate()
            repaint()
            debug(
                f"'Please wait' bar hidden: {dialog.__class__.__name__ if dialog else 'no screen'} painted again")
            from enigma import eTimer
            timer = eTimer()
            timer.callback.append(repaint)
            timer.start(150, True)
            _repaint[:] = [timer]  # Keeps the timer alive until it fires.
        except Exception:
            print_exc()
        return result
    Processing.hideProgress = hideProgress
    Processing.headE2Repaint = True


def logOpenedScreens():
    """With 'Debug log' on, every screen that opens is written in the HeadE2 log: its class and
    module, the skin names it asks for, and whether it got the HeadE2 look or the skin's.  That
    is what is needed to add a screen HeadE2 does not know."""
    try:
        from Screens.Screen import Screen
    except ImportError:
        return
    original = getattr(Screen, "applySkin", None)
    if original is None or getattr(Screen, "headE2Log", False):
        return

    def applySkin(self, *args, **kwargs):
        try:
            from .log import debugEnabled
            if debugEnabled() and not getattr(self, "headE2Logged", False):
                self.headE2Logged = True
                import skin
                names = self.skinName if isinstance(
                    self.skinName, list) else [self.skinName]
                used = next(
                    (name for name in names if name in skin.domScreens), None)
                look = "HeadE2" if used and skin.domScreens[used] is _built.get(
                    used) else ("skin's" if used else "skin in the code")
                log(f"Screen opened: {self.__class__.__name__} ({self.__class__.__module__}), skin names {names}, look: {look}{f' ({used})' if used else ''}")
        except Exception:
            print_exc()
        return original(self, *args, **kwargs)
    Screen.applySkin = applySkin
    Screen.headE2Log = True


def apply():
    """Puts the HeadE2 screens into the skin engine (or the originals back), as configured."""
    logStart()
    logOpenedScreens()
    repaintBehindProcessing()
    try:
        import skin
    except Exception:
        print_exc()
        return
    done, skipped = 0, []
    _suspended[0] = False
    _skipped.clear()
    for name, (switch, builder) in SKINS.items():
        try:
            if wanted(name, switch):
                if name not in _originals:
                    _originals[name] = skin.domScreens.get(name)
                built = builder()
                if built is None:
                    # Not in this image, or could not be made: the screen keeps
                    # the skin's look.
                    _restore(skin, name)
                    _built.pop(name, None)
                    skipped.append(name)
                    _skipped.add(name)
                    debug(
                        f"{name}: skin's look kept (not in this image, or no source could be converted)")
                    continue
                xml, path = built if isinstance(
                    built, tuple) else (
                    built, f"{PLUGIN_PATH}/")
                _built[name] = skin.domScreens[name] = (fromstring(xml), path)
                dump(name, xml, path)
                debug(f"{name}: HeadE2 look ({switch})")
                done += 1
            elif name in _originals:
                _restore(skin, name)
                _built.pop(name, None)
        except Exception:
            log(
                f"[HeadE2] Error: Unable to apply the HeadE2 look to '{name}'.")
            print_exc()
    # One line in the log: which screens have the HeadE2 look and which kept
    # the skin's.
    log(f"[HeadE2] HeadE2 look on {done} screens; kept the skin's look (not in this image or not convertible): {', '.join(sorted(skipped)) or 'none'}.")


# touch it and restart the GUI to get the screens HeadE2 made.
DUMP_FLAG = "/tmp/headE2_dump"
DUMP_PATH = "/tmp/HeadE2_screens"


def dump(name, xml, path):
    """For checking a screen on the box: with /tmp/headE2_dump present, every HeadE2 screen is
    written to /tmp/HeadE2_screens/<name>.xml (memory, gone at the next boot)."""
    try:
        from os import makedirs
        from os.path import exists
        if exists(DUMP_FLAG):
            makedirs(DUMP_PATH, exist_ok=True)
            with open(f"{DUMP_PATH}/{name}.xml", "w") as fd:
                fd.write(f"<!-- folder: {path} -->\n{xml}\n")
    except Exception:
        pass


def ensureApplied():
    """Puts the HeadE2 screens back where the skin engine lost them (a skin reloaded, or skin
    files of the image read, after HeadE2 started, as some images do with WQHD skins).  The
    screen found there becomes the original.  Cheap when nothing changed."""
    if _suspended[0]:
        return
    retrySkipped()
    try:
        import skin
        lost = [name for name, entry in _built.items(
        ) if skin.domScreens.get(name) is not entry]
        for name in lost:
            _originals[name] = skin.domScreens.get(name)
            skin.domScreens[name] = _built[name]
    except Exception:
        print_exc()
        return
    if lost:
        log(f"[HeadE2] The skin replaced {len(lost)} HeadE2 screens: HeadE2 look put back ({', '.join(sorted(lost)[:12])}{'...' if len(lost) > 12 else ''}).")


def retrySkipped():
    """apply() runs while enigma2 loads the plugins: a plugin screen (EPG import sources...) may
    not be readable yet.  Once the InfoBar is there, the screens left out are tried again."""
    if not _skipped:
        return
    try:
        import skin
    except Exception:
        return
    made = []
    for name in sorted(_skipped):
        switch, builder = SKINS[name]
        try:
            if not wanted(name, switch):
                continue
            built = builder()
            if built is None:
                continue
            xml, path = built if isinstance(
                built, tuple) else (
                built, f"{PLUGIN_PATH}/")
            if name not in _originals:
                _originals[name] = skin.domScreens.get(name)
            _built[name] = skin.domScreens[name] = (fromstring(xml), path)
            dump(name, xml, path)
            made.append(name)
        except Exception:
            print_exc()
    _skipped.difference_update(made)
    # One more try only: what is still left keeps the skin's look.
    _skipped.clear()
    if made:
        log(f"HeadE2 look on {len(made)} more screens now that the plugins are loaded: {', '.join(made)}.")


def suspend():
    """The skin's look for everything but the TV overlays (classic menu opened from HeadE2)."""
    try:
        import skin
        for name in _built:
            if name not in OVERLAYS and name in _originals:
                original = _originals[name]
                if original is None:
                    skin.domScreens.pop(name, None)
                else:
                    skin.domScreens[name] = original
        _suspended[0] = True
        log("Classic menu open: the screens keep the skin's look until it closes.")
    except Exception:
        print_exc()


def resume():
    """The HeadE2 look again, after suspend()."""
    if not _suspended[0]:
        return
    _suspended[0] = False
    log("Classic menu closed: HeadE2 look again.")
    try:
        import skin
        for name, entry in _built.items():
            skin.domScreens[name] = entry
    except Exception:
        print_exc()


def forget():
    """After a skin reload the engine has fresh originals."""
    _originals.clear()
    _built.clear()
