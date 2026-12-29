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

from . import PLUGIN_PATH, _, flatart
from . import theme as T
from .settings import cfg
from .compat import fixSkin
from .screenlist import INFORMATION_SCREENS, PLI_RESTYLED_SCREENS, PLI_SETTINGS_SCREENS, SETTINGS_SCREENS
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
    if not moduleName:
        return None  # Screen known only by its skin name (EGAMI panel).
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
    except (ImportError, AttributeError):
        # Screen (or plugin) not in this image (OpenPLi has other screen
        # names).
        pass
    except Exception:
        print_exc()
    return False


def classMissing(moduleName, className):
    """True when the module is in this image but the screen class is not (EGAMI and older
    OpenATV have Screens.Information without InformationMemory, InformationTuner...)."""
    if not moduleName:
        return False
    try:
        from importlib import import_module
        module = import_module(moduleName)
    except Exception:
        # Module not there or not readable now: decided elsewhere.
        return False
    return not hasattr(module, className)


def isEgami():
    """EGAMI (OpenATV-based, with its own panel screens)."""
    try:
        from os.path import isdir
        if isdir("/usr/lib/enigma2/python/EGAMI"):
            return True
        from Components.SystemInfo import BoxInfo
        return "egami" in str(BoxInfo.getItem("distro", "")).lower()
    except Exception:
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
    # 'note:<widget>': a text Label of the screen (e.g. 'introduction' of a scan screen) in the
    # panel on the right, where the description goes (under it when the screen
    # has one too).
    for note in (widget[5:]
                 for widget in widgets if widget.startswith("note:")):
        top, height = (890, 110) if "description" in widgets else (272, 600)
        optional += f'<widget name="{note}" position="1332,{top}" size="476,{height}" font="{FONT_REGULAR};25" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{e2(T.PANEL)}" transparent="1" zPosition="1" />'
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


def secondInfobarSkin(name="SecondInfoBar"):
    """Skin for the second info bar (OK twice), where the image draws it only from the session
    sources (OpenPLi).  It goes from the top of the screen down to the HeadE2 InfoBar (which
    starts at y 656): together they fill the screen.  Unlike the InfoBar it shows the TMDB
    backdrop and the programme details (year, genres, vote, director, cast).  OpenATV's
    SecondInfoBar has widgets of its own and keeps the skin's look."""
    if screenHas(
        "Screens.InfoBarGenerics",
        "SecondInfoBar",
        "FullDescription") or screenHas(
        "Screens.InfoBarGenerics",
        "SecondInfoBar",
            "epg_description"):
        return None
    from .theme import themedImagePath
    T.applyTheme()
    a = e2(accent())
    bg = e2(T.BG)
    try:
        from .infobar import register
        extras = register()
    except Exception:
        print_exc()
        extras = False
    text = f'backgroundColor="{bg}" transparent="1" zPosition="3"'
    width = 930  # Text column on the left; the backdrop fills the right.
    # With pillow the renderer blends the fades into the backdrop.
    fades = "" if flatart.AVAILABLE else f"""
        <ePixmap pixmap="{themedImagePath('fade_left')}" position="811,36" size="400,584" alphaTest="blend" scale="1" zPosition="2" />
        <ePixmap pixmap="{themedImagePath('fade_top')}" position="811,36" size="1039,160" alphaTest="blend" scale="1" zPosition="2" />"""
    tmdb = f"""
        <widget source="session.Event_Now" render="HeadE2Backdrop" position="811,36" size="1039,584" zPosition="1" />{fades}
        <widget source="session.Event_Now" render="HeadE2Facts" position="70,310" size="{width},34" font="{FONT_SEMI};23" foregroundColor="{a}" {text} noWrap="1" verticalAlignment="center" />
        <widget source="session.Event_Now" render="HeadE2Credits" position="70,498" size="{width},84" font="{FONT_REGULAR};20" foregroundColor="{e2(T.TEXT_3)}" {text} />""" if extras else ""
    now, nextLabel = _("On air"), _("Next")
    return f"""
    <screen name="{name}" position="0,0" size="1920,650" flags="wfNoBorder" backgroundColor="#FF000000" resolution="1920,1080">
        <eLabel position="40,30" size="1840,610" backgroundColor="{bg}" cornerRadius="30" zPosition="0" />
        {tmdb}
        <eLabel position="40,30" size="1840,6" backgroundColor="{a}" cornerRadius="3" zPosition="4" />
        <widget source="session.CurrentService" render="Picon" position="70,56" size="130,78" alphaTest="blend" zPosition="3">
            <convert type="ServiceName">Reference</convert>
        </widget>
        <widget source="session.CurrentService" render="Label" position="220,70" size="760,50" font="{FONT_SEMI};34" foregroundColor="{a}" {text} noWrap="1" verticalAlignment="center">
            <convert type="ServiceName">Name</convert>
        </widget>
        <widget source="global.CurrentTime" render="Label" position="1560,52" size="280,56" font="{FONT_SEMI};44" foregroundColor="{e2(T.TEXT)}" {text} horizontalAlignment="right">
            <convert type="ClockToText">Format:%H:%M</convert>
        </widget>
        <widget source="global.CurrentTime" render="Label" position="1440,108" size="400,30" font="{FONT_REGULAR};21" foregroundColor="{e2(T.TEXT_2)}" {text} horizontalAlignment="right" noWrap="1">
            <convert type="ClockToText">Format:%A %d %B</convert>
        </widget>
        <eLabel text="{now}" position="70,152" size="400,30" font="{FONT_SEMI};22" foregroundColor="{a}" {text} noWrap="1" />
        <widget source="session.Event_Now" render="Label" position="70,184" size="{width},56" font="{FONT_BOLD};40" foregroundColor="{e2(T.TEXT)}" {text} noWrap="1">
            <convert type="EventName">Name</convert>
        </widget>
        <widget source="session.Event_Now" render="Label" position="70,244" size="100,36" font="{FONT_SEMI};26" foregroundColor="{e2(T.TEXT)}" {text} noWrap="1">
            <convert type="EventTime">StartTime</convert>
            <convert type="ClockToText">Format:%H:%M</convert>
        </widget>
        <widget source="session.Event_Now" render="Label" position="160,244" size="200,36" font="{FONT_SEMI};26" foregroundColor="{e2(T.TEXT)}" {text} noWrap="1">
            <convert type="EventTime">EndTime</convert>
            <convert type="ClockToText">Format:- %H:%M</convert>
        </widget>
        <widget source="session.Event_Now" render="Label" position="{70 + width - 300},244" size="300,36" font="{FONT_REGULAR};24" foregroundColor="{e2(T.TEXT_3)}" {text} horizontalAlignment="right" noWrap="1">
            <convert type="EventTime">Remaining</convert>
            <convert type="RemainingToText"></convert>
        </widget>
        <eLabel position="70,290" size="{width},8" backgroundColor="{e2(T.TRACK)}" cornerRadius="4" zPosition="3" />
        <widget source="session.Event_Now" render="Progress" position="70,290" size="{width},8" foregroundColor="{a}" backgroundColor="{e2(T.TRACK)}" borderWidth="0" cornerRadius="4" zPosition="4">
            <convert type="EventTime">Progress</convert>
        </widget>
        <widget source="session.Event_Now" render="Label" position="70,350" size="{width},142" font="{FONT_REGULAR};22" foregroundColor="{e2(T.TEXT_2)}" {text}>
            <convert type="EventName">FullDescription</convert>
        </widget>
        <eLabel position="70,588" size="{width},2" backgroundColor="{e2(T.TRACK)}" zPosition="3" />
        <eLabel text="{nextLabel}" position="70,594" size="140,40" font="{FONT_SEMI};22" foregroundColor="{a}" {text} noWrap="1" verticalAlignment="center" />
        <widget source="session.Event_Next" render="Label" position="220,594" size="90,40" font="{FONT_SEMI};24" foregroundColor="{e2(T.TEXT_2)}" {text} noWrap="1" verticalAlignment="center">
            <convert type="EventTime">StartTime</convert>
            <convert type="ClockToText">Format:%H:%M</convert>
        </widget>
        <widget source="session.Event_Next" render="Label" position="320,594" size="{width - 250},40" font="{FONT_SEMI};26" foregroundColor="{e2(T.TEXT)}" {text} noWrap="1" verticalAlignment="center">
            <convert type="EventName">Name</convert>
        </widget>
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


# Shortens a list of choices to its entries (no empty half card for 4 items), then centres it.
# The row height comes from the list (the skin's ChoiceList font sets it).
CHOICE_APPLET = """
from enigma import eSize, ePoint, getDesktop
desktop = getDesktop(0).size()
f = desktop.width() / 1920.0
menu = self["list"]
try:
    rowHeight = menu.instance.getItemHeight()
except Exception:
    try:
        from skin import fonts
        rowHeight = int(getattr(menu, "itemHeight", 0) or fonts.get("ChoiceList", ("Regular", 20, 25))[2])
    except Exception:
        rowHeight = 0
rows = len(menu.list) if getattr(menu, "list", None) is not None else 0
size = menu.instance.size()
if rows and rowHeight > 0 and rows * rowHeight < size.height():
    listHeight = rows * rowHeight
    menu.instance.resize(eSize(size.width(), listHeight))
    width = self.instance.size().width()
    height = menu.instance.position().y() + listHeight + int(34 * f)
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


def favoritesSkin():
    """OAWeather's favourite places (BLUE in the weather settings): list of places with their
    coordinates, the four colour keys of the screen."""
    T.applyTheme()
    a = e2(accent())
    dots = ""
    for x, key in ((96, "key_red"), (420, "key_green"),
                   (744, "key_yellow"), (1068, "key_blue")):
        dots += f"""
        <ePixmap pixmap="{PLUGIN_PATH}/images/dot_{key[4:]}.png" position="{x},1043" size="18,18" alphaTest="blend" zPosition="1" />
        <widget source="{key}" render="Label" position="{x + 28},1032" size="280,40" font="{FONT_REGULAR};21" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{e2(T.BG)}" transparent="1" verticalAlignment="center" noWrap="1" zPosition="1" />"""
    return f"""
    <screen name="OAWeatherFavorites" position="0,0" size="1920,1080" flags="wfNoBorder" backgroundColor="{e2(T.BG)}" resolution="1920,1080">
        {header()}
        <widget source="headline" render="Label" position="390,52" size="820,52" font="{FONT_SEMI};30" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.BG)}" transparent="1" verticalAlignment="center" noWrap="1" zPosition="2" />
        <eLabel position="80,236" size="1760,6" backgroundColor="{a}" cornerRadius="3" zPosition="1" />
        <widget source="favoriteList" render="Listbox" position="80,262" size="1760,744" foregroundColor="{e2(T.TEXT)}" foregroundColorSelected="{e2(T.TEXT)}" backgroundColor="{e2(T.BG)}" backgroundColorSelected="{e2(T.PANEL_SEL)}" itemCornerRadiusSelected="16" scrollbarMode="showOnDemand" scrollbarWidth="6" scrollbarForegroundColor="{a}" scrollbarBackgroundColor="{e2(T.TRACK)}" enableWrapAround="1" transparent="1" zPosition="1">
            <convert type="TemplatedMultiContent">
                {{"template": [
                    MultiContentEntryText(pos=(28, 0), size=(1100, 72), font=0, flags=RT_VALIGN_CENTER, text=0),
                    MultiContentEntryText(pos=(1140, 0), size=(590, 72), font=1, flags=RT_HALIGN_RIGHT | RT_VALIGN_CENTER, text=1, color={int(T.TEXT_3[1:], 16)})
                ],
                "fonts": [gFont("{FONT_SEMI}", 28), gFont("{FONT_REGULAR}", 22)],
                "itemHeight": 72}}
            </convert>
        </widget>
        {dots}
        <eLabel text="EXIT" position="1440,1034" size="76,36" font="{FONT_SEMI};19" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.TRACK)}" cornerRadius="8" horizontalAlignment="center" verticalAlignment="center" />
        <eLabel text="{_("back")}" position="1526,1032" size="280,40" font="{FONT_REGULAR};21" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{e2(T.BG)}" transparent="1" verticalAlignment="center" noWrap="1" />
    </screen>"""


def historySkin(name="HistoryZapSelector"):
    """Skin for the channel history (RECALL key, OpenATV / EGAMI 'HistoryZapSelector'): a card on
    the right of the picture.  Rows of the image: 1 marker (current), 2 channel, 3 programme,
    4 description, 5 time and minutes left, 6 picon."""
    T.applyTheme()
    a = e2(accent())
    bg, sel = e2(T.BG), e2(T.PANEL_SEL)
    rows = ""
    for mode, selected in (("default", sel), ("notselected", bg)):
        rows += f"""
                <mode name="{mode}">
                    <rectangle index="2" position="4,4" size="712,104" backgroundColor="{bg}" backgroundColorSelected="{selected}" cornerRadius="16" />
                    <pixmap index="6" position="20,17" size="130,78" alpha="blend" scale="scale" />
                    <text index="2" position="170,10" size="480,34" font="0" verticalAlignment="center" wrap="ellipsis" foregroundColor="{e2(T.TEXT)}" foregroundColorSelected="{e2(T.TEXT)}" />
                    <text index="1" position="656,10" size="44,34" font="0" horizontalAlignment="center" verticalAlignment="center" foregroundColor="{a}" foregroundColorSelected="{a}" />
                    <text index="3" position="170,44" size="530,30" font="1" verticalAlignment="center" wrap="ellipsis" foregroundColor="{e2(T.TEXT_2)}" foregroundColorSelected="{e2(T.TEXT)}" />
                    <text index="5" position="170,74" size="530,28" font="2" verticalAlignment="center" wrap="ellipsis" foregroundColor="{e2(T.TEXT_3)}" foregroundColorSelected="{e2(T.TEXT_2)}" />
                </mode>"""
    dots = ""
    for x, key in ((60, "key_red"), (330, "key_green")):
        dots += f"""
        <ePixmap pixmap="{PLUGIN_PATH}/images/dot_{key[4:]}.png" position="{x},1003" size="18,18" alphaTest="blend" zPosition="1" />
        <widget source="{key}" render="Label" position="{x + 28},992" size="230,40" font="{FONT_REGULAR};21" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{bg}" transparent="1" verticalAlignment="center" noWrap="1" zPosition="1" />"""
    return f"""
    <screen name="{name}" position="1100,0" size="820,1080" flags="wfNoBorder" backgroundColor="#FF000000" resolution="1920,1080">
        <eLabel position="20,20" size="780,1040" backgroundColor="{bg}" cornerRadius="28" />
        <eLabel position="20,20" size="780,6" backgroundColor="{a}" cornerRadius="3" zPosition="1" />
        <ePixmap pixmap="{accentImagePath('logo')}" position="60,56" size="40,40" alphaTest="blend" scale="scale" zPosition="1" />
        <widget source="Title" render="Label" position="116,50" size="650,52" font="{FONT_SEMI};32" foregroundColor="{e2(T.TEXT)}" backgroundColor="{bg}" transparent="1" verticalAlignment="center" noWrap="1" zPosition="1" />
        <eLabel position="60,124" size="700,2" backgroundColor="{e2(T.TRACK)}" zPosition="1" />
        <widget source="menu" render="Listbox" position="50,140" size="720,840" itemHeight="112" backgroundColor="{bg}" backgroundColorSelected="{bg}" scrollbarMode="showOnDemand" scrollbarWidth="6" scrollbarForegroundColor="{a}" scrollbarBackgroundColor="{e2(T.TRACK)}" enableWrapAround="1" transparent="1" zPosition="1">
            <template name="Default" fonts="{FONT_SEMI};28,{FONT_REGULAR};23,{FONT_REGULAR};20" itemWidth="720" itemHeight="112">{rows}
            </template>
        </widget>
        {dots}
        <eLabel text="EXIT" position="600,994" size="76,36" font="{FONT_SEMI};19" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.TRACK)}" cornerRadius="8" horizontalAlignment="center" verticalAlignment="center" zPosition="1" />
    </screen>"""


def _epgKeys(named=False):
    """The four colour keys of the EPG screens: sources (EPGSelection) or Button widgets (GraphMultiEPG)."""
    keys = ""
    for x, key in ((96, "key_red"), (420, "key_green"),
                   (744, "key_yellow"), (1068, "key_blue")):
        what = f'name="{key}"' if named else f'source="{key}" render="Label"'
        keys += f"""
        <ePixmap pixmap="{PLUGIN_PATH}/images/dot_{key[4:]}.png" position="{x},1043" size="18,18" alphaTest="blend" zPosition="1" />
        <widget {what} position="{x + 28},1032" size="280,40" font="{FONT_REGULAR};21" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{e2(T.BG)}" transparent="1" verticalAlignment="center" noWrap="1" zPosition="1" />"""
    return keys + f"""
        <eLabel text="EXIT" position="1440,1034" size="76,36" font="{FONT_SEMI};19" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.TRACK)}" cornerRadius="8" horizontalAlignment="center" verticalAlignment="center" />
        <eLabel text="{_("back")}" position="1526,1032" size="280,40" font="{FONT_REGULAR};21" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{e2(T.BG)}" transparent="1" verticalAlignment="center" noWrap="1" />"""


def _epgEventPanel(x, y, width, height):
    """The highlighted programme on the right of the EPG list (the screen's 'Event' source)."""
    panel, a = e2(T.PANEL), e2(accent())
    text = f'backgroundColor="{panel}" transparent="1" zPosition="2"'
    inner = width - 64
    return f"""
        <eLabel position="{x},{y}" size="{width},{height}" backgroundColor="{panel}" cornerRadius="22" zPosition="1" />
        <widget source="Service" render="Label" position="{x + 32},{y + 26}" size="{inner},32" font="{FONT_SEMI};24" foregroundColor="{a}" {text} noWrap="1">
            <convert type="ServiceName">Name</convert>
        </widget>
        <widget source="Event" render="Label" position="{x + 32},{y + 64}" size="{inner},96" font="{FONT_BOLD};32" foregroundColor="{e2(T.TEXT)}" {text}>
            <convert type="EventName">Name</convert>
        </widget>
        <widget source="Event" render="Label" position="{x + 32},{y + 166}" size="90,32" font="{FONT_SEMI};24" foregroundColor="{e2(T.TEXT)}" {text} noWrap="1">
            <convert type="EventTime">StartTime</convert>
            <convert type="ClockToText">Format:%H:%M</convert>
        </widget>
        <widget source="Event" render="Label" position="{x + 118},{y + 166}" size="140,32" font="{FONT_SEMI};24" foregroundColor="{e2(T.TEXT)}" {text} noWrap="1">
            <convert type="EventTime">EndTime</convert>
            <convert type="ClockToText">Format:- %H:%M</convert>
        </widget>
        <widget source="Event" render="Label" position="{x + 260},{y + 166}" size="{inner - 228},32" font="{FONT_REGULAR};22" foregroundColor="{e2(T.TEXT_3)}" {text} horizontalAlignment="right" noWrap="1">
            <convert type="EventTime">StartTime</convert>
            <convert type="ClockToText">Format:%A %d %B</convert>
        </widget>
        <eLabel position="{x + 32},{y + 210}" size="{inner},6" backgroundColor="{e2(T.TRACK)}" cornerRadius="3" zPosition="2" />
        <widget source="Event" render="Progress" position="{x + 32},{y + 210}" size="{inner},6" foregroundColor="{a}" backgroundColor="{e2(T.TRACK)}" borderWidth="0" cornerRadius="3" zPosition="3">
            <convert type="EventTime">Progress</convert>
        </widget>
        <widget source="Event" render="Label" position="{x + 32},{y + 236}" size="{inner},{height - 262}" font="{FONT_REGULAR};22" foregroundColor="{e2(T.TEXT_2)}" {text}>
            <convert type="EventName">FullDescription</convert>
        </widget>"""


def epgSelectionSkin(name="EPGSelection"):
    """OpenPLi's EPG of a channel (and Multi EPG, name 'EPGSelectionMulti'): the list on the left,
    the highlighted programme on the right.  The screen and its keys are the image's."""
    T.applyTheme()
    a, bg = e2(accent()), e2(T.BG)
    listTop, tabs = 252, ""
    if name == "EPGSelectionMulti":
        # Now / next / later: the screen shows the *_button_sel of the chosen
        # one.
        for index, part in enumerate(("now", "next", "more")):
            x = 80 + index * 232
            tabs += f"""
        <widget name="{part}_button" position="{x},252" size="220,44" zPosition="1" />
        <widget name="{part}_button_sel" pixmap="{PLUGIN_PATH}/images/epg_tab.png" position="{x},252" size="220,44" alphaTest="blend" zPosition="1" />
        <widget name="{part}_text" position="{x},252" size="220,44" font="{FONT_SEMI};22" foregroundColor="{e2(T.TEXT)}" backgroundColor="{bg}" transparent="1" horizontalAlignment="center" verticalAlignment="center" zPosition="2" />"""
        tabs += f"""
        <widget name="date" position="800,252" size="380,44" font="{FONT_REGULAR};22" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{bg}" transparent="1" horizontalAlignment="right" verticalAlignment="center" zPosition="2" />"""
        listTop = 312
    return f"""
    <screen name="{name}" position="0,0" size="1920,1080" flags="wfNoBorder" backgroundColor="{bg}" resolution="1920,1080">
        {header()}
        <eLabel position="80,236" size="1760,6" backgroundColor="{a}" cornerRadius="3" zPosition="1" />{tabs}
        <widget name="list" position="80,{listTop}" size="1100,{1008 - listTop}" itemHeight="56" setEventItemFont="{FONT_SEMI};24" setEventTimeFont="{FONT_REGULAR};20" foregroundColor="{e2(T.TEXT)}" foregroundColorSelected="{e2(T.TEXT)}" backgroundColor="{bg}" backgroundColorSelected="{e2(T.PANEL_SEL)}" scrollbarMode="showOnDemand" scrollbarWidth="6" scrollbarForegroundColor="{a}" scrollbarBackgroundColor="{e2(T.TRACK)}" transparent="1" zPosition="1" />
        {_epgEventPanel(1210, 252, 630, 756)}
        {_epgKeys()}
    </screen>"""


def graphEpgSkin(name="GraphMultiEPG"):
    """OpenPLi's graphical Multi EPG (plugin GraphMultiEPG; 'GraphMultiEPGList' is its list mode):
    time bar, channels with their programmes, the highlighted programme under them.  The time bar
    and the list share x and width: the plugin measures the programmes from the time bar."""
    from .theme import accentName
    T.applyTheme()
    a, bg, panel, sel = e2(accent()), e2(T.BG), e2(T.PANEL), e2(T.PANEL_SEL)
    listHeight = 712 if name == "GraphMultiEPGList" else 520
    lines = "".join(f"""
        <widget name="timeline{index}" pixmap="{PLUGIN_PATH}/images/epg_line.png" position="80,300" size="2,{listHeight}" scale="1" alphaTest="blend" zPosition="2" />""" for index in range(6))
    details = "" if name == "GraphMultiEPGList" else f"""
        <eLabel position="80,840" size="1760,168" backgroundColor="{panel}" cornerRadius="22" zPosition="1" />
        <widget source="Event" render="Label" position="112,854" size="1100,40" font="{FONT_BOLD};28" foregroundColor="{e2(T.TEXT)}" backgroundColor="{panel}" transparent="1" noWrap="1" zPosition="2">
            <convert type="EventName">Name</convert>
        </widget>
        <widget source="Event" render="Label" position="1230,854" size="100,40" font="{FONT_SEMI};24" foregroundColor="{e2(T.TEXT)}" backgroundColor="{panel}" transparent="1" noWrap="1" verticalAlignment="center" zPosition="2">
            <convert type="EventTime">StartTime</convert>
            <convert type="ClockToText">Format:%H:%M</convert>
        </widget>
        <widget source="Event" render="Label" position="1320,854" size="140,40" font="{FONT_SEMI};24" foregroundColor="{e2(T.TEXT)}" backgroundColor="{panel}" transparent="1" noWrap="1" verticalAlignment="center" zPosition="2">
            <convert type="EventTime">EndTime</convert>
            <convert type="ClockToText">Format:- %H:%M</convert>
        </widget>
        <widget source="Event" render="Label" position="1460,854" size="348,40" font="{FONT_REGULAR};22" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{panel}" transparent="1" horizontalAlignment="right" noWrap="1" verticalAlignment="center" zPosition="2">
            <convert type="EventTime">StartTime</convert>
            <convert type="ClockToText">Format:%A %d %B</convert>
        </widget>
        <widget source="Event" render="Label" position="112,900" size="1696,96" font="{FONT_REGULAR};22" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{panel}" transparent="1" zPosition="2">
            <convert type="EventName">ExtendedDescription</convert>
        </widget>"""
    return f"""
    <screen name="{name}" position="0,0" size="1920,1080" flags="wfNoBorder" backgroundColor="{bg}" resolution="1920,1080">
        {header()}
        <eLabel position="80,236" size="1760,6" backgroundColor="{a}" cornerRadius="3" zPosition="1" />
        <widget name="timeline_text" position="80,254" size="1760,40" font="{FONT_SEMI};22" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{bg}" zPosition="1" />
        <widget name="list" position="80,300" size="1760,{listHeight}" EntryFont="{FONT_REGULAR};22" ServiceFont="{FONT_SEMI};24" EntryForegroundColor="{e2(T.TEXT)}" EntryForegroundColorSelected="{e2(T.TEXT)}" EntryBackgroundColor="{panel}" EntryBackgroundColorSelected="{sel}" EntryBackgroundColorNow="{e2(T.TRACK)}" EntryBorderColor="{bg}" EventBorderWidth="2" ServiceForegroundColor="{e2(T.TEXT)}" ServiceForegroundColorSelected="{a}" ServiceBackgroundColor="{bg}" ServiceBackgroundColorSelected="{panel}" ServiceBorderColor="{bg}" ServiceBorderWidth="2" foregroundColor="{e2(T.TEXT)}" backgroundColor="{bg}" scrollbarMode="showNever" zPosition="1" />{lines}
        <widget name="timeline_now" pixmap="{PLUGIN_PATH}/images/epg_now_{accentName()}.png" position="80,292" size="20,{listHeight + 8}" scale="1" alphaTest="blend" zPosition="3" />{details}
        {_epgKeys(named=True)}
    </screen>"""


def nimSkin():
    """'Choose a tuner' (NimSelection, OpenATV / OpenPLi / EGAMI): one card per tuner, its name and
    its settings in big text.  Rows of the image: 1 name, 2 description (several lines)."""
    T.applyTheme()
    a, bg = e2(accent()), e2(T.BG)
    keys = ""
    for x, key in ((96, "key_red"), (420, "key_green")):
        keys += f"""
        <widget source="{key}" render="Pixmap" pixmap="{PLUGIN_PATH}/images/dot_{key[4:]}.png" position="{x},1043" size="18,18" alphaTest="blend" zPosition="1" objectTypes="{key},StaticText">
            <convert type="ConditionalShowHide" />
        </widget>
        <widget source="{key}" render="Label" position="{x + 28},1032" size="280,40" font="{FONT_REGULAR};21" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{bg}" transparent="1" verticalAlignment="center" noWrap="1" zPosition="1" objectTypes="{key},StaticText" />"""
    return f"""
    <screen name="NimSelection" position="0,0" size="1920,1080" flags="wfNoBorder" backgroundColor="{bg}" resolution="1920,1080">
        {header()}
        <eLabel position="80,236" size="1760,6" backgroundColor="{a}" cornerRadius="3" zPosition="1" />
        <widget source="nimlist" render="Listbox" position="80,256" size="1760,750" foregroundColor="{e2(T.TEXT)}" foregroundColorSelected="{e2(T.TEXT)}" backgroundColor="{bg}" backgroundColorSelected="{e2(T.PANEL_SEL)}" itemCornerRadiusSelected="18" scrollbarMode="showOnDemand" scrollbarWidth="6" scrollbarForegroundColor="{a}" scrollbarBackgroundColor="{e2(T.TRACK)}" enableWrapAround="1" zPosition="1">
            <convert type="TemplatedMultiContent">
                {{"template": [
                    MultiContentEntryText(pos=(32, 16), size=(1680, 42), font=0, flags=RT_HALIGN_LEFT | RT_VALIGN_CENTER, text=1),
                    MultiContentEntryText(pos=(32, 62), size=(1680, 84), font=1, flags=RT_HALIGN_LEFT | RT_WRAP, text=2, color={int(T.TEXT_2[1:], 16)})
                ],
                "fonts": [gFont("{FONT_SEMI}", 30), gFont("{FONT_REGULAR}", 23)],
                "itemHeight": 160}}
            </convert>
        </widget>
        {keys}
        <eLabel text="EXIT" position="1440,1034" size="76,36" font="{FONT_SEMI};19" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.TRACK)}" cornerRadius="8" horizontalAlignment="center" verticalAlignment="center" />
        <eLabel text="{_("back")}" position="1526,1032" size="280,40" font="{FONT_REGULAR};21" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{bg}" transparent="1" verticalAlignment="center" noWrap="1" />
    </screen>"""


def choiceSkin(name="ChoiceBox"):
    """Lists of choices (ChoiceBox, also the extensions list on long BLUE)."""
    T.applyTheme()
    a, bg = e2(accent()), e2(T.BG)
    applet = CHOICE_APPLET.replace(
        "&",
        "&amp;").replace(
        "<",
        "&lt;").replace(
            ">",
        "&gt;")
    return f"""
    <screen name="{name}" position="center,center" size="1100,800" flags="wfNoBorder" backgroundColor="{bg}" cornerRadius="26" resolution="1920,1080">{_card(1100, bg, a)}
        <widget source="Title" render="Label" position="48,30" size="1004,50" font="{FONT_SEMI};30" foregroundColor="{a}" backgroundColor="{bg}" transparent="1" noWrap="1" zPosition="1" />
        <widget name="text" position="48,90" size="1004,76" font="{FONT_REGULAR};24" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{bg}" transparent="1" zPosition="1" />
        <widget name="list" position="40,176" size="1020,590" foregroundColor="{e2(T.TEXT)}" foregroundColorSelected="{e2(T.TEXT)}" backgroundColor="{bg}" backgroundColorSelected="{e2(T.PANEL_SEL)}" itemCornerRadiusSelected="12" scrollbarMode="showOnDemand" scrollbarWidth="6" scrollbarForegroundColor="{a}" scrollbarBackgroundColor="{e2(T.TRACK)}" transparent="1" zPosition="1" />
        <applet type="onLayoutFinish">{applet}</applet>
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
    "NimSetup": ((), "Screens.Satconfig", "NimSetup"),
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

# EGAMI panel screens (EGAMI is closed: no module to read).  Made from the installed skin's own
# screen, only on EGAMI.  name: group of the HeadE2 settings.
EGAMI_SCREENS = {
    "EgamiMainPanel": "other",
    "EGGreenPanel": "other",
    "EGAMIMainNews": "other",
    "EGAMIUpdateInfo": "software",
    "EGAMIBackupPanel": "software",
    "EGAMIBackupPanel_Step2": "software",
    "EGAMIRestorePanel_Step1": "software",
    "EGFullBackup": "software",
    "DownloadOnLineImage": "software",
    "EGAMIChooseOnLineImage": "software",
    "EGAMIBootImageChoose": "software",
    "EGAMIBootImageInstall": "software",
    "EGAMIBootInstallation": "software",
    "EgamiBootLogoSelector": "software",
    "EGAddonMenu": "software",
    "EGAddonInfo": "software",
    "EGAddonRemove": "software",
    "EG_InternetAddons": "software",
    "EG_Manual_installation": "software",
    "EG_PrzegladaczAddonow": "software",
    "EGDeviceManager": "devices",
    "EGDeviceManager_Setup": "devices",
    "EGAMI_UsbFormat": "devices",
    "EGAMISwap": "devices",
    "EGSwapManager": "devices",
    "EGNetBrowser": "network",
    "EGDropbearConfig": "network",
    "EmuManager": "softcam",
    "EGSoftCamInfo": "softcam",
    "EGEmuInfoScript": "softcam",
    "EGCCcamConfigEdit": "softcam",
    "EGKernelInfo": "information",
    "EGProcessInfo": "information",
    "EGStreamInfo": "information",
    "EGEnigma2ConfigInfo": "information",
    "EGScript": "other",
}
if isEgami():
    RESTYLED_SCREENS.update({name: ((), "", "") for name in EGAMI_SCREENS})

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
    if name == "OAWeatherFavorites":
        # Same switch as the weather settings it opens from.
        return screenGroup("WeatherSettingsView")
    if name in EGAMI_SCREENS:
        return EGAMI_SCREENS[name]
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


# OpenPLi screens (screenlist.PLI_*): where the OpenATV entry is missing or not in the image,
# and on images with OpenPLi's screen layout (LanguageSelection instead of
# LocaleSelection).
PLI_LAYOUT = moduleExists("Screens.LanguageSelection") and not moduleExists(
    "Screens.LocaleSelection")


def _mergePli(target, pli):
    for name, entry in pli.items():
        current = target.get(name)
        module = current[1] if current is not None and isinstance(
            current[0], tuple) else (current[0] if current else None)
        if current is None or PLI_LAYOUT or not moduleExists(module):
            target[name] = entry


if PLI_LAYOUT:  # OpenATV / OE-Alliance keep exactly their own lists.
    _mergePli(SETUP_SCREENS, PLI_SETTINGS_SCREENS)
    for _name in PLI_SETTINGS_SCREENS:
        # A settings screen on OpenPLi: Setup look.
        RESTYLED_SCREENS.pop(_name, None)
    _mergePli(RESTYLED_SCREENS,
              {name: entry for name,
               entry in PLI_RESTYLED_SCREENS.items() if name not in SETUP_SCREENS})


def expandPanels(element, depth=0):
    """Puts the widgets of <panel name="..."/> in place, as the skin engine does (OpenPLi's
    skins keep picture, title and buttons of most screens in panels)."""
    try:
        import skin
    except Exception:
        return element
    for parent in list(element.iter()):
        for index, child in reversed(list(enumerate(list(parent)))):
            if child.tag != "panel" or not child.get("name") or depth > 4:
                continue
            found = skin.domScreens.get(child.get("name"))
            parent.remove(child)
            if found is None:
                continue
            panel = expandPanels(fromstring(tostring(found[0])), depth + 1)
            for offset, item in enumerate(list(panel)):
                parent.insert(index + offset, item)
    return element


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
        if module:
            from importlib import import_module
            code = getattr(
                getattr(
                    import_module(module),
                    className),
                "skin",
                None)
            if isinstance(code, str) and code.strip():
                element = fromstring(code.strip())
                element.set("name", name)
                yield element, "/usr/share/enigma2/", "code"
    except (ImportError, AttributeError):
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
    if classMissing(module, className):
        debug(f"{name}: {module} has no {className} in this image")
        return None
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


# OpenPLi's channel information (Screens/ServiceInfo.py).  Its list takes font and
# columns from the skin's fonts/parameters, so they are set while the
# HeadE2 look is on.
_serviceInfoSaved = {}


def _serviceInfoParameters(on):
    try:
        import skin
        from enigma import getDesktop
        f = getDesktop(0).size().width() / 1920.0
        values = {
            ("fonts", "ServiceInfo"): (FONT_REGULAR, int(26 * f), int(48 * f)),
            ("parameters", "ServiceInfoLeft"): (0, 0, int(560 * f), int(48 * f)),
            ("parameters", "ServiceInfoRight"): (int(580 * f), 0, int(1120 * f), int(48 * f)),
            ("parameters", "ServiceInfoAltColor"): int(e2(accent())[1:], 16),
        }
        for (table, key), value in values.items():
            store = getattr(skin, table)
            if on:
                _serviceInfoSaved.setdefault((table, key), store.get(key))
                store[key] = value
            elif (table, key) in _serviceInfoSaved:
                old = _serviceInfoSaved.pop((table, key))
                if old is None:
                    store.pop(key, None)
                else:
                    store[key] = old
    except Exception:
        print_exc()


def serviceInfoSkin(name="ServiceInfo"):
    """HeadE2 page for OpenPLi's channel information; None where the screen does not exist."""
    if not moduleExists("Screens.ServiceInfo"):
        return None
    from .ui import KEY_COLORS
    _serviceInfoParameters(True)
    T.applyTheme()
    panel = e2(T.PANEL)
    # The "simple" version (no tuner data) never has the BLUE button.
    colors = (
        "red",
        "green",
        "yellow") if name == "ServiceInfoSimple" else (
        "red",
        "green",
        "yellow",
        "blue")
    keys = "".join(f"""
        <eLabel position="{96 + i * 440},1010" size="18,18" backgroundColor="{KEY_COLORS[color]}" cornerRadius="9" zPosition="1" />
        <widget name="{color}" position="{126 + i * 440},996" size="400,46" font="{FONT_SEMI};22" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" verticalAlignment="center" zPosition="1" />"""
                   for i, color in enumerate(colors))
    return f"""
    <screen name="{name}" position="0,0" size="1920,1080" flags="wfNoBorder" backgroundColor="{e2(T.BG)}" resolution="1920,1080">
        {header()}
        <eLabel position="80,236" size="1760,740" backgroundColor="{panel}" cornerRadius="22" />
        <widget name="infolist" position="110,256" size="1700,700" foregroundColor="{e2(T.TEXT)}" foregroundColorSelected="{e2(T.TEXT)}" backgroundColor="{panel}" backgroundColorSelected="{e2(T.PANEL_SEL)}" scrollbarMode="showOnDemand" scrollbarWidth="6" scrollbarForegroundColor="{e2(accent())}" transparent="1" zPosition="1" />
        {keys}
    </screen>"""


SKINS = {
    "Setup": ("setupSkin", setupSkin),
    "ServiceInfo": ("systemSkin", serviceInfoSkin),
    "ServiceInfoSimple": ("systemSkin", lambda: serviceInfoSkin("ServiceInfoSimple")),
    "InfoBar": ("infobarSkin", infobarSkin),
    "SecondInfoBar": ("infobarSkin", secondInfobarSkin),
    # The channel history (RECALL) is a list to choose from: with the dialogs,
    # on by default.
    "HistoryZapSelector": ("dialogSkin", historySkin),
    "HistoryZap": ("dialogSkin", lambda: historySkin("HistoryZap")),
    "SecondInfoBarSimple": ("infobarSkin", lambda: secondInfobarSkin("SecondInfoBarSimple")),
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
# Own skin on every image (the converted one had small, tight rows).
SKINS["NimSelection"] = ("systemSkin", nimSkin)

# OpenPLi's EPG screens (OpenATV has other EPG screens with other widgets).
if PLI_LAYOUT:
    SKINS.update({"EPGSelection": ("systemSkin", epgSelectionSkin), "EPGSelectionMulti": (
        "systemSkin", lambda: epgSelectionSkin("EPGSelectionMulti")), })
    if moduleExists("Plugins.Extensions.GraphMultiEPG.GraphMultiEpg"):
        SKINS.update({
            "GraphMultiEPG": ("systemSkin", graphEpgSkin),
            "GraphMultiEPGList": ("systemSkin", lambda: graphEpgSkin("GraphMultiEPGList")),
        })
SKINS.update({name: ("systemSkin", lambda name=name: setupSkin(name, preview=True))
             for name in PREVIEW_SCREENS if moduleExists(PREVIEW_SCREENS[name][0])})
if moduleExists("Plugins.Extensions.OAWeather.plugin"):
    SKINS["OAWeatherFavorites"] = ("systemSkin", favoritesSkin)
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
    if name.startswith("ServiceInfo"):
        # OpenPLi's channel information: the skin's fonts back.
        _serviceInfoParameters(False)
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
        if isEgami():
            details.append("EGAMI panel screens on")
        try:
            from .compat import NATIVE_TEMPLATES, TEMPLATE_CHECK
            checks = ", ".join(
                f"{k} {'yes' if v else 'no'}" for k,
                v in TEMPLATE_CHECK.items())
            details.append(
                f"card lists: {'native XML templates' if NATIVE_TEMPLATES else 'HeadE2Template'} ({checks})")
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
                # OpenPLi & co.: OpenATV-only attributes and list templates
                # adapted.
                xml = fixSkin(xml)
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
            # OpenPLi & co.: OpenATV-only attributes and list templates
            # adapted.
            xml = fixSkin(xml)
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
