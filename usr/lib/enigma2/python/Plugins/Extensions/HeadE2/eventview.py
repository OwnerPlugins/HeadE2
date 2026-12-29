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
"""Programme details (INFO key, OK in the guide): backdrop, poster, full description, actions."""
from time import time
from .log import print_exc

from enigma import ePicLoad

from Components.ActionMap import ActionMap
from Components.Label import Label
from Components.Pixmap import Pixmap
from Components.ProgressBar import ProgressBar
from Components.Renderer.Picon import getPiconName
from .ui import ScrollLabel
from .compat import List
from Screens.Screen import Screen
from ServiceReference import ServiceReference
from enigma import eServiceReference

from .compat import fixSkin
from . import _, flatart, tmdb
from . import theme as T
from .actions import addTimer, removeTimer, timerFor, zapToService
from .ui import footer
from .theme import FONT_BOLD, FONT_REGULAR, FONT_SEMI, accent, accentImagePath, e2, loadPixmap, registerFonts


def buildSkin():
    T.applyTheme()
    a = e2(accent())
    keys = footer([("OK",
                    _("confirm")),
                   ("green",
                    _("watch")),
                   ("red",
                    _("record")),
                   ("yellow",
                    _("reminder")),
                   ("blue",
                    _("TMDB plot")),
                   ("CH +/−",
                    _("next / previous programme")),
                   ("▲▼",
                    _("scroll text")),
                   ("EXIT",
                    _("back"))])
    return f"""
    <screen name="HeadE2Event" position="0,0" size="1920,1080" flags="wfNoBorder" backgroundColor="{e2(T.BG)}" resolution="1920,1080">
        <widget name="backdrop" position="580,0" size="1340,760" zPosition="0" />{T.fadesSkin()}
        <ePixmap pixmap="{accentImagePath('logo')}" position="96,53" size="46,46" alphaTest="blend" scale="scale" zPosition="2" />
        <ePixmap pixmap="{accentImagePath('wordmark')}" position="156,52" size="220,52" alphaTest="blend" scale="leftCenter" zPosition="2" />
        <widget source="global.CurrentTime" render="Label" position="1560,38" size="264,48" font="{FONT_SEMI};38" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.BG)}" transparent="1" horizontalAlignment="right" zPosition="2">
            <convert type="ClockToText">Format:%H:%M</convert>
        </widget>
        <widget name="picon" position="96,166" size="110,66" alphaTest="blend" scale="centerScaled" zPosition="2" />
        <widget name="channel" position="226,176" size="1100,44" font="{FONT_SEMI};23" foregroundColor="{a}" backgroundColor="{e2(T.BG)}" transparent="1" verticalAlignment="center" noWrap="1" zPosition="2" />
        <widget name="title" position="96,240" size="1320,90" font="{FONT_BOLD};60" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="2" />
        <widget name="info" position="96,336" size="900,36" font="{FONT_SEMI};25" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="2" />
        <widget name="progress" position="96,382" size="400,8" foregroundColor="{a}" backgroundColor="{e2(T.TRACK)}" borderWidth="0" cornerRadius="4" zPosition="2" />
        <widget name="state" position="520,370" size="800,32" font="{FONT_REGULAR};22" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="2" />
        <widget name="facts" position="96,414" size="1320,36" font="{FONT_SEMI};23" foregroundColor="{a}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="2" />
        <widget name="description" position="96,462" size="860,370" font="{FONT_REGULAR};25" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{e2(T.BG)}" transparent="1" zPosition="2" />
        <widget name="side" position="996,462" size="460,370" font="{FONT_REGULAR};21" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{e2(T.BG)}" transparent="1" zPosition="2" />
        <widget name="poster" position="1520,140" size="300,450" zPosition="2" />
        <widget source="buttons" render="Listbox" position="86,860" size="1500,110" listOrientation="horizontal" itemWidth="280" itemHeight="96" backgroundColor="{e2(T.BG)}" backgroundColorSelected="{e2(T.BG)}" scrollbarMode="showNever" zPosition="3">
            <template name="Default" fonts="{FONT_SEMI};24" itemWidth="280" itemHeight="96">
                <mode name="default">
                    <rectangle index="Text" position="10,10" size="260,76" backgroundColor="{e2(T.PANEL_SEL)}" backgroundColorSelected="{a}" cornerRadius="38" />
                    <text index="Text" position="10,10" size="260,76" font="0" horizontalAlignment="center" verticalAlignment="center" foregroundColor="{e2(T.TEXT)}" foregroundColorSelected="{e2(T.BG)}" />
                </mode>
            </template>
        </widget>
        {keys}
    </screen>"""


class HeadE2Event(Screen):
    """refString: service of the programme; event: data.Event."""

    def __init__(self, session, infobar, refString, event):
        registerFonts()
        self.skin = fixSkin(buildSkin())
        Screen.__init__(self, session)
        self.skinName = "HeadE2Event"
        self.setTitle(_("Programme details"))
        self.infobar = infobar
        self.refString = refString
        self.event = event
        self.closing = False
        self.details = None
        self.airings = []
        for name in ("channel", "title", "info", "state", "facts", "side"):
            self[name] = Label("")
        self["description"] = ScrollLabel("")
        self["picon"] = Pixmap()
        self["poster"] = Pixmap()
        self["backdrop"] = Pixmap()
        self["progress"] = ProgressBar()
        self["buttons"] = List([], indexNames={"Text": 0, "Key": 1})
        self["actions"] = ActionMap(["OkCancelActions", "DirectionActions", "ColorActions"], {
            "ok": self.keyOk,
            "cancel": self.close,
            "left": self.keyLeft,
            "right": self.keyRight,
            "up": self.keyUp,
            "down": self.keyDown,
            "green": lambda: self.run("watch"),
            "red": lambda: self.run("record"),
            "yellow": lambda: self.run("remind"),
            "blue": self.keyPlot,
        }, prio=-1)
        # CH+ / CH-: the next / previous programme of the same channel (as far
        # back as the first one shown).
        self["eventActions"] = ActionMap(["ChannelSelectBaseActions"], {
            "nextBouquet": lambda: self.stepEvent(1),
            "prevBouquet": lambda: self.stepEvent(-1),
        }, prio=-1)
        self.timeline = None
        self.showingPlot = False
        self.posterLoad = ePicLoad()
        self.posterLoad.PictureData.get().append(
            lambda info=None: self.showDecoded(
                self.posterLoad, "poster"))
        self.backdropLoad = ePicLoad()
        self.backdropLoad.PictureData.get().append(
            lambda info=None: self.showDecoded(
                self.backdropLoad, "backdrop"))
        self.onLayoutFinish.append(self.layoutFinished)
        self.onClose.append(self.cleanup)

    def cleanup(self):
        self.closing = True

    def layoutFinished(self):
        self["buttons"].enableAutoNavigation(False)
        self["poster"].hide()
        self["backdrop"].hide()
        name = ServiceReference(
            eServiceReference(
                self.refString)).getServiceName().replace(
            "\x86",
            "").replace(
                "\x87",
            "")
        self.channelName = name
        self["channel"].setText(name.upper())
        piconFile = getPiconName(self.refString)
        picon = loadPixmap(piconFile) if piconFile else None
        if picon is not None:
            self["picon"].instance.setPixmap(picon)
        else:
            self["picon"].hide()
        self.showEvent()

    def showEvent(self):
        """Fills the screen with self.event (at the start and after CH+ / CH-)."""
        event = self.event
        self.details = None
        self.showingPlot = False
        self["facts"].setText("")
        self["poster"].hide()
        self["backdrop"].hide()
        self["title"].setText(event.title)
        minutes = event.duration // 60
        self["info"].setText(f"{event.timeRange()}  ·  {minutes} min")
        now = time()
        if event.begin <= now < event.end:
            self["progress"].setValue(event.progress(now))
            self["progress"].show()
            self["state"].setText(
                _("On air  ·  %d min left") %
                event.remainingMinutes(now))
        else:
            self["progress"].hide()
            self["state"].setText(_("Already broadcast") if event.end <= now else _(
                "In %d min") % max(1, int((event.begin - now) // 60)))
        self["description"].setText(
            event.description() or _("No description available."))
        self.buildButtons()
        from .data import nextAirings
        self.airings = nextAirings(event.title, event.begin)
        self.updateSide()
        if tmdb.enabled():
            tmdb.requestInfo(event.title, lambda info, shown=event: self.infoReady(
                info) if shown is getattr(self, "event", None) else None, details=True)

    def stepEvent(self, step):
        """CH+ / CH-: the programme after / before the one shown, same channel."""
        if self.timeline is None:
            from .data import eventsInRange
            first = self.event
            later = [
                e for e in eventsInRange(
                    self.refString,
                    first.begin,
                    48 * 60) if e.begin > first.begin]
            self.timeline = [first] + later
        try:
            index = next(
                i for i, e in enumerate(
                    self.timeline) if e is self.event)
        except StopIteration:
            index = 0
        index += step
        if 0 <= index < len(self.timeline):
            self.event = self.timeline[index]
            self.showEvent()

    def buildButtons(self):
        from .reminders import reminders
        timer = timerFor(self.session, self.refString, self.event)
        reminder = reminders.find(self.refString, self.event)
        now = time()
        buttons = []
        if self.event.begin <= now < self.event.end or self.event.begin > now:
            buttons.append((_("Watch the channel"), "watch"))
        if timer is not None:
            buttons.append(
                (_("Remove timer") if not timer.justplay else _("Remove reminder"), "remove"))
        elif self.event.end > now:
            buttons.append((_("Record"), "record"))
        if reminder is not None:
            buttons.append((_("Remove reminder"), "unremind"))
        elif timer is None and self.event.begin > now:
            buttons.append((_("Reminder"), "remind"))
        buttons.append((_("Close"), "close"))
        self["buttons"].setList(buttons)

    def infoReady(self, info):
        if getattr(self, "closing", True):
            return
        if not info:
            self.details = {}  # Not found on TMDB: BLUE says so.
            return
        self.details = info.get("details") or {}
        details = self.details
        self["facts"].setText(tmdb.factsText(info, self.event.title))
        if not self.event.description() and details.get("overview"):
            # No EPG text: the TMDB plot.
            self.showingPlot = True
            self["description"].setText(self.plotText())
        self.updateSide()
        self.artReady(
            info.get("poster"),
            info.get("backdrop"),
            info.get(
                "vote",
                0))

    def plotText(self):
        details = self.details or {}
        text = details.get("overview") or ""
        if details.get("tagline"):
            text = f"\u201c{details['tagline']}\u201d\n\n{text}"
        return text

    def keyPlot(self):
        """BLUE: the TMDB plot in place of the EPG text, and back."""
        if self.showingPlot:
            self.showingPlot = False
            self["description"].setText(
                self.event.description() or _("No description available."))
        elif not tmdb.enabled():
            self["state"].setText(
                _("TMDB is turned off in the HeadE2 settings."))
        elif self.details is None:
            self["state"].setText(
                _("TMDB: still looking, try again in a moment."))
        elif not self.plotText():
            self["state"].setText(_("No TMDB plot for this programme."))
        else:
            self.showingPlot = True
            self["description"].setText(self.plotText())

    def updateSide(self):
        """Right of the description: director, cast and the next broadcasts of the same title."""
        from time import localtime, strftime
        from .data import dateText
        lines = []
        details = self.details or {}
        if details.get("directors"):
            lines += [_("Directed by"), ", ".join(details["directors"]), ""]
        if details.get("cast"):
            lines += [_("Cast"), ", ".join(details["cast"]), ""]
        if self.airings:
            lines.append(_("Next broadcasts"))
            lines += [
                f"{dateText(begin)}  {strftime('%H:%M', localtime(begin))}  ·  {channel}" for refString,
                channel,
                begin in self.airings]
        self["side"].setText("\n".join(lines).strip())

    def artReady(self, posterFile, backdropFile, vote):
        if getattr(self, "closing", True):
            return
        for picLoad, name, fileName in (
                (self.posterLoad, "poster", posterFile), (self.backdropLoad, "backdrop", backdropFile)):
            if fileName:
                try:
                    size = self[name].instance.size()
                    if name == "backdrop" and flatart.AVAILABLE:
                        self.flatBackdrop(
                            fileName, (size.width(), size.height()))
                        continue
                    picLoad.setPara(
                        (size.width(), size.height(), 1, 1, False, 1, e2(T.BG)))
                    picLoad.startDecode(fileName)
                except Exception:
                    print_exc()

    def flatBackdrop(self, fileName, size):
        """The fades are blended into the backdrop in a thread, then it is one opaque picture."""
        self.backdropFile = fileName

        def ready(flat):
            if getattr(self, "closing", True) or self.backdropFile != fileName:
                return
            self.backdropLoad.setPara(
                (size[0], size[1], 1, 1, False, 1, e2(T.BG)))
            self.backdropLoad.startDecode(flat or fileName)
        flatart.composeAsync(fileName, size, T.fadeLayers(
            size, 1340, 760, T.BACKDROP_FADES), "/tmp/heade2_flat", ready)

    def showDecoded(self, picLoad, name):
        if getattr(self, "closing", True):
            return
        pointer = picLoad.getData()
        if pointer is not None:
            self[name].instance.setPixmap(pointer)
            self[name].show()

    def keyLeft(self):
        self["buttons"].goLeft()

    def keyRight(self):
        self["buttons"].goRight()

    def keyUp(self):
        self["description"].pageUp()

    def keyDown(self):
        self["description"].pageDown()

    def keyOk(self):
        current = self["buttons"].getCurrent()
        if current:
            self.run(current[1])

    def run(self, action):
        if action == "watch":
            if zapToService(self.infobar, self.refString):
                self.close("zapped")
        elif action == "record":
            addTimer(
                self.session,
                self.refString,
                self.event,
                zap=False,
                callback=self.timerDone)
        elif action == "remind":
            if self.event.begin > time():
                from .reminders import reminders
                reminders.add(
                    self.refString, self.event, getattr(
                        self, "channelName", ""))
                self.timerDone()
        elif action == "unremind":
            from .reminders import reminders
            reminder = reminders.find(self.refString, self.event)
            if reminder is not None:
                reminders.remove(reminder)
            self.timerDone()
        elif action == "remove":
            timer = timerFor(self.session, self.refString, self.event)
            if timer is not None:
                removeTimer(self.session, timer, self.timerDone)
        elif action == "close":
            self.close()

    def timerDone(self, changed=None):
        if not getattr(self, "closing", True):
            self.buildButtons()
