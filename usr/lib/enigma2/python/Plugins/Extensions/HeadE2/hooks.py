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
"""Redirects InfoBar keys to HeadE2 screens.

The InfoBar binds every key to an entry in the 'actions' dictionary of one of
its ActionMaps when it is built.  HeadE2 swaps single entries of those
dictionaries (and keeps the originals), so nothing in enigma2 is patched and
everything can be put back at any time.
"""
from .log import log, print_exc

from enigma import eTimer

from Components.config import config

from .settings import cfg, debug

# (ActionMap name in the InfoBar, action name, ButtonSetup key name or None, config switch name)
HOOKS = (
    ("MenuActions", "showMenu", "mainMenu", "menuKey"),
    ("MenuActions", "showSetup", None, "setupKey"),
    ("actions", "showPluginBrowser", "directory", "pluginKey"),
    ("EPGActions", "EPGPressed", None, "guideKey"),
    ("EPGActions", "InfoPressed", None, "infoKey"),
    ("actions", "showMovies", None, "recordingsKey"),
    ("actions", "openTimerList", None, "timersKey"),
    ("ChannelSelectActions", "openServiceList", None, "channelKey"),
    ("ChannelSelectActions", "ChannelPlusPressedLong", None, "channelKey"),
    ("ChannelSelectActions", "ChannelMinusPressedLong", None, "channelKey"),
    ("SubserviceSelectionAction", "selectSubservices", "green", "greenKey"),
)

# The same keys on OpenPLi, whose InfoBar maps use other action names.
HOOKS_PLI = (
    ("MenuActions", "mainMenu", None, "menuKey"),
    ("EPGActions", "showEventInfoSingleEPG", None, "guideKey"),  # EPG key
    ("EPGActions", "showEventInfo", None, "infoKey"),  # INFO key
    ("actions", "showMovies", None, "recordingsKey"),
    ("TimerButtonActions", "timerSelection", None, "timersKey"),
    ("SubserviceSelectionAction", "subserviceSelection", "green", "greenKey"),
)

# OpenATV names of the original functions -> the same function on OpenPLi.
ACTION_ALIASES = {
    ("MenuActions", "showMenu"): ("MenuActions", "mainMenu"),
    ("EPGActions", "InfoPressed"): ("EPGActions", "showEventInfo"),
    ("EPGActions", "EPGPressed"): ("EPGActions", "showEventInfoSingleEPG"),
    ("actions", "openTimerList"): ("TimerButtonActions", "timerSelection"),
}
METHOD_ALIASES = {
    "keySelectSubservice": ("subserviceSelection",),
    "openTimerList": ("timerSelection",),
    "EPGPressed": ("showSingleEPG", "showDefaultEPG"),
    "showMainMenu": ("mainMenu",),
}

# OpenPLi opens the channel list from UP/DOWN with these, not with
# openServiceList().
METHOD_HOOKS_PLI = (
    ("switchChannelUp", "channelKey", False),
    ("switchChannelDown", "channelKey", False),
)

# InfoBar methods replaced on the instance.  The key maps above hold the methods
# bound when the InfoBar was built, so they need their own hook; everything else
# calls the method by name and lands here: the InfoBar itself (every channel list
# key ends in self.openServiceList()), the ButtonSetup hotkeys ("Infobar/<method>")
# and other plugins.  (method, config switch, handler gets the call arguments)
METHOD_HOOKS = (
    ("openServiceList", "channelKey", False),
    ("showMainMenu", "menuKey", False),
    ("showPluginBrowser", "pluginKey", False),
    ("showMovies", "recordingsKey", False),
    ("openTimerList", "timersKey", False),
    ("EPGPressed", "guideKey", False),
    ("InfoPressed", "infoKey", False),
    ("keySelectSubservice", "greenKey", True),
    ("showMoviePlayer", "recordingsKey", False),
    # RADIO key: the HeadE2 radio channels.
    ("showRadio", "channelKey", False),
    # Hotkeys of Screens/ButtonSetup.py (OpenATV).
    ("execButtonSetupProtected", "enabled", True),
    # Hotkeys of Screens/Hotkey.py (images with the older hotkey system).
    ("execHotkey", "enabled", True),
    ("mainMenu", "menuKey", False),  # "Infobar/mainMenu" of Screens/Hotkey.py.
    # "Infobar/openEventView" (INFO default in Screens/Hotkey.py).
    ("openEventView", "infoKey", False),
)


def epgKeyActions():
    """The InfobarEPGActions actions of the EPG and INFO keys in the image's keymap.
    OpenATV: EPG -> EPGPressed, INFO -> InfoPressed.  EGAMI: EPG -> InfoPressed, INFO -> IPressed."""
    epg, info = "EPGPressed", "InfoPressed"
    try:
        from os.path import isfile
        from xml.etree.ElementTree import parse
        from Tools.Directories import SCOPE_SKINS, resolveFilename
        name = getattr(
            getattr(
                config.usage,
                "keymap",
                None),
            "value",
            "") or ""
        path = name if isfile(name) else resolveFilename(
            SCOPE_SKINS, "keymap.xml")
        for keymap in parse(path).getroot().iter("map"):
            if keymap.get("context") != "InfobarEPGActions":
                continue
            for key in keymap.iter("key"):
                if "b" not in (
                        key.get("flags") or "") and "m" not in (
                        key.get("flags") or ""):
                    continue  # Only the short press.
                if key.get("id") == "KEY_EPG":
                    epg = key.get("mapto") or epg
                elif key.get("id") == "KEY_INFO":
                    info = key.get("mapto") or info
    except Exception:
        print_exc()
    return epg, info


# Hotkey functions that import and open a classic screen directly ("Module/..."),
# without any InfoBar function: path -> (config switch, HookManager method).
HOTKEY_SCREENS = {
    "Module/Screens.PluginBrowser/PluginBrowser": ("pluginKey", "onPlugins"),
    "Module/Screens.Timers/RecordTimerOverview": ("timersKey", "onTimers"),
    "Module/Screens.TimerEdit/TimerEditList": ("timersKey", "onTimers"),
}


class HookManager:
    def __init__(self):
        self.infobar = None
        self.session = None
        self.home = None  # Open HeadE2 home, if any.
        self.pending = None
        self.laterTimer = None
        self.saved = {}  # (mapName, action) -> original callable.
        self.savedMethods = {}  # InfoBar method name -> original bound method.
        self.attempts = 0
        self.timer = None

    def attach(self, session, infobar):
        # OpenATV calls WHERE_INFOBARLOADED from InfoBarShowHide.__init__, while the
        # InfoBar is still being built: "MenuActions" and other maps do not exist yet.
        # So the keys are redirected a moment later, once the InfoBar is
        # complete.
        self.session = session
        self.infobar = infobar
        self.attempts = 0
        try:
            from .history import history
            # Viewing time per channel, for the Favourites row.
            history.start(session)
            from .reminders import reminders
            # On-screen notice before programmes with a reminder.
            reminders.start(session, infobar)
            from .update import startupCheck
            # Asks to update when GitHub has a newer version (once per boot).
            startupCheck.start(session)
            # A theme that left the plugin (0.1.4) comes back by download.
            self.themeTimer = eTimer()
            self.themeTimer.callback.append(self.restoreTheme)
            self.themeTimer.start(45000, True)
        except Exception:
            print_exc()
        self.timer = eTimer()
        self.timer.callback.append(self.delayedInstall)
        self.timer.start(500, True)

    def restoreTheme(self):
        try:
            from .themesui import restoreMovedTheme
            restoreMovedTheme()
        except Exception:
            print_exc()

    def delayedInstall(self):
        if self.infobar is None:
            return
        missing = [
            f"{mapName}.{action}" for mapName,
            action,
            _hotkey,
            switch in self.keyTables()[0] if getattr(
                cfg,
                switch).value and (
                self.getActions(mapName) is None or action not in self.getActions(mapName))]
        if missing and self.attempts < 20:
            self.attempts += 1
            # The InfoBar is not complete yet, try again.
            self.timer.start(500, True)
            return
        self.logInfoBar()
        self.install()
        redirected = ", ".join(
            [f"{m}.{a}" for m, a in self.saved] + [f"{m}()" for m in self.savedMethods]) or "none"
        log(f"[HeadE2] Keys redirected: {redirected}.")
        try:
            hotkey = config.misc.ButtonSetup.green.value
        except Exception:
            try:
                hotkey = config.misc.hotkey.green.value  # Screens/Hotkey.py
            except Exception:
                hotkey = "?"
        log(
            f"[HeadE2] GREEN: hotkey '{hotkey or '-'}', green key setting {getattr(getattr(config.usage, 'subservice', None), 'value', '?')}.")

    def logInfoBar(self):
        """With 'Debug log' on: the InfoBar of this image, its action maps with their actions
        and the key functions HeadE2 looks for.  What is needed to support a new image (EGAMI,
        OpenViX...) without guessing."""
        from .log import debugEnabled
        if not debugEnabled() or self.infobar is None:
            return
        try:
            bases = [cls.__name__ for cls in type(self.infobar).__mro__]
            log(f"InfoBar of this image: {type(self.infobar).__module__}.{type(self.infobar).__name__}, classes: {', '.join(bases)}")
            for name in sorted(self.infobar.keys()):
                actions = self.getActions(name)
                if actions is None:
                    continue
                contexts = getattr(
                    self.infobar[name], "contexts", None) or getattr(
                    self.infobar[name], "context", None)
                items = ", ".join(
                    f"{action}={getattr(function, '__name__', '?')}" for action,
                    function in sorted(
                        actions.items()))
                log(f"InfoBar map '{name}' {list(contexts) if isinstance(contexts, (list, tuple)) else contexts or ''}: {items}")
            found = [
                name for name,
                _switch,
                _args in METHOD_HOOKS if callable(
                    getattr(
                        self.infobar,
                        name,
                        None))]
            log(
                f"InfoBar functions HeadE2 can take: {', '.join(found) or 'none'}")
        except Exception:
            print_exc()

    def detach(self):
        if self.timer is not None:
            self.timer.stop()
        self.uninstall()
        self.infobar = None

    def install(self):
        if self.infobar is None or not cfg.enabled.value:
            return
        handlers = {
            "showMenu": self.onMenu,
            "showSetup": self.onSetup,
            "showPluginBrowser": self.onPlugins,
            "openServiceList": self.onChannels,
            "ChannelPlusPressedLong": self.onChannels,
            "ChannelMinusPressedLong": self.onChannels,
            "EPGPressed": self.onGuide,
            "InfoPressed": self.onInfo,
            "showMovies": self.onRecordings,
            "openTimerList": self.onTimers,
            "showMainMenu": self.onMenu,
            "keySelectSubservice": self.onSubservice,
            "showMoviePlayer": self.onRecordings,
            "showRadio": self.onRadio,
            "execButtonSetupProtected": lambda *args: self.onHotkey("execButtonSetupProtected", *args),
            "execHotkey": lambda *args: self.onHotkey("execHotkey", *args),
            "mainMenu": self.onMenu,
            "openEventView": self.onInfo,
            "selectSubservices": self.onSubservice,
            # OpenPLi.
            "showEventInfo": self.onInfo,
            "showEventInfoSingleEPG": self.onGuide,
            "timerSelection": self.onTimers,
            "subserviceSelection": self.onSubservice,
            "switchChannelUp": self.onChannels,
            "switchChannelDown": self.onChannels,
        }
        hooks, methodHooks = self.keyTables()
        # The EPG and INFO keys by what the image's keymap gives them (EGAMI:
        # EPG is InfoPressed).
        epgAction, infoAction = self.epgActions = epgKeyActions(
        ) if hooks is HOOKS else ("EPGPressed", "InfoPressed")
        if hooks is HOOKS and (
                epgAction,
                infoAction) != (
                "EPGPressed",
                "InfoPressed") and epgAction != infoAction:
            debug(f"Keymap: EPG key -> {epgAction}, INFO key -> {infoAction}.")
            handlers[epgAction] = self.onGuide
            handlers[infoAction] = self.onInfo
            swap = {"EPGPressed": epgAction, "InfoPressed": infoAction}
            switches = {"EPGPressed": "guideKey", "InfoPressed": "infoKey"}
            hooks = tuple(
                h for h in hooks if h[1] not in swap) + tuple(
                ("EPGActions",
                 swap[action],
                    None,
                    switches[action]) for action in (
                    "EPGPressed",
                    "InfoPressed"))
            methodHooks = tuple(m for m in methodHooks if m[0] not in swap and m[0] not in swap.values(
            )) + tuple((swap[action], switches[action], False) for action in ("EPGPressed", "InfoPressed"))
        for name, switch, passArgs in methodHooks:
            if getattr(cfg, switch).value:
                self.replaceMethod(name, handlers[name], passArgs)
        for mapName, action, hotkey, switch in hooks:
            if not getattr(cfg, switch).value:
                continue
            if hotkey and cfg.respectHotkeys.value and self.hotkeyAssigned(
                    hotkey):
                debug(
                    f"Key '{hotkey}' has a ButtonSetup assignment, '{action}' is left alone.")
                continue
            self.replace(mapName, action, handlers[action])

    def keyTables(self):
        """OpenATV / OE-Alliance names, or OpenPLi's: chosen by what the InfoBar's MENU map holds."""
        menu = self.getActions("MenuActions") or {}
        if "showMenu" not in menu and "mainMenu" in menu:
            return HOOKS_PLI, METHOD_HOOKS + METHOD_HOOKS_PLI
        return HOOKS, METHOD_HOOKS

    def uninstall(self):
        if self.infobar is not None:
            for (mapName, action), original in list(self.saved.items()):
                actions = self.getActions(mapName)
                if actions is not None:
                    actions[action] = original
            for name in self.savedMethods:
                if name in self.infobar.__dict__:
                    # The class method is visible again.
                    delattr(self.infobar, name)
        self.saved.clear()
        self.savedMethods.clear()

    def replaceMethod(self, name, handler, passArgs=False):
        if name in self.infobar.__dict__:
            delattr(self.infobar, name)  # Never wrap our own wrapper.
        original = getattr(self.infobar, name, None)
        if not callable(original):
            debug(f"InfoBar method '{name}' not in this image.")
            return
        self.savedMethods[name] = original

        def wrapper(*args, **kwargs):
            try:
                return handler(*args, **kwargs) if passArgs else handler()
            except Exception:
                log(
                    f"[HeadE2] Error: Handler for method '{name}' failed, using the original function.")
                print_exc()
                return original(*args, **kwargs)
        setattr(self.infobar, name, wrapper)
        debug(f"Replaced InfoBar method '{name}'.")

    def callOriginalMethod(self, name, *args):
        """The InfoBar function as the image made it (classic screens)."""
        for candidate in (name,) + METHOD_ALIASES.get(name, ()):
            original = self.savedMethods.get(candidate)
            if callable(original):
                return original(*args) if candidate == name else original()
            if self.infobar is not None:
                # Class function: never our wrapper.
                original = getattr(type(self.infobar), candidate, None)
                if callable(original):
                    return original(
                        self.infobar,
                        *
                        args) if candidate == name else original(
                        self.infobar)
        return self.openClassicScreen(name)

    def openClassicScreen(self, name):
        """Images without that InfoBar function (OpenPLi): the classic screen itself."""
        if self.session is None:
            return None
        if name == "showPluginBrowser":
            from Screens.PluginBrowser import PluginBrowser
            return self.session.open(PluginBrowser)
        if name == "showSetup":
            from Screens.Menu import Menu, mdom
            for menu in mdom.getroot().iter("menu"):
                if menu.get("key") == "setup":
                    return self.session.open(Menu, menu)
        print(f"[HeadE2] Warning: No classic function '{name}' in this image.")
        return None

    def reinstall(self):
        self.uninstall()
        self.install()

    @staticmethod
    def hotkeyAssigned(key):
        # OpenATV ButtonSetup.py, older Hotkey.py.
        for section in ("ButtonSetup", "hotkey"):
            try:
                if getattr(getattr(config.misc, section), key).value.strip():
                    return True
            except Exception:
                pass
        return False

    def getActions(self, mapName):
        try:
            actionMap = self.infobar[mapName]
        except Exception:
            return None
        actions = getattr(actionMap, "actions", None)
        return actions if isinstance(actions, dict) else None

    def replace(self, mapName, action, handler):
        actions = self.getActions(mapName)
        if actions is None or action not in actions:
            log(
                f"[HeadE2] Warning: InfoBar action '{mapName}.{action}' not found, key not redirected.")
            return
        key = (mapName, action)
        if key not in self.saved:
            self.saved[key] = actions[action]
        actions[action] = self.safe(handler, key)
        debug(f"Redirected '{mapName}.{action}'.")

    def safe(self, handler, key):
        def wrapper(*args, **kwargs):
            try:
                return handler()
            except Exception:
                log(
                    f"[HeadE2] Error: Handler for '{key[0]}.{key[1]}' failed, using the original function.")
                print_exc()
                return self.callOriginal(*key)
        return wrapper

    def callOriginal(self, mapName, action):
        for key in ((mapName, action), ACTION_ALIASES.get((mapName, action))):
            if key is None:
                continue
            original = self.saved.get(key)
            if original is None and self.infobar is not None:
                actions = self.getActions(key[0])
                original = actions.get(key[1]) if actions else None
            if callable(original):
                return original()
        return self.openClassicScreen(action)

    # Key handlers.
    #
    def onMenu(self):
        from .home import HeadE2Home, runAfterHome
        from .skins import ensureApplied
        ensureApplied()  # Screens the skin took back after start-up.

        def closed(result=None):
            self.home = None
            runAfterHome(self, result)
        self.home = self.session.openWithCallback(closed, HeadE2Home, self)

    def onSetup(self):
        from .menugrid import openMenuGrid
        if not openMenuGrid(self.session, "setup"):
            self.callOriginal("MenuActions", "showSetup")

    def onChannels(self):
        from .channels import HeadE2Channels
        self.session.openWithCallback(
            self.channelsClosed, HeadE2Channels, self.infobar)

    def onHelp(self):
        from .help import HeadE2Help
        self.session.open(HeadE2Help)

    def onSearch(self):
        from .search import HeadE2Search
        self.session.openWithCallback(
            self.runResult, HeadE2Search, self.infobar)

    def onRadio(self):
        from .channels import HeadE2Channels
        self.session.openWithCallback(
            self.channelsClosed,
            HeadE2Channels,
            self.infobar,
            None,
            True)

    def channelsClosed(self, result=None):
        # Opened only now: opening it while the browser was closing crashed
        # enigma2.
        if result == "classic":
            self.callOriginalMethod("openServiceList")
        elif result == "guide":
            self.onGuide()

    def runResult(self, result=None):
        from .actions import runResult
        runResult(self.infobar, result)

    def onGuide(self):
        from .guide import HeadE2Guide
        self.session.openWithCallback(
            self.runResult, HeadE2Guide, self.infobar)

    def onInfo(self):
        from .data import currentEvents, currentService
        from .eventview import HeadE2Event
        ref, refString, name, number = currentService(self.session)
        now, nextEvent = currentEvents(self.session)
        if now is None or not refString:
            return self.callOriginal("EPGActions", getattr(
                self, "epgActions", ("", "InfoPressed"))[1])
        self.session.openWithCallback(
            self.runResult,
            HeadE2Event,
            self.infobar,
            refString,
            now)

    def onRecordings(self):
        from .recordings import HeadE2Recordings
        self.session.openWithCallback(
            self.runResult, HeadE2Recordings, self.infobar)

    def onTimers(self):
        from .timers import HeadE2Timers
        self.session.openWithCallback(self.runResult, HeadE2Timers)

    def onQuick(self):
        from .quickpanel import HeadE2Quick
        self.session.openWithCallback(
            self.runResult, HeadE2Quick, self.infobar)

    def onPlugins(self):
        from .plugingrid import HeadE2Plugins
        self.session.open(HeadE2Plugins)

    def onSubservice(self, noSubservice=True):
        """GREEN: subservices stay OpenATV's; without them the screen chosen in OpenATV's
        "green key" setting (timers or plugin browser) opens as the HeadE2 version."""
        infobar = self.infobar
        subservice = getattr(config.usage, "subservice", None)
        if subservice is None:
            # OpenPLi: GREEN shows the subservices when there are some, else
            # HeadE2's apps.
            from .compat import hasSubservices
            if hasSubservices(self.session) or not cfg.pluginKey.value:
                return self.callOriginalMethod("keySelectSubservice")
            return self.onPlugins()
        value = subservice.value
        if value > 1 and infobar.countSubservices():
            return self.callOriginalMethod("keySelectSubservice", noSubservice)
        if not noSubservice:
            return None
        if value in (0, 2):
            return self.onTimers() if cfg.timersKey.value else self.callOriginalMethod(
                "keySelectSubservice", noSubservice)
        return self.onPlugins() if cfg.pluginKey.value else self.callOriginalMethod(
            "keySelectSubservice", noSubservice)

    def onHotkey(self, method, selected=None, *args):
        """A hotkey (Tasti rapidi) that opens the classic plugin browser or timers opens HeadE2's."""
        path = selected[1] if selected and len(selected) > 1 else ""
        switch, opener = HOTKEY_SCREENS.get(path, (None, None))
        if opener and getattr(cfg, switch).value:
            debug(f"Hotkey '{path}' opens the HeadE2 screen.")
            return getattr(self, opener)()
        return self.callOriginalMethod(method, selected, *args)

    def runLater(self, result):
        """Runs a result once the screens that produced it have finished closing."""
        if not result:
            return
        self.pending = result
        self.laterTimer = eTimer()
        self.laterTimer.callback.append(self.runPending)
        self.laterTimer.start(250, True)

    def runPending(self):
        result, self.pending = getattr(self, "pending", None), None
        if not result:
            return
        home = getattr(self, "home", None)
        if home is not None and self.session.current_dialog is home:
            # Back to the TV first; the home runs the result once it has
            # closed.
            home.close(result)
        else:
            self.runResult(result)

    # Original InfoBar functions used by the home tiles.
    #
    def openClassicMenu(self):
        """The image's main menu.  With 'Classic menu with the skin's look' on, the menu and
        every screen opened from it keep the skin's look until the menu closes."""
        from .settings import cfg
        from .skins import resume, suspend
        if not cfg.classicMenuOriginal.value:
            return self.callOriginal("MenuActions", "showMenu")
        suspend()
        try:
            result = self.callOriginal("MenuActions", "showMenu")
        except Exception:
            resume()
            raise
        dialog = getattr(self.session, "current_dialog", None)
        if dialog is None or dialog is self.infobar or not hasattr(
                dialog, "onClose"):
            # Nothing opened (protected by a PIN that was not given...).
            resume()
        else:
            dialog.onClose.append(resume)
        return result

    def openPluginBrowser(self):
        return self.callOriginalMethod("showPluginBrowser")


hookManager = HookManager()
