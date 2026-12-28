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
"""Search: channels by name and programmes in the EPG, typed with the virtual keyboard."""
from time import localtime, strftime, time
from .log import print_exc

from enigma import eEPGCache, eServiceCenter

from .compat import ActionMap
from Components.Label import Label
from Components.Renderer.Picon import getPiconName
from .compat import List
from Components.Sources.StaticText import StaticText
from Screens.Screen import Screen
from Tools.LoadPixmap import LoadPixmap

from .compat import fixSkin
from . import _
from . import theme as T
from .data import Event, dateText
from .home import resolutionName
from .ui import footer, header
from .theme import FONT_BOLD, FONT_REGULAR, FONT_SEMI, accent, accentImagePath, e2, iconPath, loadPixmap, registerFonts, themedImagePath

MAX_PROGRAMMES = 120
MAX_CHANNELS = 40
CHANNEL, PROGRAMME = 0, 1


def allServices():
    """(eServiceReference, name) of every TV and radio service, for the name search."""
    services = []
    try:
        from .compat import serviceRefAppendPath, serviceTypesRef
        service_types_tv_ref, service_types_radio_ref = serviceTypesRef(
            False), serviceTypesRef(True)
        center = eServiceCenter.getInstance()
        for typesRef in (service_types_tv_ref, service_types_radio_ref):
            contents = center.list(
                serviceRefAppendPath(
                    typesRef, "ORDER BY name"))
            if contents is None:
                continue
            for ref, name in contents.getContent("RN", True) or []:
                name = (name or "").replace("\x86", "").replace("\x87", "")
                if name:
                    services.append((ref, name))
    except Exception:
        print_exc()
    return services


def searchChannels(text):
    text = text.lower()
    found = [(ref, name)
             for ref, name in allServices() if text in name.lower()]
    # Names starting with the text first.
    found.sort(
        key=lambda item: (
            not item[1].lower().startswith(text),
            item[1].lower()))
    return found[:MAX_CHANNELS]


def searchProgrammes(text):
    """Programmes not finished yet whose title contains the text, soonest first:
    list of (reference string, channel name, Event)."""
    results = []
    try:
        cache = eEPGCache.getInstance()
        found = cache.search(
            ("RIBDTSEN",
             MAX_PROGRAMMES * 3,
             getattr(
                 eEPGCache,
                 "PARTIAL_TITLE_SEARCH",
                 2),
                text,
                getattr(
                 eEPGCache,
                 "NO_CASE_CHECK",
                 1))) or []
        now = time()
        seen = set()
        for refString, eventId, begin, duration, title, short, extended, channel in found:
            if begin + duration <= now or not title:
                continue
            key = (refString, begin)
            if key in seen:
                continue
            seen.add(key)
            results.append(
                (refString, (channel or "").replace(
                    "\x86", "").replace(
                    "\x87", ""), Event(
                    title, begin, duration, short, extended, eventId)))
    except Exception:
        print_exc()
    results.sort(key=lambda item: item[2].begin)
    return results[:MAX_PROGRAMMES]


def buildSkin():
    T.applyTheme()
    a = e2(accent())
    keys = footer([("OK", _("watch / details")), ("green",
                  _("new search")), ("INFO", _("details")), ("EXIT", _("back"))])
    ring = accentImagePath(f"ring_menu_{resolutionName()}")
    return f"""
    <screen name="HeadE2Search" position="0,0" size="1920,1080" flags="wfNoBorder" backgroundColor="{e2(T.BG)}" resolution="1920,1080">
        {header()}
        <widget name="position" position="1224,244" size="600,32" font="{FONT_REGULAR};21" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{e2(T.BG)}" transparent="1" horizontalAlignment="right" noWrap="1" zPosition="1" />
        <widget name="current" position="96,182" size="1100,56" font="{FONT_BOLD};44" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="1" />
        <widget source="description" render="Label" position="96,238" size="1100,40" font="{FONT_REGULAR};24" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="1" />
        <widget source="list" render="Listbox" position="80,292" size="1760,744" listOrientation="grid" itemWidth="336" itemHeight="248" backgroundColor="{e2(T.BG)}" backgroundColorSelected="{e2(T.BG)}" selectionPixmap="{ring}" scrollbarMode="showOnDemand" scrollbarWidth="6" scrollbarForegroundColor="{a}" scrollbarBackgroundColor="{e2(T.TRACK)}" scrollbarOffset="4" zPosition="1">
            <template name="Default" fonts="{FONT_SEMI};23,{FONT_REGULAR};19,{FONT_SEMI};18" itemWidth="336" itemHeight="248">
                <mode name="default">
                    <pixmap index="Background" position="8,8" size="320,232" alpha="blend" scale="scale" />
                    <pixmap index="Picon" position="36,28" size="150,80" alpha="blend" scale="leftCenter" />
                    <text index="Kind" position="196,34" size="112,32" font="2" horizontalAlignment="center" verticalAlignment="center" foregroundColor="{e2(T.BG)}" foregroundColorSelected="{e2(T.BG)}" backgroundColor="+KindColor" backgroundColorSelected="+KindColor" cornerRadius="16" />
                    <text index="Name" position="36,118" size="268,62" font="0" verticalAlignment="top" wrap="on" foregroundColor="{e2(T.TEXT)}" foregroundColorSelected="{e2(T.TEXT)}" />
                    <text index="When" position="36,186" size="268,44" font="1" verticalAlignment="top" wrap="on" foregroundColor="{e2(T.TEXT_3)}" foregroundColorSelected="{e2(T.TEXT_2)}" />
                </mode>
            </template>
        </widget>
        {keys}
    </screen>"""


class HeadE2Search(Screen):
    def __init__(self, session, infobar, text=""):
        registerFonts()
        self.skin = fixSkin(buildSkin())
        Screen.__init__(self, session)
        self.skinName = "HeadE2Search"
        self.setTitle(_("Search"))
        self.infobar = infobar
        self.text = text
        # (CHANNEL, eServiceReference, name) or (PROGRAMME, reference string, channel name, Event).
        self.results = []
        self["current"] = Label("")
        self["position"] = Label("")
        self["description"] = StaticText("")
        self["list"] = List(
            [],
            indexNames={
                "Background": 0,
                "Picon": 1,
                "Kind": 2,
                "Name": 3,
                "When": 4,
                "KindColor": 5})
        self["list"].onSelectionChanged.append(self.selectionChanged)
        self["actions"] = ActionMap(["OkCancelActions",
                                     "ColorActions",
                                     "DirectionActions",
                                     "MenuActions"],
                                    {"ok": self.keyOk,
                                     "cancel": self.close,
                                     "menu": self.close,
                                     "green": self.askText,
                                     "up": lambda: self["list"].goLineUp(),
                                     "down": lambda: self["list"].goLineDown(),
                                     "left": lambda: self["list"].goLeft(),
                                     "right": lambda: self["list"].goRight(),
                                     },
                                    prio=-1)
        self["epgActions"] = ActionMap(
            ["InfobarEPGActions"], {
                "InfoPressed": self.keyInfo}, prio=-1)
        self.onLayoutFinish.append(self.layoutFinished)
        self.firstShow = True

    def layoutFinished(self):
        self["list"].enableAutoNavigation(False)
        if self.text:
            self.run(self.text)
        else:
            self["current"].setText(_("Search"))
            self["description"].setText(_("Channel name or programme title"))
            # The keyboard is modal: only once this screen is running.
            self.onFirstExecBegin.append(self.askText)

    def askText(self):
        from Screens.VirtualKeyBoard import VirtualKeyBoard
        self.session.openWithCallback(
            self.textEntered,
            VirtualKeyBoard,
            title=_("Channel name or programme title"),
            text=self.text)

    def textEntered(self, text=None):
        if text is None:
            if not self.results:
                # Keyboard closed before the first search: nothing to show.
                self.close()
            return
        text = text.strip()
        if len(text) < 2:
            if not self.results:
                self.close()
            return
        self.run(text)

    def run(self, text):
        self.text = text
        channels = searchChannels(text)
        programmes = searchProgrammes(text)
        self.results = [(CHANNEL,
                         ref,
                         name) for ref,
                        name in channels] + [(PROGRAMME,
                                              refString,
                                              channel,
                                              event) for refString,
                                             channel,
                                             event in programmes]
        background = loadPixmap(themedImagePath("card_menu"))
        channelColor = int(e2(accent())[1:], 16)
        nowColor = int(e2("#E5484D")[1:], 16)
        laterColor = int(e2("#6E80A3")[1:], 16)
        now = time()
        rows = []
        for result in self.results:
            if result[0] == CHANNEL:
                _kind, ref, name = result
                refString = ref.toString()
                rows.append(
                    (background,
                     self.picon(refString),
                        _("Channel"),
                        name,
                        "",
                        channelColor))
            else:
                _kind, refString, channel, event = result
                running = event.begin <= now
                when = f"{channel}  ·  {strftime('%H:%M', localtime(event.begin))}" if running else f"{channel}  ·  {dateText(event.begin)}  {strftime('%H:%M', localtime(event.begin))}"
                rows.append((background, self.picon(refString), _("On air") if running else _(
                    "Later"), event.title, when, nowColor if running else laterColor))
        self["list"].setList(rows)
        self["list"].setIndex(0)
        self["current"].setText(f"“{text}”")
        self["description"].setText(
            _("%d channels  ·  %d programmes") %
            (len(channels),
             len(programmes)) if self.results else _("Nothing found. GREEN for a new search."))
        self.selectionChanged()

    def picon(self, refString):
        piconFile = getPiconName(refString)
        return LoadPixmap(piconFile) if piconFile else loadPixmap(
            iconPath("channels", "chips"))

    def selectionChanged(self):
        index = self["list"].getIndex() if self.results else -1
        self["position"].setText(
            f"{index + 1} / {len(self.results)}" if self.results else "")

    def currentResult(self):
        index = self["list"].getIndex() if self.results else -1
        return self.results[index] if 0 <= index < len(self.results) else None

    def keyOk(self):
        result = self.currentResult()
        if result is None:
            return
        from .actions import zapToService
        if result[0] == CHANNEL:
            if zapToService(self.infobar, result[1].toString()):
                self.close("zapped")
        elif result[3].begin <= time():
            if zapToService(self.infobar, result[1]):
                self.close("zapped")
        else:
            # A later programme: details, with Record and Reminder.
            self.keyInfo()

    def keyInfo(self):
        result = self.currentResult()
        if result is None:
            return
        from .eventview import HeadE2Event
        if result[0] == PROGRAMME:
            self.session.openWithCallback(
                self.eventClosed,
                HeadE2Event,
                self.infobar,
                result[1],
                result[3])
        else:
            from .data import lookupEvents
            events = lookupEvents(result[1].toString(), 1)
            if events:
                self.session.openWithCallback(
                    self.eventClosed,
                    HeadE2Event,
                    self.infobar,
                    result[1].toString(),
                    events[0])

    def eventClosed(self, result=None):
        if result == "zapped":
            self.close("zapped")
