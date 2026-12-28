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
"""Online update from GitHub.

The version on GitHub is read from __init__.py on the main branch (the same
__version__ line used by the release workflow). The update runs the official
installer.sh in a Console, then offers a GUI restart.

- checkVersion(callback): callback(remoteVersion or None), in the background.
- startUpdate(session): installs and asks to restart the GUI.
- startupCheck(session): once after boot, a minute later, asks to update when a
  newer version exists (once per version: "No" is remembered). The question has
  no timeout, so a box left alone does not count as "No".
"""
from re import search
from time import time
from .log import print_exc
from urllib.request import Request, urlopen

from enigma import eTimer
from twisted.internet import threads

from . import PLUGIN_VERSION, _
from .settings import cfg, debug

GITHUB_REPO = "OwnerPlugins/HeadE2"

# Online update switch: True stops every check and install (test builds).
UPDATES_PAUSED = False
RAW = "https://raw.githubusercontent.com/" + GITHUB_REPO + "/main/"
VERSION_URL = RAW + "usr/lib/enigma2/python/Plugins/Extensions/HeadE2/__init__.py"
INSTALLER_URL = RAW + "installer.sh"
INSTALL_COMMAND = 'wget -q --no-check-certificate "%s" -O - | /bin/sh' % INSTALLER_URL
TIMEOUT = 10
# ms after the InfoBar is ready: the network is up by then.
STARTUP_DELAY = 60 * 1000
RETRY_DELAY = 30 * 1000  # ms, while the user is in a menu.
MAX_RETRIES = 20


def versionTuple(version):
    """'0.1.10' -> (0, 1, 10); anything that is not a number is ignored."""
    try:
        return tuple(int(part) for part in str(
            version).strip().split(".") if part.isdigit())
    except Exception:
        return ()


def isNewer(remote, local=PLUGIN_VERSION):
    return bool(remote) and versionTuple(remote) > versionTuple(local)


def parseVersion(text):
    match = search(r'__version__\s*=\s*["\']([^"\']+)["\']', text)
    return match.group(1).strip() if match else None


def _fetchVersion():
    # The query string skips stale copies in the GitHub cache.
    request = Request(
        f"{VERSION_URL}?t={int(time())}", headers={
            "User-Agent": "HeadE2/Enigma2"})
    with urlopen(request, timeout=TIMEOUT) as response:
        return parseVersion(response.read().decode("utf-8", "ignore"))


def checkVersion(callback):
    """Calls callback(remoteVersion) on the main thread; None when GitHub can't be reached."""
    if UPDATES_PAUSED:
        callback(None)
        return

    def failed(failure):
        debug(f"Update check failed: {failure.getErrorMessage()}")
        callback(None)

    threads.deferToThread(_fetchVersion).addCallbacks(callback, failed)


def startUpdate(session, onFinished=None):
    """Runs the installer in a Console, then asks to restart the GUI."""
    if UPDATES_PAUSED:
        return
    from Screens.Console import Console
    from Screens.MessageBox import MessageBox

    def restart(answer):
        if answer:
            from Screens.Standby import TryQuitMainloop
            session.open(TryQuitMainloop, 3)
        elif onFinished:
            onFinished()

    def finished(*args):
        session.openWithCallback(
            restart, MessageBox,
            _("HeadE2 has been updated. Restart the GUI now to use the new version?"),
            MessageBox.TYPE_YESNO)

    session.openWithCallback(
        finished,
        Console,
        title=_("Updating HeadE2"),
        cmdlist=[INSTALL_COMMAND])


class StartupCheck:
    """One check per boot. The question waits until the user is watching TV."""

    def __init__(self):
        self.session = None
        self.remote = None
        self.retries = 0
        self.timer = None
        self.done = False

    def start(self, session):
        if self.done or UPDATES_PAUSED or not cfg.checkUpdates.value:
            return
        self.done = True
        self.session = session
        self.timer = eTimer()
        self.timer.callback.append(self.check)
        self.timer.start(STARTUP_DELAY, True)

    def check(self):
        checkVersion(self.checked)

    def checked(self, remote):
        debug(f"Update check: installed {PLUGIN_VERSION}, GitHub {remote}")
        if not isNewer(remote) or remote == cfg.updateSkipped.value:
            return
        self.remote = remote
        self.ask()

    def ask(self):
        session = self.session
        try:
            from Screens.InfoBar import InfoBar
            watching = session.current_dialog is InfoBar.instance and not session.dialog_stack
        except Exception:
            watching = False
        if not watching:
            # In a menu or in a player: ask a bit later, on the TV.
            self.retries += 1
            if self.retries <= MAX_RETRIES:
                self.timer = eTimer()
                self.timer.callback.append(self.ask)
                self.timer.start(RETRY_DELAY, True)
            return
        from Screens.MessageBox import MessageBox
        session.openWithCallback(
            self.answered,
            MessageBox,
            _("HeadE2 %s is available (installed: %s).\nUpdate now?") %
            (self.remote,
             PLUGIN_VERSION),
            MessageBox.TYPE_YESNO,
            default=False)

    def answered(self, answer):
        if answer:
            startUpdate(self.session)
            return
        try:
            # Not asked again for this version; the About screen can still
            # update.
            cfg.updateSkipped.value = self.remote
            cfg.updateSkipped.save()
            from Components.config import configfile
            configfile.save()
        except Exception:
            print_exc()


startupCheck = StartupCheck()
