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
"""What the user watches: the most watched channels (Favourites row) and the recordings
started and not finished (Continue watching row).

Viewing time is counted per channel from the navigation events (a zap closes the time on
the previous channel) and kept in /etc/enigma2/HeadE2/history.json.  Recent viewing counts
more: the time halves every two weeks.  Recordings come from enigma2's own resume points.
"""
from json import dump, load
from os import makedirs, replace
from os.path import basename, exists, splitext
from time import time
from .log import print_exc

from enigma import eServiceCenter, eServiceReference, iPlayableService

from .settings import debug

HISTORY_FILE = "/etc/enigma2/HeadE2/history.json"
MIN_SECONDS = 60  # Shorter visits (zapping through) do not count.
HALF_LIFE_DAYS = 14.0
MAX_ENTRIES = 300


def isRecording(refString):
    """A file played from disk (recording, video) rather than a broadcast channel."""
    parts = refString.split(":")
    return len(parts) > 10 and parts[10].startswith("/")


class WatchHistory:
    def __init__(self):
        self.session = None
        # Reference string -> {"s": seconds, "t": last time watched}.
        self.data = None
        self.current = None
        self.since = 0

    def start(self, session):
        if self.session is not None:
            return
        self.session = session
        try:
            session.nav.event.append(self.navEvent)
        except Exception:
            print_exc()
        self.serviceChanged()

    def load(self):
        if self.data is None:
            try:
                with open(HISTORY_FILE, encoding="utf-8") as fd:
                    self.data = load(fd)
                if not isinstance(self.data, dict):
                    self.data = {}
            except (OSError, ValueError):
                self.data = {}
        return self.data

    def save(self):
        try:
            makedirs("/etc/enigma2/HeadE2", exist_ok=True)
            temporary = HISTORY_FILE + ".tmp"
            with open(temporary, "w", encoding="utf-8") as fd:
                dump(self.data, fd)
            replace(temporary, HISTORY_FILE)
        except OSError:
            print_exc()

    def navEvent(self, event):
        if event == iPlayableService.evStart:
            self.serviceChanged()

    def serviceChanged(self):
        """Closes the time on the channel left, starts counting on the new one."""
        now = time()
        self.closeCurrent(now)
        try:
            ref = self.session.nav.getCurrentlyPlayingServiceOrGroup()
            refString = ref.toString() if ref is not None else ""
        except Exception:
            refString = ""
        self.current = refString if refString and not isRecording(
            refString) else None
        self.since = now

    def closeCurrent(self, now):
        if self.current and now - self.since >= MIN_SECONDS:
            data = self.load()
            entry = data.setdefault(self.current, {"s": 0, "t": 0})
            # A day left on one channel counts 6 hours.
            entry["s"] = int(entry.get("s", 0) +
                             min(now - self.since, 6 * 3600))
            entry["t"] = int(now)
            if len(data) > MAX_ENTRIES:
                for key in sorted(
                        data, key=lambda k: self.score(
                            data[k], now))[
                        :len(data) - MAX_ENTRIES]:
                    del data[key]
            self.save()
            debug(f"History: {self.current} +{int(now - self.since)}s")

    @staticmethod
    def score(entry, now):
        ageDays = max(0.0, (now - entry.get("t", 0)) / 86400.0)
        return entry.get("s", 0) * 0.5 ** (ageDays / HALF_LIFE_DAYS)

    def favourites(self, count=15, radio=None):
        """Most watched channels, best first: list of eServiceReference.  radio: only radio
        (True), only TV (False) or both (None)."""
        now = time()
        data = dict(self.load())
        # The channel on now counts too.
        if self.current and now - self.since >= MIN_SECONDS:
            entry = dict(data.get(self.current, {"s": 0}))
            entry["s"] = entry.get("s", 0) + now - self.since
            entry["t"] = now
            data[self.current] = entry
        refs = []
        for key in sorted(
                data,
                key=lambda k: self.score(
                    data[k],
                    now),
                reverse=True):
            ref = eServiceReference(key)
            if not ref.valid():
                continue
            if radio is not None:
                from .channels import isRadioRef
                if isRadioRef(ref) != radio:
                    continue
            refs.append(ref)
            if len(refs) >= count:
                break
        return refs


def continueWatching(count=15):
    """Recordings started and not finished, last watched first: list of
    (eServiceReference, title, percent watched, minutes left)."""
    from .compat import resumePoints
    resumePointCache = resumePoints()
    if not resumePointCache:
        return []
    items = []
    for key, entry in sorted(resumePointCache.items(
    ), key=lambda item: item[1][0] if item[1] else 0, reverse=True):
        try:
            lastSeen, position, length = entry
            path = key.split(":")[-1]
            if not position or not length or not path.startswith(
                    "/") or not exists(path):
                continue
            percent = int(position * 100 / length)
            if percent < 3 or percent > 92:  # Barely started or watched to the credits.
                continue
            ref = eServiceReference(key)
            info = eServiceCenter.getInstance().info(ref)
            title = (
                info.getName(ref) if info else "") or splitext(
                basename(path))[0]
            items.append(
                (ref, title, percent, max(
                    1, int(
                        (length - position) / 90000 / 60))))
        except Exception:
            continue
        if len(items) >= count:
            break
    return items


history = WatchHistory()
