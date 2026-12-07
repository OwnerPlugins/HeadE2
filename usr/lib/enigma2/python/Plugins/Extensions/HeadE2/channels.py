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
"""Channel browser: bouquets, sub-bouquets and channels as cards.

The InfoBar's own ChannelSelection ('servicelist') stays the engine: the
browser only reads bouquets, and zaps by setting the servicelist path and
calling its zap(), so CH+/CH-, history and numbering keep working.
"""
from traceback import print_exc

from enigma import ePicLoad, eServiceCenter, eServiceReference, eTimer

from Components.ActionMap import ActionMap, NumberActionMap
from ServiceReference import serviceRefAppendPath
from Components.Label import Label
from Components.Pixmap import Pixmap
from Components.ProgressBar import ProgressBar
from Components.Renderer.Picon import getPiconName
from Components.Sources.List import List
from Components.Sources.StaticText import StaticText
from Screens.Screen import Screen
from Tools.LoadPixmap import LoadPixmap

from . import _, tmdb
from .data import lookupEvents
from .settings import cfg
from .home import resolutionName
from .ui import footer, header
from . import theme as T
from .theme import themedImagePath, FONT_BOLD, FONT_REGULAR, FONT_SEMI, accent, accentImagePath, e2, iconPath, loadPixmap, progressPixmap, registerFonts

# Progress track colour for channels (replaced by the theme colour in
# buildSkin).
TRACK_ON = 0x00303C58
TRACK_OFF = 0xFF000000  # Fully transparent: bouquets have no progress bar.
# Accent colour (set in buildSkin), kept in the rows for future use.
BAR_ON = 0x003DA5FF
NO_BAR = None  # No progress image on the card.
FILL_AHEAD = 20  # Rows around the focus that get picon and EPG data.
UP = 0
DIRECTORY = 1
SERVICE = 2
SOURCE = 3  # "All channels", "Satellites", "Providers" cards on the top level.


def cleanName(name):
    return (name or "").replace("\x86", "").replace("\x87", "")


def satelliteName(child):
    """Same naming as the classic channel list: satellite description, Cable or Terrestrial."""
    unsignedPosition = child.getUnsignedData(4) >> 16
    position = child.getData(4) >> 16
    if position < 0:
        position += 3600
    if unsignedPosition == 0xFFFF:
        return _("Cable")
    if unsignedPosition == 0xEEEE:
        return _("Terrestrial")
    try:
        from Components.NimManager import nimmanager
        return str(nimmanager.getSatDescription(position))
    except Exception:
        if position > 1800:
            west = _("W")
            return f"{(3600 - position) // 10}.{(3600 - position) % 10}{west}"
        east = _("E")
        return f"{position // 10}.{position % 10}{east}"


def listDirectory(ref):
    """Entries of a bouquet as (kind, eServiceReference, name, number); markers are skipped."""
    entries = []
    serviceHandler = eServiceCenter.getInstance()
    contents = serviceHandler.list(ref)
    if contents is None:
        return entries
    satellites = "FROM SATELLITES" in ref.getPath()
    while True:
        child = contents.getNext()
        if not child.valid():
            break
        if child.flags & eServiceReference.isMarker:
            continue
        invisible = getattr(eServiceReference, "isInvisible", 0)
        if invisible and child.flags & invisible:
            continue
        if satellites:
            path = child.getPath()
            # Only the "Services" entry of each satellite.
            if "FROM PROVIDER" in path or "flags ==" in path:
                continue
            entries.append((DIRECTORY, child, satelliteName(child), 0))
            continue
        info = serviceHandler.info(child)
        name = cleanName(info.getName(child) if info else "")
        kind = DIRECTORY if child.flags & eServiceReference.isDirectory else SERVICE
        try:
            number = child.getChannelNum() if kind == SERVICE else 0
        except Exception:
            number = 0
        entries.append((kind, child, name, number))
    return entries


def initials(name):
    """Shown in place of a missing picon: 'Rai 4' -> 'R4', 'TELENORBA' -> 'TE'."""
    words = [word for word in name.replace("-", " ").split() if word]
    if len(words) >= 2:
        return (words[0][0] + words[1][0]).upper()
    return name[:2].upper() if name else ""


def countServices(ref):
    return sum(
        1 for kind,
        _ref,
        _name,
        _number in listDirectory(ref) if kind == SERVICE)


def buildSkin():
    global TRACK_ON, BAR_ON
    T.applyTheme()
    TRACK_ON = int(e2(T.TRACK)[1:], 16)
    BAR_ON = int(e2(accent())[1:], 16)
    a = e2(accent())
    keys = footer([("OK",
                    _("watch")),
                   ("INFO",
                    _("details")),
                   ("CH+ CH−",
                    _("bouquet")),
                   ("0–9",
                    _("channel number")),
                   ("EXIT",
                    _("level up") if cfg.channelsExit.value == "up" else _("close")),
                   ("red",
                    _("bouquets")),
                   ("yellow",
                    _("classic list")),
                   ("blue",
                    _("TV / Radio")),
                   ("EPG",
                    _("guide"))])
    ring = accentImagePath(f"ring_menu_{resolutionName()}")
    return f"""
    <screen name="HeadE2Channels" position="0,0" size="1920,1080" flags="wfNoBorder" backgroundColor="{e2(T.BG)}" resolution="1920,1080">
        {header()}
        <widget name="position" position="1224,244" size="600,32" font="{FONT_REGULAR};21" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{e2(T.BG)}" transparent="1" horizontalAlignment="right" noWrap="1" zPosition="1" />
        <widget name="current" position="96,182" size="1100,56" font="{FONT_BOLD};44" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="1" />
        <widget source="description" render="Label" position="96,238" size="1100,40" font="{FONT_REGULAR};24" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="1" />
        <widget source="list" render="Listbox" position="80,292" size="1362,744" listOrientation="grid" itemWidth="336" itemHeight="248" backgroundColor="{e2(T.BG)}" backgroundColorSelected="{e2(T.BG)}" selectionPixmap="{ring}" scrollbarMode="showOnDemand" scrollbarWidth="6" scrollbarForegroundColor="{a}" scrollbarBackgroundColor="{e2(T.TRACK)}" scrollbarOffset="4" zPosition="1">
            <template name="Default" fonts="{FONT_SEMI};24,{FONT_REGULAR};20,{FONT_REGULAR};18,{FONT_BOLD};44" itemWidth="336" itemHeight="248">
                <mode name="default">
                    <pixmap index="Background" position="8,8" size="320,232" alpha="blend" scale="scale" />
                    <pixmap index="Picon" position="36,28" size="160,92" alpha="blend" scale="leftCenter" />
                    <text index="Initials" position="36,28" size="200,92" font="3" verticalAlignment="center" wrap="off" foregroundColor="{e2(T.TEXT_3)}" foregroundColorSelected="{e2(T.TEXT)}" />
                    <text index="Name" position="36,130" size="268,34" font="0" verticalAlignment="center" wrap="ellipsis" foregroundColor="{e2(T.TEXT)}" foregroundColorSelected="{e2(T.TEXT)}" />
                    <text index="Event" position="36,166" size="268,30" font="1" verticalAlignment="center" wrap="ellipsis" foregroundColor="{e2(T.TEXT_2)}" foregroundColorSelected="{e2(T.TEXT)}" />
                    <text index="Time" position="36,196" size="268,24" font="2" verticalAlignment="center" wrap="ellipsis" foregroundColor="{e2(T.TEXT_3)}" foregroundColorSelected="{e2(T.TEXT_2)}" />
                    <rectangle index="Track" position="36,224" size="264,6" backgroundColor="+Track" backgroundColorSelected="+Track" cornerRadius="3" />
                    <pixmap index="Progress" position="36,224" size="264,6" alpha="blend" scale="scale" />
                </mode>
            </template>
        </widget>
        <eLabel position="1460,296" size="376,728" backgroundColor="{e2(T.PANEL)}" cornerRadius="22" zPosition="0" />
        <widget name="panelPicon" position="1488,330" size="320,190" alphaTest="blend" scale="centerScaled" zPosition="1" />
        <widget name="poster" position="1548,318" size="200,300" zPosition="1" />
        <widget name="panelTitle" position="1484,636" size="328,72" font="{FONT_SEMI};26" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.PANEL)}" transparent="1" zPosition="1" />
        <widget name="panelTime" position="1484,712" size="328,30" font="{FONT_REGULAR};20" foregroundColor="{a}" backgroundColor="{e2(T.PANEL)}" transparent="1" noWrap="1" zPosition="1" />
        <widget name="panelProgress" position="1484,750" size="328,6" foregroundColor="{a}" backgroundColor="{e2(T.TRACK)}" borderWidth="0" cornerRadius="3" zPosition="1" />
        <widget name="panelDescription" position="1484,770" size="328,196" font="{FONT_REGULAR};19" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{e2(T.PANEL)}" transparent="1" zPosition="1" />
        <eLabel text="INFO" position="1484,976" size="64,30" font="{FONT_SEMI};17" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.TRACK)}" cornerRadius="7" horizontalAlignment="center" verticalAlignment="center" zPosition="1" />
        <widget name="panelHint" position="1556,976" size="256,30" font="{FONT_REGULAR};19" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{e2(T.PANEL)}" transparent="1" verticalAlignment="center" noWrap="1" zPosition="1" />
        {keys}
    </screen>"""


class HeadE2Channels(Screen):
    """path: list of eServiceReference from the bouquet root down to the bouquet shown."""

    def __init__(self, session, infobar, path=None, radio=None):
        registerFonts()
        self.skin = buildSkin()
        Screen.__init__(self, session)
        self.skinName = "HeadE2Channels"
        self.infobar = infobar
        servicelist = infobar.servicelist
        listRadio = isRadioMode(servicelist)
        self.radio = listRadio if radio is None else bool(radio)
        self.root, typesRef = modeRoots(
            self.radio) if self.radio != listRadio else (
            servicelist.bouquet_root, servicelist.service_types_ref)
        self.path = list(
            path or (
                servicelist.servicePath if self.radio == listRadio else None) or [
                self.root])
        if not self.path:
            self.path = [self.root]
        if self.path[0] != self.root:
            # Satellites / providers / all: shown below the top level.
            self.path.insert(0, self.root)
        self.entries = []
        self.rows = []
        self.filled = set()
        # Directory reference string -> name, for the breadcrumb.
        self.names = {}
        self.cardBackground = loadPixmap(themedImagePath("card_menu"))
        self.bouquetImage = loadPixmap(iconPath("bouquet", "chips"))
        self.upImage = loadPixmap(iconPath("up", "chips"))
        self.setSources(typesRef)
        self["current"] = Label("")
        self["position"] = Label("")
        self["description"] = StaticText("")
        self["poster"] = Pixmap()
        self["panelPicon"] = Pixmap()
        self["panelTitle"] = Label("")
        self["panelTime"] = Label("")
        self["panelDescription"] = Label("")
        self["panelHint"] = Label(_("details, cast, plot"))
        self["panelProgress"] = ProgressBar()
        self.posterLoad = ePicLoad()
        self.posterLoad.PictureData.get().append(self.posterDecoded)
        self.posterTimer = eTimer()
        self.posterTimer.callback.append(self.requestPoster)
        self.posterTitle = ""
        self.closing = False
        self.onClose.append(self.cleanup)
        self["list"] = List(
            [],
            indexNames={
                "Background": 0,
                "Picon": 1,
                "Name": 2,
                "Event": 3,
                "Time": 4,
                "Progress": 5,
                "Track": 6,
                "Bar": 7,
                "Initials": 8})
        self["list"].onSelectionChanged.append(self.selectionChanged)
        self["actions"] = ActionMap(["OkCancelActions",
                                     "DirectionActions",
                                     "ColorActions",
                                     "MenuActions"],
                                    {"ok": self.keyOk,
                                     "cancel": self.keyBack,
                                     "menu": self.close,
                                     "up": self.keyUp,
                                     "down": self.keyDown,
                                     "left": self.keyLeft,
                                     "right": self.keyRight,
                                     "chplus": self.keyNextBouquet,
                                     "chminus": self.keyPreviousBouquet,
                                     "red": self.keyLevelUp,
                                     "yellow": self.keyClassic,
                                     "blue": self.keyMode,
                                     },
                                    prio=-1)
        self["numberActions"] = NumberActionMap(
            ["NumberActions"], {
                str(digit): self.keyNumber for digit in range(10)}, prio=-1)
        self["epgActions"] = ActionMap(["InfobarEPGActions"], {
            "InfoPressed": self.keyInfo,
            "EPGPressed": self.keyGuide,
        }, prio=-1)
        self.numberBuffer = ""
        self.numberTimer = eTimer()
        self.numberTimer.callback.append(self.numberJump)
        self.onLayoutFinish.append(self.layoutFinished)

    def setSources(self, typesRef):
        """The "All channels", "Satellites", "Providers" cards of the top level (TV or radio)."""
        self.sources = [
            (serviceRefAppendPath(
                typesRef,
                "ORDER BY name"),
                _("All channels"),
                "allservices",
                _("All received channels, in alphabetical order")),
            (serviceRefAppendPath(
                typesRef,
                "FROM SATELLITES ORDER BY satellitePosition"),
                _("Satellites"),
                "satellites",
                _("Channels by satellite, cable and terrestrial")),
            (serviceRefAppendPath(
                typesRef,
                " FROM PROVIDERS ORDER BY name"),
                _("Providers"),
                "providers",
             _("Channels by provider"))]
        self.sourceKeys = {ref.toString()
                           for ref, _name, _key, _text in self.sources}

    def keyMode(self):
        """BLUE: from TV channels to radio and back (the main list changes mode only on a zap)."""
        servicelist = self.infobar.servicelist
        self.radio = not self.radio
        if self.radio == isRadioMode(servicelist):
            self.root, typesRef = servicelist.bouquet_root, servicelist.service_types_ref
            self.path = list(servicelist.servicePath or [self.root])
            if self.path[0] != self.root:
                self.path.insert(0, self.root)
        else:
            self.root, typesRef = modeRoots(self.radio)
            self.path = [self.root]
        self.setSources(typesRef)
        self.showDirectory(
            select=self.session.nav.getCurrentlyPlayingServiceOrGroup())

    def keyNumber(self, digit):
        """Type a channel number: the focus jumps to it after a moment."""
        self.numberBuffer = (self.numberBuffer + str(digit))[-4:]
        self["position"].setText(_("Channel %s…") % self.numberBuffer)
        self.numberTimer.start(1200, True)

    def numberJump(self):
        try:
            number = int(self.numberBuffer)
        except ValueError:
            number = 0
        self.numberBuffer = ""
        for index, (kind, _ref, _name, channelNumber) in enumerate(
                self.entries):
            if kind == SERVICE and channelNumber == number:
                self["list"].setIndex(index)
                break
        self.selectionChanged()

    def keyInfo(self):
        index = self["list"].getIndex() if self.rows else -1
        if 0 <= index < len(
                self.entries) and self.entries[index][0] == SERVICE:
            events = lookupEvents(self.entries[index][1].toString(), 1)
            if events:
                from .eventview import HeadE2Event
                self.session.openWithCallback(
                    self.eventClosed,
                    HeadE2Event,
                    self.infobar,
                    self.entries[index][1].toString(),
                    events[0])

    def eventClosed(self, result=None):
        if result == "zapped":
            self.close(True)

    def keyGuide(self):
        self.close("guide")

    def cleanup(self):
        self.closing = True
        self.posterTimer.stop()
        self.numberTimer.stop()

    def layoutFinished(self):
        self["poster"].hide()
        self["list"].enableAutoNavigation(False)
        playing = self.session.nav.getCurrentlyPlayingServiceOrGroup()
        self.showDirectory(select=playing)

    # Content.
    #
    def directoryName(self, ref):
        key = ref.toString()
        for sourceRef, name, _key, _text in self.sources:
            if sourceRef.toString() == key:
                return name
        if key not in self.names:
            info = eServiceCenter.getInstance().info(ref)
            self.names[key] = cleanName(
                info.getName(ref) if info else "") or _("Bouquet")
        return self.names[key]

    def showDirectory(self, select=None):
        try:
            self.entries = listDirectory(self.path[-1])
        except Exception:
            print_exc()
            self.entries = []
        if len(self.path) == 1:
            self.entries += [(SOURCE, ref, name, key)
                             for ref, name, key, _text in self.sources]
        else:
            self.entries.insert(0, (UP, self.path[-2], "..", 0))
        self.filled = set()
        self.rows = []
        for kind, ref, name, number in self.entries:
            if kind == DIRECTORY and name:
                # Satellite entries have no name of their own.
                self.names[ref.toString()] = name
            label = f"{number}  {name}" if number else name
            if kind == UP:
                self.rows.append((self.cardBackground, self.upImage, _(
                    "Back"), "", "", NO_BAR, TRACK_OFF, TRACK_OFF, ""))
            elif kind == SOURCE:
                self.rows.append(
                    (self.cardBackground,
                     loadPixmap(
                         iconPath(
                             number,
                             "chips")),
                        name,
                        "",
                        "",
                        NO_BAR,
                        TRACK_OFF,
                        TRACK_OFF,
                        ""))
            elif kind == DIRECTORY:
                self.rows.append(
                    (self.cardBackground,
                     self.bouquetImage,
                     name,
                     "",
                     "",
                     NO_BAR,
                     TRACK_OFF,
                     TRACK_OFF,
                     ""))
            else:
                self.rows.append(
                    (self.cardBackground,
                     None,
                     label,
                     "",
                     "",
                     NO_BAR,
                     TRACK_OFF,
                     TRACK_OFF,
                     ""))
        crumbs = [self.directoryName(ref) for ref in self.path[1:]] if len(
            self.path) > 1 else []
        self.setTitle("  ›  ".join(
            [_("Radio") if self.radio else _("Channels")] + crumbs))
        index = 0
        if select is not None:
            selectString = select.toString()
            for i, entry in enumerate(self.entries):
                if entry[0] != UP and entry[1].toString() == selectString:
                    index = i
                    break
        elif len(self.path) > 1 and len(self.entries) > 1:
            index = 1  # Skip the "back" card.
        self["list"].setList(self.rows)
        if self.rows:
            self["list"].setIndex(index)
        self.fillAround(index)
        self.selectionChanged()

    def fillAround(self, index):
        """Loads picon and EPG data only for the rows around the focus."""
        start = max(0, index - FILL_AHEAD)
        end = min(len(self.entries), index + FILL_AHEAD + 1)
        for i in range(start, end):
            if i in self.filled:
                continue
            self.filled.add(i)
            kind, ref, name, number = self.entries[i]
            try:
                if kind == UP:
                    row = (
                        self.cardBackground,
                        self.upImage,
                        _("Back"),
                        _("Back to %s") %
                        (self.directoryName(ref) if len(
                            self.path) > 2 else _("Channels")),
                        "",
                        NO_BAR,
                        TRACK_OFF,
                        TRACK_OFF,
                        "")
                elif kind == SOURCE:
                    text = next(
                        (t for r, n, k, t in self.sources if k == number), "")
                    row = (
                        self.cardBackground,
                        loadPixmap(
                            iconPath(
                                number,
                                "chips")),
                        name,
                        text,
                        "",
                        NO_BAR,
                        TRACK_OFF,
                        TRACK_OFF,
                        "")
                elif kind == DIRECTORY:
                    count = countServices(ref)
                    row = (
                        self.cardBackground,
                        self.bouquetImage,
                        name,
                        _("%d channels") %
                        count if count else _("Bouquet"),
                        "",
                        NO_BAR,
                        TRACK_OFF,
                        TRACK_OFF,
                        "")
                else:
                    refString = ref.toString()
                    piconFile = getPiconName(refString)
                    picon = LoadPixmap(piconFile) if piconFile else None
                    events = lookupEvents(refString, 1)
                    event = events[0] if events else None
                    label = f"{number}  {name}" if number else name
                    if event:
                        row = (
                            self.cardBackground,
                            picon,
                            label,
                            event.title,
                            event.timeRange() +
                            "  ·  " +
                            _("%d min left") %
                            event.remainingMinutes(),
                            progressPixmap(event.progress()),
                            TRACK_ON,
                            BAR_ON,
                            "" if picon else initials(name))
                    else:
                        row = (
                            self.cardBackground,
                            picon,
                            label,
                            _("No information"),
                            "",
                            NO_BAR,
                            TRACK_OFF,
                            TRACK_OFF,
                            "" if picon else initials(name))
            except Exception:
                print_exc()
                continue
            self.rows[i] = row
            self["list"].updateEntry(i, row)

    def selectionChanged(self):
        index = self["list"].getIndex() if self.rows else -1
        if 0 <= index < len(self.entries):
            self.fillAround(index)
            kind, ref, name, number = self.entries[index]
            bouquet = self.directoryName(
                self.path[-1]) if len(self.path) > 1 else _("Channels")
            self["position"].setText(
                f"{bouquet}  ·  {index + 1} / {len(self.entries)}")
            if kind in (UP, SOURCE, DIRECTORY):
                row = self.rows[index]
                self["current"].setText(row[2])
                self["description"].setText(row[3])
                self.showPanel(row[1], row[2], "", -1, row[3], "")
            else:
                events = lookupEvents(ref.toString(), 2)
                now = events[0] if events else None
                label = f"{number}  {name}" if number else name
                self["current"].setText(label)
                nextText = _(
                    "Next") + f" {events[1].timeRange().split(' ')[0]} {events[1].title}" if len(events) > 1 else ""
                self["description"].setText(nextText)
                if now:
                    timeText = now.timeRange() + "  ·  " + _("%d min left") % now.remainingMinutes()
                    self.showPanel(
                        self.rows[index][1],
                        now.title,
                        timeText,
                        now.progress(),
                        now.description(),
                        now.title)
                else:
                    self.showPanel(
                        self.rows[index][1], name, "", -1, _("No programme information."), "")
        else:
            self["position"].setText("")
            self["current"].setText(_("Empty bouquet"))
            self["description"].setText("")
            self.showPanel(None, "", "", -1, "", "")

    # Detail panel on the right: TMDB poster (or the picon), title, time, description.
    #
    def showPanel(
            self,
            picon,
            title,
            timeText,
            progress,
            description,
            posterTitle):
        self["panelTitle"].setText(title)
        self["panelTime"].setText(timeText)
        self["panelDescription"].setText(description)
        if progress >= 0:
            self["panelProgress"].setValue(progress)
            self["panelProgress"].show()
        else:
            self["panelProgress"].hide()
        if picon is not None:
            self["panelPicon"].instance.setPixmap(picon)
            self["panelPicon"].show()
        else:
            self["panelPicon"].hide()
        self["poster"].hide()
        self.posterTitle = posterTitle
        self.posterTimer.stop()
        if posterTitle and tmdb.enabled():
            # Only when the focus stops moving.
            self.posterTimer.start(450, True)

    def requestPoster(self):
        title = self.posterTitle
        tmdb.requestArt(
            title,
            lambda poster,
            backdrop,
            vote: self.posterReady(
                title,
                poster))

    def posterReady(self, title, posterFile):
        if self.closing or title != self.posterTitle or not posterFile:
            return
        try:
            size = self["poster"].instance.size()
            self.posterLoad.setPara(
                (size.width(), size.height(), 1, 1, False, 1, e2(T.PANEL)))
            self.posterLoad.startDecode(posterFile)
        except Exception:
            print_exc()

    def posterDecoded(self, picInfo=None):
        if self.closing:
            return
        pointer = self.posterLoad.getData()
        if pointer is not None:
            self["panelPicon"].hide()
            self["poster"].instance.setPixmap(pointer)
            self["poster"].show()

    # Keys.
    #
    def keyOk(self):
        index = self["list"].getIndex() if self.rows else -1
        if not 0 <= index < len(self.entries):
            return
        kind, ref, name, number = self.entries[index]
        if kind == UP:
            self.keyLevelUp()
        elif kind in (DIRECTORY, SOURCE):
            self.path.append(ref)
            self.showDirectory()
        elif zapTo(self.infobar, ref, self.zapPath(), self.radio):
            self.close(True)

    def zapPath(self):
        """The classic list keeps satellites / providers / all without the bouquet root."""
        if len(self.path) > 1 and self.path[1].toString() in self.sourceKeys:
            return self.path[1:]
        return self.path

    def switchBouquet(self, step):
        """CH+ / CH-: next / previous bouquet at the same level."""
        if len(self.path) < 2:
            self["list"].goPageDown() if step > 0 else self["list"].goPageUp()
            return
        siblings = [ref for kind, ref, name, number in listDirectory(
            self.path[-2]) if kind == DIRECTORY]
        if len(self.path) == 2 and self.path[1].toString() in self.sourceKeys:
            siblings = [ref for ref, name, key, text in self.sources]
        current = self.path[-1].toString()
        position = next((i for i, ref in enumerate(siblings)
                        if ref.toString() == current), None)
        if position is None or len(siblings) < 2:
            return
        self.path[-1] = siblings[(position + step) % len(siblings)]
        self.showDirectory(
            select=self.session.nav.getCurrentlyPlayingServiceOrGroup())

    def keyNextBouquet(self):
        self.switchBouquet(1)

    def keyPreviousBouquet(self):
        self.switchBouquet(-1)

    def keyBack(self):
        """EXIT: back to TV, or up one level when the setting says so."""
        if cfg.channelsExit.value == "up":
            self.keyLevelUp()
        else:
            self.close()

    def keyLevelUp(self):
        """RED (and EXIT in "up" mode): from the channels to the bouquets, then to TV."""
        if len(self.path) > 1:
            left = self.path.pop()
            self.showDirectory(select=left)
        else:
            self.close()

    def keyUp(self):
        self["list"].goLineUp()

    def keyDown(self):
        self["list"].goLineDown()

    def keyLeft(self):
        self["list"].goLeft()

    def keyRight(self):
        self["list"].goRight()

    def keyClassic(self):
        # The classic list opens on TV or radio, as shown here.
        setListMode(self.infobar.servicelist, self.radio)
        # The opener shows the classic list once this screen is closed.
        self.close("classic")


MODE_RADIO = 1


def isRadioMode(servicelist):
    return getattr(servicelist, "mode", 0) == MODE_RADIO


def modeRoots(radio):
    """(bouquet root, service types reference) of the TV or radio channel list."""
    from Components.config import config
    from Screens import ChannelSelection as CS
    multibouquet = config.usage.multibouquet.value
    if radio:
        return eServiceReference(
            CS.multibouquet_radio_ref if multibouquet else CS.singlebouquet_radio_ref), CS.service_types_radio_ref
    return eServiceReference(
        CS.multibouquet_tv_ref if multibouquet else CS.singlebouquet_tv_ref), CS.service_types_tv_ref


def isRadioRef(ref):
    """Whether a service belongs to the radio channel list."""
    try:
        from ServiceReference import isRadioServiceReference
        return isRadioServiceReference(ref)
    except ImportError:
        return ref.valid() and ref.getUnsignedData(0) in (2, 10)


def setListMode(servicelist, radio):
    """Puts the main channel list in TV or radio mode, as the TV / RADIO keys do."""
    if radio == isRadioMode(servicelist):
        return
    if radio:
        try:
            # Also when the image opens radio in its own window.
            servicelist.setModeRadio(force=True)
        except TypeError:
            servicelist.setModeRadio()
    else:
        servicelist.setModeTv()


def zapTo(infobar, ref, path, radio=False):
    """Zaps like InfoBar.selectAndStartService, but enters the whole bouquet path."""
    try:
        servicelist = infobar.servicelist
        setListMode(servicelist, radio)
        if servicelist.getRoot() != path[-1]:
            servicelist.clearPath()
            for directory in path:
                servicelist.enterPath(directory)
        servicelist.setCurrentSelection(ref)
        servicelist.zap(enable_pipzap=True)
        servicelist.correctChannelNumber()
        servicelist.startRoot = None
        return True
    except Exception:
        print("[HeadE2] Error: Zap from the channel browser failed, falling back to selectAndStartService.")
        print_exc()
        try:
            infobar.selectAndStartService(ref, path[-1])
            return True
        except Exception:
            print_exc()
    return False
