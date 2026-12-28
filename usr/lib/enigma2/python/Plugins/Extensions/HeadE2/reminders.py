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
"""HeadE2 reminders: a notice on screen a few minutes before a programme starts.

Unlike an OpenATV zap timer nothing happens by itself: the notice says what starts and
on which channel, OK switches to it, EXIT closes the notice.  Reminders are kept in
config.plugins.HeadE2.reminders (JSON) and checked every 20 seconds.
"""
from json import dumps, loads
from time import localtime, strftime, time
from .log import print_exc

from enigma import eTimer

from Components.ActionMap import ActionMap
from Components.Label import Label
from Screens.Screen import Screen

from .compat import fixSkin
from . import _
from . import theme as T
from .settings import cfg, debug
from .theme import FONT_BOLD, FONT_REGULAR, FONT_SEMI, accent, accentImagePath, e2, registerFonts

CHECK_MS = 20000
NOTICE_SECONDS = 90  # The notice closes by itself after this time.


class Reminders:
    def __init__(self):
        self.session = None
        self.infobar = None
        # [{"ref", "begin", "end", "title", "channel", "notified"}]
        self.items = None
        self.timer = None
        self.notice = None

    def start(self, session, infobar):
        self.session = session
        self.infobar = infobar
        if self.timer is None:
            self.timer = eTimer()
            self.timer.callback.append(self.check)
        self.timer.start(CHECK_MS)

    def load(self):
        if self.items is None:
            try:
                self.items = [
                    item for item in loads(
                        cfg.reminders.value or "[]") if isinstance(
                        item, dict)]
            except ValueError:
                self.items = []
        return self.items

    def save(self):
        try:
            cfg.reminders.value = dumps(self.items or [])
            cfg.reminders.save()
            from Components.config import configfile
            configfile.save()
        except Exception:
            print_exc()

    def find(self, refString, event):
        for item in self.load():
            if item["ref"] == refString and abs(
                    item["begin"] - event.begin) < 60:
                return item
        return None

    def add(self, refString, event, channel):
        if self.find(refString, event) is None:
            self.load().append({"ref": refString,
                                "begin": int(event.begin),
                                "end": int(event.begin + event.duration),
                                "title": event.title,
                                "channel": channel,
                                "notified": False})
            self.items.sort(key=lambda item: item["begin"])
            self.save()
            debug(
                f"Reminder added: {event.title} {strftime('%d/%m %H:%M', localtime(event.begin))}")

    def remove(self, item):
        if item in self.load():
            self.items.remove(item)
            self.save()

    def upcoming(self):
        now = time()
        return [item for item in self.load() if item["end"] > now]

    def check(self):
        """Notice for the first reminder due; finished programmes are forgotten."""
        now = time()
        items = self.load()
        before = len(items)
        self.items = [item for item in items if item["end"] > now]
        changed = len(self.items) != before
        lead = int(cfg.reminderMinutes.value) * 60
        for item in self.items:
            if not item.get("notified") and now >= item["begin"] - lead:
                if self.canShow():
                    item["notified"] = True
                    changed = True
                    self.show(item)
                break
        if changed:
            self.save()

    def canShow(self):
        if self.session is None or self.notice is not None:
            return False
        try:
            from Screens.Standby import inStandby
            if inStandby:
                return False
        except ImportError:
            pass
        return True

    def show(self, item):
        try:
            self.notice = self.session.openWithCallback(
                lambda result=None: self.closed(
                    item, result), HeadE2Notice, item)
        except Exception:
            self.notice = None
            print_exc()

    def closed(self, item, result):
        self.notice = None
        if result:
            from .actions import zapToService
            zapToService(self.infobar, item["ref"])


def noticeSkin():
    T.applyTheme()
    a = e2(accent())
    return f"""
    <screen name="HeadE2Notice" position="1300,700" size="580,300" flags="wfNoBorder" backgroundColor="#FF000000" resolution="1920,1080">
        <eLabel position="0,0" size="580,300" backgroundColor="{e2(T.PANEL)}" cornerRadius="24" />
        <eLabel position="0,0" size="580,6" backgroundColor="{a}" cornerRadius="3" zPosition="1" />
        <ePixmap pixmap="{accentImagePath('logo')}" position="30,30" size="40,40" alphaTest="blend" scale="scale" zPosition="1" />
        <widget name="heading" position="84,28" size="470,44" font="{FONT_SEMI};24" foregroundColor="{a}" backgroundColor="{e2(T.PANEL)}" transparent="1" verticalAlignment="center" noWrap="1" zPosition="1" />
        <widget name="title" position="30,88" size="520,84" font="{FONT_BOLD};34" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.PANEL)}" transparent="1" zPosition="1" />
        <widget name="when" position="30,180" size="520,36" font="{FONT_REGULAR};24" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{e2(T.PANEL)}" transparent="1" noWrap="1" zPosition="1" />
        <eLabel text="OK" position="30,240" size="52,36" font="{FONT_SEMI};19" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.TRACK)}" cornerRadius="8" horizontalAlignment="center" verticalAlignment="center" zPosition="1" />
        <widget name="okText" position="92,238" size="200,40" font="{FONT_REGULAR};21" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{e2(T.PANEL)}" transparent="1" verticalAlignment="center" noWrap="1" zPosition="1" />
        <eLabel text="EXIT" position="300,240" size="72,36" font="{FONT_SEMI};19" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.TRACK)}" cornerRadius="8" horizontalAlignment="center" verticalAlignment="center" zPosition="1" />
        <widget name="exitText" position="382,238" size="180,40" font="{FONT_REGULAR};21" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{e2(T.PANEL)}" transparent="1" verticalAlignment="center" noWrap="1" zPosition="1" />
    </screen>"""


class HeadE2Notice(Screen):
    def __init__(self, session, item):
        registerFonts()
        self.skin = fixSkin(noticeSkin())
        Screen.__init__(self, session)
        self.skinName = "HeadE2Notice"
        self.item = item
        minutes = max(0, int((item["begin"] - time() + 59) // 60))
        self["heading"] = Label(
            _("Starting in %d min") %
            minutes if minutes else _("Starting now"))
        self["title"] = Label(item["title"])
        self["when"] = Label(
            f"{item['channel']}  ·  {strftime('%H:%M', localtime(item['begin']))}")
        self["okText"] = Label(_("watch"))
        self["exitText"] = Label(_("close"))
        self["actions"] = ActionMap(
            ["OkCancelActions"], {
                "ok": lambda: self.close(True), "cancel": lambda: self.close(False)}, prio=-2)
        self.closeTimer = eTimer()
        self.closeTimer.callback.append(lambda: self.close(False))
        self.closeTimer.start(NOTICE_SECONDS * 1000, True)
        self.onClose.append(self.closeTimer.stop)


reminders = Reminders()
