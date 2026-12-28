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
"""Record timers and reminders as cards."""
from time import localtime, strftime, time
from .log import print_exc

from Components.ActionMap import ActionMap
from Components.Label import Label
from Components.Renderer.Picon import getPiconName
from .compat import List
from Components.Sources.StaticText import StaticText
from Screens.Screen import Screen
from Tools.LoadPixmap import LoadPixmap

from .compat import fixSkin
from . import _
from . import theme as T
from .actions import removeTimer
from .home import resolutionName
from .ui import footer, header
from .theme import FONT_BOLD, FONT_REGULAR, FONT_SEMI, accent, accentImagePath, e2, iconPath, loadPixmap, registerFonts, themedImagePath


def timerState(timer):
    now = time()
    if timer.disabled:
        return _("Disabled")
    if getattr(timer, "isRunning", lambda: False)() or (
            timer.begin <= now < timer.end and timer.state == 2):
        return _("Reminder") if timer.justplay else _("Recording")
    if timer.end <= now or timer.state == 3:
        return _("Completed")
    return _("Reminder") if timer.justplay else _("Scheduled")


def buildSkin():
    T.applyTheme()
    a = e2(accent())
    keys = footer([("OK", _("edit")), ("red", _("delete")), ("blue", _(
        "classic timers (new, log)")), ("EXIT", _("back"))])
    ring = accentImagePath(f"ring_menu_{resolutionName()}")
    return f"""
    <screen name="HeadE2Timers" position="0,0" size="1920,1080" flags="wfNoBorder" backgroundColor="{e2(T.BG)}" resolution="1920,1080">
        {header()}
        <widget name="position" position="1224,244" size="600,32" font="{FONT_REGULAR};21" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{e2(T.BG)}" transparent="1" horizontalAlignment="right" noWrap="1" zPosition="1" />
        <widget name="current" position="96,182" size="1100,56" font="{FONT_BOLD};44" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="1" />
        <widget source="description" render="Label" position="96,238" size="1100,40" font="{FONT_REGULAR};24" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="1" />
        <widget source="list" render="Listbox" position="80,292" size="1760,744" listOrientation="grid" itemWidth="336" itemHeight="248" backgroundColor="{e2(T.BG)}" backgroundColorSelected="{e2(T.BG)}" selectionPixmap="{ring}" scrollbarMode="showOnDemand" scrollbarWidth="6" scrollbarForegroundColor="{a}" scrollbarBackgroundColor="{e2(T.TRACK)}" scrollbarOffset="4" zPosition="1">
            <template name="Default" fonts="{FONT_SEMI};23,{FONT_REGULAR};19,{FONT_SEMI};18" itemWidth="336" itemHeight="248">
                <mode name="default">
                    <pixmap index="Background" position="8,8" size="320,232" alpha="blend" scale="scale" />
                    <pixmap index="Picon" position="36,28" size="150,80" alpha="blend" scale="leftCenter" />
                    <text index="State" position="196,34" size="112,32" font="2" horizontalAlignment="center" verticalAlignment="center" foregroundColor="{e2(T.BG)}" foregroundColorSelected="{e2(T.BG)}" backgroundColor="+StateColor" backgroundColorSelected="+StateColor" cornerRadius="16" />
                    <text index="Name" position="36,118" size="268,62" font="0" verticalAlignment="top" wrap="on" foregroundColor="{e2(T.TEXT)}" foregroundColorSelected="{e2(T.TEXT)}" />
                    <text index="When" position="36,186" size="268,44" font="1" verticalAlignment="top" wrap="on" foregroundColor="{e2(T.TEXT_3)}" foregroundColorSelected="{e2(T.TEXT_2)}" />
                </mode>
            </template>
        </widget>
        {keys}
    </screen>"""


STATE_COLORS = {
    _("Recording"): "#E5484D",
    _("Scheduled"): "#3DA5FF",
    _("Reminder"): "#F5C343",
    _("Disabled"): "#6E80A3",
    _("Completed"): "#30A46C"}  # Keyed by the translated state shown on the card.


class HeadE2Timers(Screen):
    def __init__(self, session):
        registerFonts()
        self.skin = fixSkin(buildSkin())
        Screen.__init__(self, session)
        self.skinName = "HeadE2Timers"
        self.setTitle(_("Timers"))
        self.timers = []
        self.cardBackground = loadPixmap(themedImagePath("card_menu"))
        self.timerImage = loadPixmap(iconPath("timers", "chips"))
        self["current"] = Label("")
        self["position"] = Label("")
        self["description"] = StaticText("")
        self["list"] = List(
            [],
            indexNames={
                "Background": 0,
                "Picon": 1,
                "State": 2,
                "Name": 3,
                "When": 4,
                "StateColor": 5})
        self["list"].onSelectionChanged.append(self.selectionChanged)
        self["actions"] = ActionMap(["OkCancelActions",
                                     "DirectionActions",
                                     "ColorActions",
                                     "MenuActions"],
                                    {"ok": self.keyEdit,
                                     "cancel": self.close,
                                     "menu": self.close,
                                     "up": lambda: self["list"].goLineUp(),
                                     "down": lambda: self["list"].goLineDown(),
                                     "left": lambda: self["list"].goLeft(),
                                     "right": lambda: self["list"].goRight(),
                                     "red": self.keyDelete,
                                     "blue": lambda: self.close("classicTimers"),
                                     },
                                    prio=-1)
        self.onLayoutFinish.append(self.load)

    def load(self):
        self["list"].enableAutoNavigation(False)
        now = time()
        recordTimer = self.session.nav.RecordTimer
        timers = list(recordTimer.timer_list) + \
            [t for t in recordTimer.processed_timers if t.end > now - 2 * 86400]
        timers.sort(key=lambda t: t.begin)
        from .reminders import reminders
        self.reminders = reminders.upcoming()
        # HeadE2 reminders first (dicts), then the record timers.
        self.timers = list(self.reminders) + timers
        rows = []
        reminderColor = int(e2(STATE_COLORS[_("Reminder")])[1:], 16)
        for item in self.reminders:
            piconFile = getPiconName(item["ref"])
            picon = LoadPixmap(piconFile) if piconFile else self.timerImage
            when = f"{strftime('%a %d/%m', localtime(item['begin']))}  {strftime('%H:%M', localtime(item['begin']))} – {strftime('%H:%M', localtime(item['end']))}\n{item['channel']}"
            rows.append(
                (self.cardBackground,
                 picon,
                 _("Reminder"),
                    item["title"],
                    when,
                    reminderColor))
        for timer in timers:
            refString = timer.service_ref.ref.toString()
            piconFile = getPiconName(refString)
            picon = LoadPixmap(piconFile) if piconFile else self.timerImage
            state = timerState(timer)
            when = f"{strftime('%a %d/%m', localtime(timer.begin))}  {strftime('%H:%M', localtime(timer.begin))} – {strftime('%H:%M', localtime(timer.end))}\n{timer.service_ref.getServiceName()}"
            stateColor = int(e2(STATE_COLORS.get(state, "#6E80A3"))[1:], 16)
            rows.append(
                (self.cardBackground,
                 picon,
                 state,
                 timer.name,
                 when,
                 stateColor))
        self["list"].setList(rows)
        self.selectionChanged()

    def selectionChanged(self):
        index = self["list"].getIndex() if self.timers else -1
        if 0 <= index < len(
                self.timers) and isinstance(
                self.timers[index],
                dict):
            item = self.timers[index]
            self["current"].setText(item["title"])
            self["description"].setText(
                "   ·   ".join(
                    (_("Reminder"),
                     item["channel"],
                        strftime(
                        "%A %d %B, %H:%M",
                        localtime(
                            item["begin"])))))
            self["position"].setText(f"{index + 1} / {len(self.timers)}")
        elif 0 <= index < len(self.timers):
            timer = self.timers[index]
            self["current"].setText(timer.name)
            self["description"].setText(
                f"{timerState(timer)}   ·   {timer.service_ref.getServiceName()}   ·   {strftime('%A %d %B, %H:%M', localtime(timer.begin))}")
            self["position"].setText(f"{index + 1} / {len(self.timers)}")
        else:
            self["current"].setText(_("No timers"))
            self["description"].setText(
                _("Create a timer from the TV guide or from a programme's details (RED key)."))
            self["position"].setText("")

    def current(self):
        index = self["list"].getIndex() if self.timers else -1
        return self.timers[index] if 0 <= index < len(self.timers) else None

    def keyDelete(self):
        timer = self.current()
        if isinstance(timer, dict):  # HeadE2 reminder.
            from .reminders import reminders
            reminders.remove(timer)
            self.load()
        elif timer is not None:
            removeTimer(self.session, timer, lambda changed: self.load())

    def keyEdit(self):
        timer = self.current()
        # A reminder has nothing to edit: RED removes it.
        if timer is None or isinstance(timer, dict):
            return
        # Fallback tuner timers: the classic overview handles them.
        if getattr(timer, "external", False):
            self.close("classicTimers")
            return
        from .compat import timerEditScreen
        self.session.openWithCallback(self.edited, timerEditScreen(), timer)

    def edited(self, result):
        if not result or isinstance(result, bool) or not result[0]:
            self.load()
            return
        entry = result[1]
        try:
            from Components.TimerSanityCheck import TimerSanityCheck
            check = TimerSanityCheck(
                self.session.nav.RecordTimer.timer_list, entry)
            if not check.check() and check.getSimulTimerList():
                from Screens.TimerEdit import TimerSanityConflict
                self.session.openWithCallback(
                    lambda answer: self.load(),
                    TimerSanityConflict,
                    check.getSimulTimerList())
                return
            self.session.nav.RecordTimer.timeChanged(entry)
        except Exception:
            print_exc()
        self.load()
