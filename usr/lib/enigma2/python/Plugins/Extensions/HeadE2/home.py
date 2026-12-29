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
"""HeadE2 home: opened with the MENU key on top of the channel being watched."""
from os.path import join
from .log import print_exc

from enigma import ePicLoad, eTimer, getDesktop

from .compat import ActionMap
from Components.Label import Label
from Components.Pixmap import Pixmap
from Components.ProgressBar import ProgressBar
from Components.Renderer.Picon import getPiconName
from .compat import List
from Screens.MessageBox import MessageBox
from Screens.Screen import Screen
from Tools.LoadPixmap import LoadPixmap

from .compat import fixSkin
from . import PLUGIN_PATH, _, flatart
from .data import Weather, bouquetChannels, bouquetRoot, currentEvents, currentService, dateText, lookupEvents
from .settings import cfg, debug
from . import theme as T
from .theme import themedImagePath, FONT_BOLD, FONT_REGULAR, FONT_SEMI, accent, accentImagePath, e2, iconPath, loadPixmap, progressPixmap, registerFonts, weatherIconPath
from . import tmdb

# Tile key, label.  Keys match menu.xml where a menu exists for them.
TILES = (
    ("live", _("Live TV")),
    ("channels", _("Channels")),
    ("radio", _("Radio")),
    ("epg", _("TV guide")),
    ("search", _("Search")),
    ("movies", _("Recordings")),
    ("plugins", _("Apps and plugins")),
    ("weather", _("Weather")),
    ("media", _("Media")),
    ("timers", _("Timers")),
    ("quick", _("Quick")),
    ("setup", _("Settings")),
    ("headE2", "HeadE2"),  # no translate
    ("help", _("Help")),
    ("about", _("About")),
    ("information", _("Information")),
    ("mainmenu", _("Full menu")),
    ("shutdown", _("Power"))
)
# Fully transparent: no progress bar for channels without programme
# information.
NO_COLOR = 0xFF000000
# "TV in diretta" closes the home; every other tile opens on top of it and EXIT comes back here.
CLOSE_FIRST = ("live",)

_families = None


def tileFamily(key):
    global _families
    if _families is None:
        _families = {}
        try:
            with open(join(PLUGIN_PATH, "families.txt")) as fd:
                for line in fd:
                    name, _sep, value = line.strip().partition("=")
                    if name:
                        _families[name] = value
        except OSError:
            pass
    return _families.get(key, "default")


def serviceName(ref):
    try:
        from ServiceReference import ServiceReference
        return ServiceReference(ref).getServiceName().replace(
            "\x86", "").replace("\x87", "")
    except Exception:
        return ""


def resolutionName():
    width = getDesktop(0).size().width()
    return "wqhd" if width >= 2400 else ("hd" if width <= 1400 else "fhd")


def ringPath(kind):
    """Selection rings are drawn unscaled by enigma2, so there is one per resolution."""
    return accentImagePath(f"ring_{kind}_{resolutionName()}")


def themeDecorationsSkin():
    """Pictures of the theme on the home (Christmas: lights and a tree; a downloaded theme:
    those of its theme.json).  The blinking one is the 'lights' widget."""
    pictures, blink = T.themeDecorations()
    xml = "".join(f"""
        <ePixmap pixmap="{path}" position="{x},{y}" size="{w},{h}" alphaTest="blend" scale="scale" zPosition="3" />""" for path, x, y, w, h in pictures)
    if blink:
        _frames, x, y, w, h, _interval = blink
        xml += f"""
        <widget name="lights" position="{x},{y}" size="{w},{h}" alphaTest="blend" scale="scale" zPosition="4" />"""
    return xml


def buildSkin():
    T.applyTheme()
    a = e2(accent())
    zoom = ' selectionZoom="6"' if cfg.selectionZoom.value else ""
    return f"""
    <screen name="HeadE2Home" position="0,0" size="1920,1080" flags="wfNoBorder" backgroundColor="{e2(T.BG)}" resolution="1920,1080">
        <widget name="backdrop" position="580,0" size="1340,760" zPosition="0" />{T.fadesSkin()}
        <ePixmap pixmap="{accentImagePath('logo')}" position="96,53" size="46,46" alphaTest="blend" scale="scale" zPosition="2" />
        <ePixmap pixmap="{accentImagePath('wordmark')}" position="156,52" size="220,52" alphaTest="blend" scale="leftCenter" zPosition="2" />{themeDecorationsSkin()}
        <widget source="global.CurrentTime" render="Label" position="1560,38" size="264,48" font="{FONT_SEMI};38" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.BG)}" transparent="1" horizontalAlignment="right" zPosition="2">
            <convert type="ClockToText">Format:%H:%M</convert>
        </widget>
        <widget name="weatherIcon" position="1056,44" size="64,64" alphaTest="blend" scale="centerScaled" zPosition="2" />
        <widget name="temperature" position="1128,40" size="400,42" font="{FONT_SEMI};34" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="2" />
        <widget name="weatherText" position="1128,82" size="430,28" font="{FONT_REGULAR};19" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="2" />
        <widget name="date" position="1560,88" size="264,30" font="{FONT_REGULAR};21" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{e2(T.BG)}" transparent="1" horizontalAlignment="right" noWrap="1" zPosition="2" />
        <widget name="picon" position="96,166" size="110,66" alphaTest="blend" scale="centerScaled" zPosition="2" />
        <widget name="channel" position="226,176" size="1000,44" font="{FONT_SEMI};23" foregroundColor="{a}" backgroundColor="{e2(T.BG)}" transparent="1" verticalAlignment="center" noWrap="1" zPosition="2" />
        <widget name="title" position="96,244" size="1300,86" font="{FONT_BOLD};64" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="2" />
        <widget name="timeinfo" position="96,342" size="290,36" font="{FONT_SEMI};25" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.BG)}" transparent="1" verticalAlignment="center" noWrap="1" zPosition="2" />
        <widget name="progress" position="396,356" size="260,8" foregroundColor="{a}" backgroundColor="{e2(T.TRACK)}" borderWidth="0" cornerRadius="4" zPosition="2" />
        <widget name="remaining" position="680,342" size="500,36" font="{FONT_REGULAR};23" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{e2(T.BG)}" transparent="1" verticalAlignment="center" noWrap="1" zPosition="2" />
        <widget name="description" position="96,394" size="1150,150" font="{FONT_REGULAR};26" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{e2(T.BG)}" transparent="1" zPosition="2" />
        <widget name="next" position="96,556" size="1300,36" font="{FONT_REGULAR};23" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="2" />
        <widget name="poster" position="1520,140" size="300,450" zPosition="2" />
        <widget source="tiles" render="Listbox" position="78,632" size="1764,200" listOrientation="horizontal" itemWidth="196" itemHeight="186" backgroundColor="{e2(T.BG)}" backgroundColorSelected="{e2(T.BG)}" selectionPixmap="{ringPath('tile')}" scrollbarMode="showNever"{zoom} zPosition="3">
            <template name="Default" fonts="{FONT_SEMI};21" itemWidth="196" itemHeight="186">
                <mode name="default">
                    <pixmap index="Background" position="8,8" size="180,170" alpha="blend" scale="scale" />
                    <pixmap index="Icon" position="62,32" size="72,72" alpha="blend" scale="scale" />
                    <text index="Title" position="12,112" size="172,56" font="0" horizontalAlignment="center" verticalAlignment="center" wrap="on" foregroundColor="{e2(T.TEXT)}" foregroundColorSelected="{e2(T.TEXT)}" />
                </mode>
            </template>
        </widget>
        <widget name="liveLabel" position="96,846" size="800,40" font="{FONT_BOLD};28" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.BG)}" transparent="1" zPosition="3" />
        <widget source="live" render="Listbox" position="80,892" size="1760,166" listOrientation="horizontal" itemWidth="340" itemHeight="150" backgroundColor="{e2(T.BG)}" backgroundColorSelected="{e2(T.BG)}" selectionPixmap="{ringPath('live')}" scrollbarMode="showNever" zPosition="3">
            <template name="Default" fonts="{FONT_SEMI};21,{FONT_REGULAR};19" itemWidth="340" itemHeight="150">
                <mode name="default">
                    <pixmap index="Background" position="8,8" size="324,134" alpha="blend" scale="scale" />
                    <pixmap index="Picon" position="26,22" size="110,62" alpha="blend" scale="centerScaled" />
                    <text index="Name" position="150,20" size="170,66" font="0" verticalAlignment="center" wrap="on" foregroundColor="{e2(T.TEXT)}" foregroundColorSelected="{e2(T.TEXT)}" />
                    <text index="Event" position="26,92" size="290,30" font="1" verticalAlignment="center" wrap="ellipsis" foregroundColor="{e2(T.TEXT_2)}" foregroundColorSelected="{e2(T.TEXT)}" />
                    <rectangle index="Track" position="26,126" size="290,6" backgroundColor="+Track" backgroundColorSelected="+Track" cornerRadius="3" />
                    <pixmap index="Progress" position="26,126" size="290,6" alpha="blend" scale="scale" />
                </mode>
            </template>
        </widget>
        <widget name="shelfHint" position="924,846" size="900,40" font="{FONT_SEMI};21" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{e2(T.BG)}" transparent="1" horizontalAlignment="right" verticalAlignment="center" noWrap="1" zPosition="3" />
        <widget name="hint" position="924,600" size="900,30" font="{FONT_REGULAR};20" foregroundColor="{e2(T.MUTED)}" backgroundColor="{e2(T.BG)}" transparent="1" horizontalAlignment="right" verticalAlignment="center" noWrap="1" zPosition="3" />
    </screen>"""


class HeadE2Home(Screen):
    def __init__(self, session, hooks):
        registerFonts()
        self.skin = fixSkin(buildSkin())
        Screen.__init__(self, session)
        self.skinName = "HeadE2Home"
        self.setTitle("HeadE2")
        self.hooks = hooks
        self.infobar = hooks.infobar
        self.weather = Weather(session)
        self.closing = False
        self.row = 0
        self.lastTitle = None
        self.services = []
        for name in (
            "date",
            "temperature",
            "weatherText",
            "channel",
            "title",
            "timeinfo",
            "remaining",
            "description",
            "next",
            "liveLabel",
            "hint",
                "shelfHint"):
            self[name] = Label("")
        self["liveLabel"].setText(_("On now"))
        self["hint"].setText(
            _("OK open  ·  INFO details  ·  EPG guide  ·  BLUE classic menu  ·  EXIT TV"))
        self["backdrop"] = Pixmap()
        self["poster"] = Pixmap()
        self["picon"] = Pixmap()
        self["weatherIcon"] = Pixmap()
        self["progress"] = ProgressBar()
        self["tiles"] = List(
            [],
            indexNames={
                "Background": 0,
                "Icon": 1,
                "Title": 2,
                "Key": 3})
        self["live"] = List(
            [],
            indexNames={
                "Background": 0,
                "Picon": 1,
                "Name": 2,
                "Event": 3,
                "Progress": 4,
                "Track": 5,
                "Bar": 6})
        self["live"].onSelectionChanged.append(self.liveMoved)
        # Rows under the tiles: On now, Favourites, Continue watching (see
        # buildShelves).
        self.shelves = []
        self["actions"] = ActionMap(["OkCancelActions",
                                     "DirectionActions",
                                     "MenuActions",
                                     "ColorActions"],
                                    {"ok": self.keyOk,
                                     "cancel": self.keyExit,
                                     "menu": self.keyExit,
                                     "up": self.keyUp,
                                     "down": self.keyDown,
                                     "left": self.keyLeft,
                                     "right": self.keyRight,
                                     "blue": self.keyBlue,
                                     },
                                    prio=-1)
        self["epgActions"] = ActionMap(["InfobarEPGActions"], {
            "InfoPressed": self.keyInfo,
            "EPGPressed": self.openGuide,
        }, prio=-1)
        self.posterLoad = ePicLoad()
        self.posterLoad.PictureData.get().append(self.posterDecoded)
        self.backdropLoad = ePicLoad()
        self.backdropLoad.PictureData.get().append(self.backdropDecoded)
        self.refreshTimer = eTimer()
        self.refreshTimer.callback.append(self.refreshHero)
        # Theme decoration that blinks (Christmas lights, Halloween candle):
        # images in turn.
        self["lights"] = Pixmap()
        self.lightFrames = []
        self.lightFrame = 0
        self.lightsTimer = eTimer()
        self.lightsTimer.callback.append(self.blinkLights)
        self.onLayoutFinish.append(self.layoutFinished)
        self.onExecBegin.append(self.backOnTop)
        self.onClose.append(self.cleanup)
        self.weather.watch(self.refreshWeather)
        self.onClose.append(lambda: self.weather.unwatch(self.refreshWeather))
        self.firstExec = True

    def layoutFinished(self):
        # The screen moves the focus itself, between two lists.
        self["tiles"].enableAutoNavigation(False)
        self["live"].enableAutoNavigation(False)
        self["backdrop"].hide()
        self["poster"].hide()
        self.buildTiles()
        self.buildLive()
        self.refreshHero()
        self.setRow(0)
        self.refreshTimer.start(30000)
        blink = T.themeDecorations()[1]
        if self["lights"].instance and blink:
            self.lightFrames = [loadPixmap(frame) for frame in blink[0]]
            if all(self.lightFrames):
                self.blinkLights()
                self.lightsTimer.start(blink[5])

    def backOnTop(self):
        """Back from a tile (guide, recordings, menus...): the channel may have changed."""
        if self.firstExec:
            self.firstExec = False
            return
        self.buildLive()
        self.refreshHero()
        self.setRow(min(self.row, len(self.shelves)))

    def cleanup(self):
        self.closing = True
        self.refreshTimer.stop()
        self.lightsTimer.stop()

    def blinkLights(self):
        if not getattr(self, "shown", True):
            return  # Covered by another screen: nothing to draw.
        self.lightFrame = (self.lightFrame + 1) % len(self.lightFrames)
        self["lights"].instance.setPixmap(self.lightFrames[self.lightFrame])

    # Content.
    #
    def buildTiles(self):
        tiles = []
        for key, title in TILES:
            background = loadPixmap(themedImagePath(f"tile_{tileFamily(key)}"))
            icon = loadPixmap(iconPath(key))
            tiles.append((background, icon, title, key))
        self["tiles"].setList(tiles)

    def buildLive(self):
        """The shelves under the tiles.  Each one: key, label, items [(kind, reference, label)],
        rows for the list, index and the set of rows already filled with picon and EPG."""
        self.liveBackground = loadPixmap(themedImagePath("card_live"))
        self.shelves = []
        if self.infobar is not None and cfg.showLiveRow.value:
            services, index = bouquetChannels(
                self.infobar, int(cfg.liveRowCount.value))
            items = [
                ("service",
                 ref,
                 f"{number}  {name}" if number else name) for ref,
                name,
                number in services]
            self.addShelf("live", _("On now"), items, index)
        if cfg.showFavouritesRow.value:
            try:
                from .history import history
                items = [("service", ref, serviceName(ref))
                         for ref in history.favourites(15)]
                self.addShelf("favourites", _("Favourites"), items, 0)
            except Exception:
                print_exc()
        if cfg.showContinueRow.value:
            try:
                from .history import continueWatching
                items = [("recording", ref, title, percent, left)
                         for ref, title, percent, left in continueWatching(15)]
                self.addShelf("continue", _("Continue watching"), items, 0)
            except Exception:
                print_exc()
        self.showShelf()

    def addShelf(self, key, label, items, index):
        if items:
            rows = [
                (self.liveBackground,
                 None,
                 item[2],
                    "",
                    None,
                    NO_COLOR,
                    NO_COLOR) for item in items]
            self.shelves.append({"key": key,
                                 "label": label,
                                 "items": items,
                                 "rows": rows,
                                 "index": min(index,
                                              len(items) - 1),
                                 "filled": set()})

    def shelf(self):
        """The shelf shown under the tiles (the focused one, or the first)."""
        if not self.shelves:
            return None
        return self.shelves[min(max(self.row - 1, 0), len(self.shelves) - 1)]

    def showShelf(self):
        shelf = self.shelf()
        self.services = [item[1] for item in shelf["items"]] if shelf else []
        self["live"].setList(shelf["rows"] if shelf else [])
        self["liveLabel"].setVisible(shelf is not None)
        if shelf is None:
            self["shelfHint"].setText("")
            return
        self["liveLabel"].setText(shelf["label"])
        self["live"].setIndex(shelf["index"])
        self.fillLive(shelf["index"])
        position = self.shelves.index(shelf)
        others = [other["label"] for other in self.shelves[position + 1:]]
        self["shelfHint"].setText(("\u25bc  " +
                                   "  ·  ".join(others)) if others else ("\u25b2  " +
                                                                         self.shelves[position -
                                                                                      1]["label"] if position else ""))
        self["live"].selectionEnabled(self.row >= 1)

    def fillLive(self, index=None):
        shelf = self.shelf()
        if shelf is None:
            return
        if index is None:
            index = self["live"].getIndex()
        for i in range(max(0, index - 8), min(len(shelf["items"]), index + 9)):
            if i in shelf["filled"]:
                continue
            shelf["filled"].add(i)
            try:
                row = self.serviceRow(
                    shelf["items"][i]) if shelf["items"][i][0] == "service" else self.recordingRow(
                    shelf["items"][i])
                shelf["rows"][i] = row
                self["live"].updateEntry(i, row)
            except Exception:
                print_exc()

    def serviceRow(self, item):
        _kind, ref, label = item[:3]
        refString = ref.toString()
        events = lookupEvents(refString, 1)
        event = events[0] if events else None
        eventText = f"{event.timeRange().split(' ')[0]}  {event.title}" if event else _(
            "No information")
        piconFile = getPiconName(refString)
        # Not cached: a bouquet can have hundreds.
        picon = LoadPixmap(piconFile) if piconFile else None
        track, bar = (int(e2(T.TRACK)[1:], 16), int(
            e2(accent())[1:], 16)) if event else (NO_COLOR, NO_COLOR)
        return (
            self.liveBackground,
            picon,
            label,
            eventText,
            progressPixmap(event.progress()) if event else None,
            track,
            bar)

    def recordingRow(self, item):
        _kind, ref, title, percent, left = item
        picon = None
        try:
            from enigma import eServiceCenter, iServiceInformation
            info = eServiceCenter.getInstance().info(ref)
            channel = info.getInfoString(
                ref, iServiceInformation.sServiceref) if info else ""
            piconFile = getPiconName(channel) if channel else ""
            picon = LoadPixmap(piconFile) if piconFile else None
        except Exception:
            print_exc()
        track, bar = int(e2(T.TRACK)[1:], 16), int(e2(accent())[1:], 16)
        return (
            self.liveBackground,
            picon,
            title,
            _("%d min left") %
            left,
            progressPixmap(percent),
            track,
            bar)

    def liveMoved(self):
        shelf = self.shelf()
        if shelf is not None and self.row >= 1:
            shelf["index"] = self["live"].getIndex()
            self.fillLive()

    def refreshHero(self):
        if getattr(self, "closing", True):
            return
        try:
            ref, refString, name, number = currentService(self.session)
            now, nextEvent = currentEvents(self.session)
            channelText = f"{number}  {name}" if number else name
            onAir = _("On air")
            self["channel"].setText(
                f"{onAir}  ·  {channelText}".upper() if channelText else "")
            self["date"].setText(dateText())
            self.refreshWeather()
            piconFile = getPiconName(refString) if refString else ""
            picon = loadPixmap(piconFile) if piconFile else None
            if picon is not None:
                self["picon"].instance.setPixmap(picon)
                self["picon"].show()
            else:
                self["picon"].hide()
            if now is not None and now.title:
                self["title"].setText(now.title)
                self["timeinfo"].setText(now.timeRange())
                self["progress"].setValue(now.progress())
                self["progress"].show()
                self["remaining"].setText(
                    _("%d min left") %
                    now.remainingMinutes())
                self["description"].setText(now.description())
            else:
                self["title"].setText(name or _("No information"))
                self["timeinfo"].setText("")
                self["progress"].hide()
                self["remaining"].setText("")
                self["description"].setText(
                    _("No programme information for this channel."))
            if nextEvent is not None and nextEvent.title:
                nextLabel = _("Next")
                self["next"].setText(
                    f"{nextLabel}  ·  {nextEvent.timeRange().split(' ')[0]}  {nextEvent.title}")
            else:
                self["next"].setText("")
            title = now.title if now is not None else ""
            if title != self.lastTitle:
                self.lastTitle = title
                self["poster"].hide()
                self["backdrop"].hide()
                if title and tmdb.enabled():
                    tmdb.requestArt(title, self.artReady)
        except Exception:
            print_exc()

    def refreshWeather(self):
        temperature = self.weather.temperature()
        icon = loadPixmap(
            weatherIconPath(self.weather.iconName())) if temperature else None
        if icon is not None:
            self["weatherIcon"].instance.setPixmap(icon)
            self["weatherIcon"].show()
        else:
            self["weatherIcon"].hide()
        self["temperature"].setText(temperature)
        parts = [self.weather.city(), self.weather.condition()
                 ] if temperature else []
        self["weatherText"].setText(
            "  ·  ".join(part for part in parts if part))

    # TMDB images.
    #
    def artReady(self, posterFile, backdropFile, vote):
        if getattr(self, "closing", True):
            return
        debug(f"Art poster={posterFile} backdrop={backdropFile} vote={vote}")
        if posterFile:
            self.decode(self.posterLoad, self["poster"], posterFile)
        if backdropFile:
            self.flatBackdrop(backdropFile)

    def flatBackdrop(self, fileName):
        """The fades are blended into the backdrop in a thread, then it is one opaque picture."""
        if not flatart.AVAILABLE:
            self.decode(self.backdropLoad, self["backdrop"], fileName)
            return
        title = self.lastTitle
        size = self["backdrop"].instance.size()
        size = (size.width(), size.height())

        def ready(flat):
            if not getattr(self, "closing", True) and self.lastTitle == title:
                self.decode(
                    self.backdropLoad,
                    self["backdrop"],
                    flat or fileName)
        flatart.composeAsync(fileName, size, T.fadeLayers(
            size, 1340, 760, T.BACKDROP_FADES), "/tmp/heade2_flat", ready)

    def decode(self, picLoad, widget, fileName):
        try:
            size = widget.instance.size()
            picLoad.setPara((size.width(), size.height(),
                            1, 1, False, 1, e2(T.BG)))
            picLoad.startDecode(fileName)
        except Exception:
            print_exc()

    def posterDecoded(self, picInfo=None):
        self.showDecoded(self.posterLoad, self["poster"])

    def backdropDecoded(self, picInfo=None):
        self.showDecoded(self.backdropLoad, self["backdrop"])

    def showDecoded(self, picLoad, widget):
        if getattr(self, "closing", True):
            return
        pointer = picLoad.getData()
        if pointer is not None:
            widget.instance.setPixmap(pointer)
            widget.show()

    # Navigation.
    #
    def setRow(self, row):
        row = max(0, min(row, len(self.shelves)))
        changed = (row >= 1 and row != self.row) or (row == 0 and self.row > 1)
        self.row = row
        self["tiles"].selectionEnabled(row == 0)
        if changed:
            # Another shelf under the tiles (back on the tiles: the first one).
            self.showShelf()
        self["live"].selectionEnabled(row >= 1)

    def currentList(self):
        return self["live"] if self.row >= 1 else self["tiles"]

    def keyUp(self):
        self.setRow(self.row - 1)

    def keyDown(self):
        self.setRow(self.row + 1)

    def keyLeft(self):
        self.currentList().goLeft()

    def keyRight(self):
        self.currentList().goRight()

    def keyExit(self):
        self.close()

    def keyBlue(self):
        self.close("classic")

    def keyOk(self):
        if self.row >= 1:
            shelf = self.shelf()
            index = self["live"].getIndex()
            if shelf is not None and 0 <= index < len(shelf["items"]):
                kind, ref = shelf["items"][index][:2]
                if kind == "recording":
                    # Plays from the resume point, like the recordings list.
                    self.close(("play", ref))
                else:
                    self.close(("zap", ref, bouquetRoot(self.infobar)))
            return
        current = self["tiles"].getCurrent()
        if not current:
            return
        key = current[3]
        if key in CLOSE_FIRST:
            self.close(key)
        else:
            self.runTile(key)

    def channelsClosed(self, result=None):
        if result == "classic":
            # The classic list opens after the home has closed.
            self.close("classiclist")
        elif result == "guide":
            self.openGuide()
        elif result:
            self.close()  # A channel was chosen: back to TV.

    def runTile(self, key):
        from .menugrid import openMenuGrid
        if key == "channels":
            from .channels import HeadE2Channels
            # Always TV: radio has its own card.
            self.session.openWithCallback(
                self.channelsClosed, HeadE2Channels, self.infobar, None, False)
        elif key == "plugins":
            from .plugingrid import HeadE2Plugins
            self.session.open(HeadE2Plugins)
        elif key == "weather":
            from .weather import HeadE2Weather
            self.session.open(HeadE2Weather)
        elif key == "timers":
            from .timers import HeadE2Timers
            self.session.openWithCallback(self.subClosed, HeadE2Timers)
        elif key == "epg":
            self.openGuide()
        elif key == "movies":
            from .recordings import HeadE2Recordings
            self.session.openWithCallback(
                self.subClosed, HeadE2Recordings, self.infobar)
        elif key == "media":
            from .compat import openMediaPlayer
            openMediaPlayer(self.session, self.infobar)
        elif key == "quick":
            from .quickpanel import HeadE2Quick
            self.session.openWithCallback(
                self.subClosed, HeadE2Quick, self.infobar)
        elif key == "radio":
            from .channels import HeadE2Channels
            self.session.openWithCallback(
                self.channelsClosed, HeadE2Channels, self.infobar, None, True)
        elif key == "search":
            from .search import HeadE2Search
            self.session.openWithCallback(
                self.subClosed, HeadE2Search, self.infobar)
        elif key == "help":
            from .help import HeadE2Help
            self.session.open(HeadE2Help)
        elif key == "about":
            from .about import HeadE2About
            self.session.open(HeadE2About)
        elif key == "headE2":
            from .plugin import openSettings
            openSettings(self.session)
        elif key in ("setup", "information", "mainmenu", "shutdown"):
            from . import menugrid
            if menugrid.MenuHorizontal is None:
                # Image without the menu screen HeadE2 builds on: its own menu.
                self.close("classic")
            elif not openMenuGrid(self.session, key):
                self.session.open(
                    MessageBox, _("Menu '%s' not found.") %
                    key, MessageBox.TYPE_ERROR, timeout=5)

    def openGuide(self):
        from .guide import HeadE2Guide
        self.session.openWithCallback(
            self.subClosed, HeadE2Guide, self.infobar)

    def keyInfo(self):
        """INFO: details (TMDB) of the programme on the focused channel of a row, else of the channel on air."""
        if self.row >= 1:
            shelf = self.shelf()
            index = self["live"].getIndex()
            if shelf is not None and 0 <= index < len(shelf["items"]):
                kind, ref = shelf["items"][index][:2]
                if kind == "service":
                    events = lookupEvents(ref.toString(), 1)
                    if events:
                        from .eventview import HeadE2Event
                        self.session.openWithCallback(
                            self.subClosed, HeadE2Event, self.infobar, ref.toString(), events[0])
                    return
        ref, refString, name, number = currentService(self.session)
        now, nextEvent = currentEvents(self.session)
        if now is not None and refString:
            from .eventview import HeadE2Event
            self.session.openWithCallback(
                self.subClosed, HeadE2Event, self.infobar, refString, now)

    def subClosed(self, result=None):
        """Back from a HeadE2 screen: a zap returns to the TV, other requests run after the home closes."""
        if result == "zapped":
            self.close()
        elif result:
            self.close(result)


def runAfterHome(hooks, result):
    """Runs the action chosen in the home once the home has closed."""
    if not result:
        return
    infobar = hooks.infobar
    try:
        if isinstance(result, tuple) and result[0] == "zap":
            _action, ref, root = result
            from .channels import isRadioRef, setListMode
            setListMode(infobar.servicelist, isRadioRef(ref))
            infobar.selectAndStartService(ref, root)
        elif result == "epg":
            from .compat import openClassicGuide
            openClassicGuide(infobar)
        elif result == "movies":
            infobar.showMovies()
        elif result == "media":
            from .compat import openMediaPlayer
            openMediaPlayer(hooks.session, infobar)
        elif result == "classic":
            hooks.openClassicMenu()
        elif result == "classiclist":
            hooks.callOriginalMethod("openServiceList")
        elif result != "live":
            from .actions import runResult
            runResult(infobar, result)
    except Exception:
        print_exc()
