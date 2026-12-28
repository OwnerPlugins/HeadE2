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
"""TV guide: channels × time grid with a detail panel (poster, description) on the right.

The grid rows are drawn in Python (eListboxPythonMultiContent), so every coordinate is
multiplied by the skin scale (desktop width / 1920) by hand.
"""
from time import localtime, mktime, strftime, time
from .log import print_exc

from enigma import BT_HALIGN_CENTER, BT_KEEP_ASPECT_RATIO, BT_SCALE, BT_VALIGN_CENTER, RT_HALIGN_LEFT, RT_VALIGN_CENTER, RT_WRAP, ePicLoad, ePoint, eListboxPythonMultiContent, eTimer, gFont, getDesktop

from .compat import ActionMap
from Components.Label import Label
from Components.MenuList import MenuList
from Components.MultiContent import MultiContentEntryPixmapAlphaBlend
from .compat import MultiContentEntryText
from Components.Pixmap import Pixmap
from Components.ProgressBar import ProgressBar
from Components.Renderer.Picon import getPiconName
from Components.Sources.StaticText import StaticText
from Screens.Screen import Screen
from Tools.LoadPixmap import LoadPixmap

from .compat import fixSkin
from . import _, tmdb
from . import theme as T
from .actions import addTimer, zapToService
from .data import bouquetChannels, dateText, eventsInRange
from .settings import cfg
from .ui import footer, header
from .theme import FONT_BOLD, FONT_REGULAR, FONT_SEMI, accent, e2, registerFonts

try:
    from enigma import RT_ELLIPSIS
except ImportError:
    RT_ELLIPSIS = 0

GRID_X, GRID_Y, GRID_W, GRID_H = 80, 336, 1362, 684
ROW_H = 76
ROWS = GRID_H // ROW_H
CHANNEL_W = 230
EVENTS_X = CHANNEL_W + 8
EVENTS_W = GRID_W - EVENTS_X
WINDOW = 120  # Minutes shown.
FILL = 14  # Rows above / below the focus that get EPG data.


GENRE_COLORS = {
    "movie": "#9B6BFF",
    "news": "#3DA5FF",
    "sport": "#30A46C",
    "kids": "#F5C343",
    "show": "#FF8A3D",
    "music": "#E040A0",
    "culture": "#2ED3C5"}
# Key 0 goes through them.
FILTERS = ("", "movie", "sport", "news", "kids", "show", "music", "culture")


def genreName(genre):
    return {
        "movie": _("Movies"),
        "news": _("News"),
        "sport": _("Sport"),
        "kids": _("Kids"),
        "show": _("Shows"),
        "music": _("Music"),
        "culture": _("Culture")}.get(
        genre,
        "")


def color(rgb, alpha=0):
    return int(e2(rgb, alpha)[1:], 16)


def buildSkin():
    T.applyTheme()
    a = e2(accent())
    keys = footer([("OK/INFO",
                    _("details")),
                   ("green",
                    _("watch")),
                   ("red",
                    _("record")),
                   ("yellow",
                    _("previous day")),
                   ("blue",
                    _("next day")),
                   ("CH+ CH−",
                    _("page"))] + ([("0",
                                     _("genre"))] if cfg.guideGenres.value else [("EXIT",
                                                                                  _("close"))]))
    ruler = "".join(f'<widget name="time{i}" position="{GRID_X + EVENTS_X + i * EVENTS_W // 4 + 6},{GRID_Y - 42}" size="200,34" font="{FONT_SEMI};21" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="1" />' for i in range(4))
    ticks = "".join(
        f'<eLabel position="{GRID_X + EVENTS_X + i * EVENTS_W // 4},{GRID_Y - 40}" size="2,30" backgroundColor="{e2(T.TRACK)}" />' for i in range(4))
    return f"""
    <screen name="HeadE2Guide" position="0,0" size="1920,1080" flags="wfNoBorder" backgroundColor="{e2(T.BG)}" resolution="1920,1080">
        {header()}
        <widget name="current" position="96,182" size="1100,56" font="{FONT_BOLD};44" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="1" />
        <widget source="description" render="Label" position="96,238" size="1100,40" font="{FONT_REGULAR};24" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="1" />
        <widget name="filter" position="1224,244" size="600,32" font="{FONT_SEMI};22" foregroundColor="{a}" backgroundColor="{e2(T.BG)}" transparent="1" horizontalAlignment="right" noWrap="1" zPosition="1" />
        <widget name="day" position="96,{GRID_Y - 42}" size="{EVENTS_X - 10},34" font="{FONT_SEMI};21" foregroundColor="{a}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="1" />
        {ticks}
        {ruler}
        <widget name="grid" position="{GRID_X},{GRID_Y}" size="{GRID_W},{GRID_H}" backgroundColor="{e2(T.BG)}" backgroundColorSelected="{e2(T.BG)}" scrollbarMode="showNever" itemHeight="{ROW_H}" zPosition="1" />
        <widget name="nowLine" position="{GRID_X + EVENTS_X},{GRID_Y - 8}" size="3,{GRID_H + 8}" backgroundColor="{a}" zPosition="3" />
        <eLabel position="1460,296" size="376,728" backgroundColor="{e2(T.PANEL)}" cornerRadius="22" zPosition="0" />
        <widget name="panelPicon" position="1488,330" size="320,190" alphaTest="blend" scale="centerScaled" zPosition="1" />
        <widget name="poster" position="1548,318" size="200,300" zPosition="1" />
        <widget name="panelTitle" position="1484,636" size="328,72" font="{FONT_SEMI};26" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.PANEL)}" transparent="1" zPosition="1" />
        <widget name="panelTime" position="1484,712" size="328,30" font="{FONT_REGULAR};20" foregroundColor="{a}" backgroundColor="{e2(T.PANEL)}" transparent="1" noWrap="1" zPosition="1" />
        <widget name="panelProgress" position="1484,750" size="328,6" foregroundColor="{a}" backgroundColor="{e2(T.TRACK)}" borderWidth="0" cornerRadius="3" zPosition="1" />
        <widget name="panelDescription" position="1484,770" size="328,236" font="{FONT_REGULAR};19" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{e2(T.PANEL)}" transparent="1" zPosition="1" />
        {keys}
    </screen>"""


class GuideList(MenuList):
    def __init__(self):
        MenuList.__init__(self, [], content=eListboxPythonMultiContent)
        self.uiScale = getDesktop(0).size().width() / 1920.0
        self.l.setFont(0, gFont(FONT_SEMI, int(20 * self.uiScale)))
        self.l.setFont(1, gFont(FONT_REGULAR, int(17 * self.uiScale)))
        self.l.setItemHeight(int(ROW_H * self.uiScale))

    def postWidgetCreate(self, instance):
        MenuList.postWidgetCreate(self, instance)
        instance.setItemHeight(int(ROW_H * self.uiScale))

    # OpenATV's MenuList has these, OpenPLi's does not.
    if not hasattr(MenuList, "updateEntry"):
        def updateEntry(self, index, data):
            self.list[index] = data
            self.l.invalidateEntry(index)

    if not hasattr(MenuList, "enableAutoNavigation"):
        def enableAutoNavigation(self, enabled):
            pass


class HeadE2Guide(Screen):
    def __init__(self, session, infobar):
        registerFonts()
        self.skin = fixSkin(buildSkin())
        Screen.__init__(self, session)
        self.skinName = "HeadE2Guide"
        self.setTitle(_("TV guide"))
        self.infobar = infobar
        self.uiScale = getDesktop(0).size().width() / 1920.0
        self.services, self.row = bouquetChannels(infobar, 0)
        now = time()
        self.start = self.roundDown(now)
        self.cursor = now
        self.events = {}  # Row -> list of Event in the current window.
        self.top = None  # First row on the page.
        self.focus = None  # Focused Event.
        self.pixmaps = {}  # Row -> picon.
        self.closing = False
        self["current"] = Label("")
        self["description"] = StaticText("")
        self["day"] = Label("")
        self["filter"] = Label("")
        self.filter = ""
        for i in range(4):
            self[f"time{i}"] = Label("")
        self["grid"] = GuideList()
        self["nowLine"] = Label("")
        self["poster"] = Pixmap()
        self["panelPicon"] = Pixmap()
        self["panelTitle"] = Label("")
        self["panelTime"] = Label("")
        self["panelDescription"] = Label("")
        self["panelProgress"] = ProgressBar()
        self.posterLoad = ePicLoad()
        self.posterLoad.PictureData.get().append(self.posterDecoded)
        self.posterTimer = eTimer()
        self.posterTimer.callback.append(self.requestPoster)
        self.posterTitle = ""
        self["actions"] = ActionMap(["OkCancelActions",
                                     "DirectionActions",
                                     "ColorActions",
                                     "MenuActions"],
                                    {"ok": self.keyOk,
                                     "cancel": self.close,
                                     "menu": self.close,
                                     "up": lambda: self.moveRow(-1),
                                     "down": lambda: self.moveRow(1),
                                     "left": lambda: self.moveEvent(-1),
                                     "right": lambda: self.moveEvent(1),
                                     "chplus": lambda: self.moveRow(-ROWS),
                                     "chminus": lambda: self.moveRow(ROWS),
                                     "green": self.keyWatch,
                                     "red": self.keyRecord,
                                     "yellow": lambda: self.shiftDay(-1),
                                     "blue": lambda: self.shiftDay(1),
                                     },
                                    prio=-1)
        self["numberActions"] = ActionMap(
            ["NumberActions"], {
                "0": self.nextFilter}, prio=-1)
        # INFO opens the programme details too (same as OK).
        self["infoActions"] = ActionMap(
            ["InfobarEPGActions"], {"InfoPressed": self.keyOk}, prio=-1)
        self.onLayoutFinish.append(self.layoutFinished)
        self.onClose.append(self.cleanup)

    @staticmethod
    def roundDown(timestamp):
        t = localtime(timestamp)
        return int(
            mktime(
                (t.tm_year,
                 t.tm_mon,
                 t.tm_mday,
                 t.tm_hour,
                 30 if t.tm_min >= 30 else 0,
                 0,
                 t.tm_wday,
                 t.tm_yday,
                 t.tm_isdst)))

    def cleanup(self):
        self.closing = True
        self.posterTimer.stop()

    def layoutFinished(self):
        self["grid"].enableAutoNavigation(False)
        self["poster"].hide()
        self.rebuild()

    # Grid.
    #
    def rebuild(self):
        """New time window (or first open): EPG again for the rows near the focus."""
        self.events = {}
        self["day"].setText(dateText(self.start))
        for i in range(4):
            self[f"time{i}"].setText(
                strftime(
                    "%H:%M",
                    localtime(
                        self.start +
                        i *
                        WINDOW *
                        15)))
        if self.top is None:  # First open: the playing channel in the middle of the page.
            self.top = max(0, min(self.row - ROWS // 2,
                           len(self.services) - ROWS))
        self.showPage()
        self.updateNowLine()

    def scrollTo(self):
        """Keeps the focused row on the page.  The list holds only the visible rows: the
        eListbox does not scroll reliably when HeadE2 draws the focus itself."""
        top = self.top
        if self.row < top:
            top = self.row
        elif self.row >= top + ROWS:
            top = self.row - ROWS + 1
        top = max(0, min(top, max(0, len(self.services) - ROWS)))
        if top != self.top:
            self.top = top
            return True
        return False

    def showPage(self):
        self.scrollTo()
        end = min(len(self.services), self.top + ROWS)
        self.pickFocus()
        self["grid"].setList([self.buildRow(i, i == self.row)
                             for i in range(self.top, end)])
        if self.services:
            self["grid"].moveToIndex(self.row - self.top)
        self.updateFocus(redraw=False)

    def rowEvents(self, index):
        if not 0 <= index < len(self.services):
            return None  # No channels in this list (or not loaded yet).
        if index not in self.events:
            if abs(index - self.row) > FILL:
                return None  # Not loaded yet.
            # Three hours before and after the window as well, so left / right
            # can walk past its edges.
            self.events[index] = eventsInRange(
                self.services[index][0].toString(),
                self.start - 10800,
                WINDOW + 360)
        return self.events[index]

    def buildRow(self, index, focused=False):
        s = self.uiScale
        ref, name, number = self.services[index]
        height = int(ROW_H * s)
        cellHeight = height - int(8 * s)
        radius = int(12 * s)
        panel, panelNow, text, text3, focusBg = color(
            T.PANEL_SEL), color(
            T.TRACK), color(T.TEXT), color(T.TEXT_3), color(
            accent())
        dimPanel, muted = color(T.PANEL), color(T.MUTED)
        genreColors = {genre: color(rgb)
                       for genre, rgb in GENRE_COLORS.items()}
        showGenres = cfg.guideGenres.value
        bg = color(T.BG)
        row = [None]
        # Channel cell.
        row.append(MultiContentEntryText(pos=(0,
                                              int(4 * s)),
                                         size=(int(CHANNEL_W * s),
                                               cellHeight),
                                         font=0,
                                         text="",
                                         backcolor=color(T.PANEL),
                                         backcolor_sel=color(T.PANEL),
                                         cornerRadius=radius))
        # Picons only for rows near the focus.
        if index not in self.pixmaps and abs(index - self.row) <= FILL:
            piconFile = getPiconName(ref.toString())
            self.pixmaps[index] = LoadPixmap(piconFile) if piconFile else None
        picon = self.pixmaps.get(index)
        label = f"{number}  {name}" if number else name
        if picon is not None:
            row.append(MultiContentEntryPixmapAlphaBlend(pos=(int(10 * s),
                                                              int(14 * s)),
                                                         size=(int(96 * s),
                                                               int(48 * s)),
                                                         png=picon,
                                                         flags=BT_SCALE | BT_KEEP_ASPECT_RATIO | BT_HALIGN_CENTER | BT_VALIGN_CENTER))
            row.append(MultiContentEntryText(pos=(int(114 * s),
                                                  int(4 * s)),
                                             size=(int((CHANNEL_W - 120) * s),
                                                   cellHeight),
                                             font=1,
                                             flags=RT_HALIGN_LEFT | RT_VALIGN_CENTER | RT_WRAP,
                                             text=label,
                                             color=text,
                                             color_sel=text))
        else:
            row.append(MultiContentEntryText(pos=(int(14 * s),
                                                  int(4 * s)),
                                             size=(int((CHANNEL_W - 24) * s),
                                                   cellHeight),
                                             font=0,
                                             flags=RT_HALIGN_LEFT | RT_VALIGN_CENTER | RT_WRAP,
                                             text=label,
                                             color=text,
                                             color_sel=text))
        # Event cells.
        events = self.rowEvents(index)
        end = self.start + WINDOW * 60
        perSecond = EVENTS_W * s / (WINDOW * 60)
        now = time()
        if events:
            for event in events:
                left = max(event.begin, self.start)
                right = min(event.end, end)
                if right <= left:
                    continue
                x = int(EVENTS_X * s + (left - self.start) * perSecond)
                width = int((right - left) * perSecond) - int(4 * s)
                if width < int(6 * s):
                    continue
                isFocus = focused and self.focus is not None and event.begin == self.focus.begin
                running = event.begin <= now < event.end
                # Other genres stay, faded.
                dimmed = bool(
                    self.filter) and event.genre != self.filter and not isFocus
                cellBg = focusBg if isFocus else (
                    dimPanel if dimmed else (
                        panelNow if running else panel))
                titleColor = bg if isFocus else (text3 if dimmed else text)
                timeColor = bg if isFocus else (muted if dimmed else text3)
                row.append(MultiContentEntryText(pos=(x,
                                                      int(4 * s)),
                                                 size=(width,
                                                       cellHeight),
                                                 font=0,
                                                 text="",
                                                 backcolor=cellBg,
                                                 backcolor_sel=cellBg,
                                                 cornerRadius=radius))
                if showGenres and event.genre and not isFocus and not dimmed and width > int(
                        14 * s):
                    strip = genreColors[event.genre]
                    row.append(MultiContentEntryText(pos=(x + int(5 * s),
                                                          int(16 * s)),
                                                     size=(int(4 * s),
                                                           cellHeight - int(24 * s)),
                                                     font=0,
                                                     text="",
                                                     backcolor=strip,
                                                     backcolor_sel=strip,
                                                     cornerRadius=int(2 * s)))
                if width > int(40 * s):
                    row.append(MultiContentEntryText(pos=(x + int(12 * s),
                                                          int(10 * s)),
                                                     size=(width - int(20 * s),
                                                           int(30 * s)),
                                                     font=0,
                                                     flags=RT_HALIGN_LEFT | RT_VALIGN_CENTER | RT_ELLIPSIS,
                                                     text=event.title,
                                                     color=titleColor,
                                                     color_sel=titleColor))
                    row.append(MultiContentEntryText(pos=(x + int(12 * s),
                                                          int(40 * s)),
                                                     size=(width - int(20 * s),
                                                           int(26 * s)),
                                                     font=1,
                                                     flags=RT_HALIGN_LEFT | RT_VALIGN_CENTER | RT_ELLIPSIS,
                                                     text=strftime("%H:%M",
                                                                   localtime(event.begin)),
                                                     color=timeColor,
                                                     color_sel=timeColor))
        elif events is not None:
            row.append(MultiContentEntryText(pos=(int(EVENTS_X * s),
                                                  int(4 * s)),
                                             size=(int((EVENTS_W - 4) * s),
                                                   cellHeight),
                                             font=1,
                                             flags=RT_HALIGN_LEFT | RT_VALIGN_CENTER,
                                             text="   " + _("No information"),
                                             color=text3,
                                             color_sel=text3,
                                             backcolor=color(T.PANEL),
                                             backcolor_sel=color(T.PANEL),
                                             cornerRadius=radius))
        return row

    def redrawRow(self, index, focused):
        if self.top <= index < min(len(self.services), self.top + ROWS):
            self["grid"].updateEntry(
                index - self.top,
                self.buildRow(
                    index,
                    focused))

    def updateNowLine(self):
        now = time()
        end = self.start + WINDOW * 60
        if self.start <= now < end:
            x = GRID_X + EVENTS_X + (now - self.start) * \
                EVENTS_W / (WINDOW * 60)
            self["nowLine"].instance.move(
                ePoint(int(x * self.uiScale), int((GRID_Y - 8) * self.uiScale)))
            self["nowLine"].show()
        else:
            self["nowLine"].hide()

    # Focus.
    #
    def pickFocus(self):
        end = self.start + WINDOW * 60
        events = [
            event for event in (
                self.rowEvents(
                    self.row) or []) if event.end > self.start and event.begin < end]
        focus = None
        for event in events:
            if event.begin <= self.cursor < event.end:
                focus = event
                break
        if focus is None:
            later = [event for event in events if event.begin >= self.cursor]
            focus = later[0] if later else (events[-1] if events else None)
        self.focus = focus

    def updateFocus(self, redraw=True):
        if not self.services:
            self["current"].setText(_("No channels"))
            return
        if redraw:
            self.pickFocus()
            self.redrawRow(self.row, True)
        ref, name, number = self.services[self.row]
        label = f"{number}  {name}" if number else name
        picon = self.pixmaps.get(self.row)
        event = self.focus
        if event is not None:
            self["current"].setText(event.title)
            parts = [label, f"{dateText(event.begin)}  {event.timeRange()}"] + (
                [genreName(event.genre)] if event.genre else [])
            self["description"].setText("   ·   ".join(parts))
            now = time()
            timeText = event.timeRange()
            if event.begin <= now < event.end:
                timeText += "  ·  " + \
                    _("%d min left") % event.remainingMinutes(now)
            self.showPanel(
                picon,
                event.title,
                timeText,
                event.progress(now) if event.begin <= now < event.end else -
                1,
                event.description(),
                event.title)
        else:
            self["current"].setText(label)
            self["description"].setText(_("No information"))
            self.showPanel(picon, label, "", -
                           1, _("No programme information."), "")

    def nextFilter(self):
        """Key 0: highlight one genre (the others fade), then the next one, then all again."""
        if not cfg.guideGenres.value:
            return
        self.filter = FILTERS[(FILTERS.index(self.filter) + 1) % len(FILTERS)]
        self["filter"].setText(_("Genre: %s") %
                               genreName(self.filter) if self.filter else "")
        self.showPage()

    def moveRow(self, step):
        if not self.services:
            return
        old = self.row
        self.row = max(0, min(len(self.services) - 1, self.row + step))
        if self.row != old:
            if self.scrollTo():
                self.showPage()  # New page: every visible row again.
            else:
                self.redrawRow(old, False)
                self["grid"].moveToIndex(self.row - self.top)
                self.updateFocus()

    def moveEvent(self, step):
        events = self.rowEvents(self.row) or []
        if self.focus is not None and events:
            position = next((i for i, event in enumerate(
                events) if event.begin == self.focus.begin), None)
            if position is not None and 0 <= position + step < len(events):
                target = events[position + step]
                self.cursor = max(target.begin,
                                  self.start) if step < 0 else target.begin
                if target.begin >= self.start + WINDOW * 60 or target.end <= self.start:
                    self.start = self.roundDown(target.begin)
                    self.rebuild()
                else:
                    self.updateFocus()
                return
        # Edge of the window: move the window by an hour.
        self.start += 3600 * step
        self.cursor = self.start if step > 0 else self.start + WINDOW * 60 - 60
        self.rebuild()

    def shiftDay(self, step):
        self.start += 86400 * step
        self.cursor += 86400 * step
        self.rebuild()

    # Detail panel.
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
        if getattr(
            self,
            "closing",
                True) or title != self.posterTitle or not posterFile:
            return
        try:
            size = self["poster"].instance.size()
            self.posterLoad.setPara(
                (size.width(), size.height(), 1, 1, False, 1, e2(T.PANEL)))
            self.posterLoad.startDecode(posterFile)
        except Exception:
            print_exc()

    def posterDecoded(self, picInfo=None):
        if getattr(self, "closing", True):
            return
        pointer = self.posterLoad.getData()
        if pointer is not None:
            self["panelPicon"].hide()
            self["poster"].instance.setPixmap(pointer)
            self["poster"].show()

    # Actions.
    #
    def keyOk(self):
        if self.focus is not None and self.services:
            from .eventview import HeadE2Event
            self.session.openWithCallback(self.eventClosed,
                                          HeadE2Event,
                                          self.infobar,
                                          self.services[self.row][0].toString(),
                                          self.focus)

    def eventClosed(self, result=None):
        if result == "zapped":
            self.close("zapped")
        else:
            self.events.pop(self.row, None)
            self.updateFocus()

    def keyWatch(self):
        if self.services and zapToService(
                self.infobar, self.services[self.row][0].toString()):
            self.close("zapped")

    def keyRecord(self):
        if self.focus is not None and self.services:
            addTimer(self.session,
                     self.services[self.row][0].toString(),
                     self.focus,
                     zap=False)
