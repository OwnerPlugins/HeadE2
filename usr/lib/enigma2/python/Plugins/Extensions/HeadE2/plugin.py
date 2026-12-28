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
"""HeadE2 entry points.

- WHERE_INFOBARLOADED (OpenATV / OE-Alliance): gets the InfoBar once it exists
  and redirects keys.
- WHERE_SESSIONSTART (OpenPLi and images without WHERE_INFOBARLOADED): waits
  for Screens.InfoBar.InfoBar.instance, then does the same.
- WHERE_PLUGINMENU: HeadE2 settings in the plugin browser.
- WHERE_MENU: 'HeadE2' entry in the classic Setup menu, so the settings are
  reachable even with every key redirected.
"""
from .log import log, print_exc

from Plugins.Plugin import PluginDescriptor

from . import PLUGIN_VERSION, PluginLanguageDomain, _
from .settings import cfg  # noqa: F401 - registers config.plugins.HeadE2 at start-up.

try:
    from .theme import registerFonts
    registerFonts()
    from .skins import apply as applySkins
    # Before the InfoBar is created, so it can take the HeadE2 look.
    applySkins()
except Exception:
    print_exc()


def infobarLoaded(
        reason,
        session=None,
        instance=None,
        typeInfoBar=None,
        **kwargs):
    # MoviePlayer and others also use this hook.
    if typeInfoBar != "InfoBar" or instance is None:
        return
    try:
        from .hooks import hookManager
        if reason == 1:
            from .skins import ensureApplied
            ensureApplied()
            hookManager.attach(session, instance)
        else:
            hookManager.detach()
    except Exception:
        log(
            "[HeadE2] Error: Unable to attach to the InfoBar, keys are left unchanged.")
        print_exc()


class InfoBarWatcher:
    """For images without WHERE_INFOBARLOADED (OpenPLi).

    WHERE_SESSIONSTART runs before the InfoBar (and before any start-up
    wizard) is created, so InfoBar.instance is polled until it exists.
    """

    def __init__(self):
        self.session = None
        self.timer = None

    def start(self, session):
        from enigma import eTimer
        self.session = session
        if self.timer is None:
            self.timer = eTimer()
            self.timer.callback.append(self.check)
        self.timer.start(500, True)

    def check(self):
        try:
            from Screens.InfoBar import InfoBar
            instance = InfoBar.instance
        except Exception:
            instance = None
        if instance is None:
            self.timer.start(500, True)
            return
        infobarLoaded(1, session=self.session, instance=instance,
                      typeInfoBar="InfoBar")
        try:
            instance.onClose.append(
                lambda: infobarLoaded(0, session=self.session,
                                      instance=instance,
                                      typeInfoBar="InfoBar"))
        except Exception:
            print_exc()


infobarWatcher = InfoBarWatcher()


def sessionStart(reason, session=None, **kwargs):
    if reason == 0 and session is not None:
        infobarWatcher.start(session)


def skinChanged(session=None, **kwargs):
    try:
        from .theme import clearPixmapCache, registerFonts
        registerFonts(force=True)
        clearPixmapCache()
        from .skins import apply, forget
        forget()
        apply()
    except Exception:
        print_exc()


def openSettings(session, **kwargs):
    from Components.ActionMap import ActionMap
    from Components.Sources.StaticText import StaticText
    from Screens.Setup import Setup

    class HeadE2Setup(Setup):
        """The HeadE2 settings: YELLOW themes to download, BLUE the About screen (credits,
        coffee), INFO the help."""

        def __init__(self, session, *args, **kwargs):
            from .skins import setupSkin
            from .theme import registerFonts
            registerFonts()
            from .compat import fixSkin
            self.skin = fixSkin(setupSkin("HeadE2Setup", blue=True))
            Setup.__init__(self, session, *args, **kwargs)
            self.skinName = "HeadE2Setup"
            self["key_blue"] = StaticText(_("About"))
            self["key_yellow"] = StaticText(_("Themes"))
            self["aboutActions"] = ActionMap(
                ["ColorActions", "InfoActions"], {
                    "blue": self.keyAbout, "yellow": self.keyThemes, "info": self.keyHelp}, prio=-2)

        def keyThemes(self):
            from .themesui import HeadE2Themes
            self.session.openWithCallback(self.themesClosed, HeadE2Themes)

        def themesClosed(self, changed=None):
            # The Theme item shows the themes there are now (and the one
            # chosen).
            try:
                self.createSetup()
            except Exception:
                pass

        def keyHelp(self):
            from .help import HeadE2Help
            # Opens on "Settings and appearance".
            self.session.open(HeadE2Help, 11)

        def keyAbout(self):
            from .about import HeadE2About
            self.session.open(HeadE2About)

    def closed(*args):
        try:
            from .hooks import hookManager
            from .theme import clearPixmapCache
            from .tmdb import resetCache
            clearPixmapCache()
            resetCache()
            hookManager.reinstall()
            from .skins import apply
            apply()
        except Exception:
            print_exc()
    session.openWithCallback(
        closed,
        HeadE2Setup,
        "HeadE2",
        plugin="Extensions/HeadE2",
        PluginLanguageDomain=PluginLanguageDomain)


def openHome(session, **kwargs):
    from .hooks import hookManager
    if hookManager.infobar is not None:
        hookManager.onMenu()


def openQuick(session, **kwargs):
    from .hooks import hookManager
    if hookManager.infobar is not None:
        hookManager.onQuick()


def hotkey(method):
    """Function for OpenATV's hotkeys (Tasti rapidi): runs a HeadE2 screen opener."""
    def run(session, **kwargs):
        from .hooks import hookManager
        if hookManager.infobar is None:
            return
        try:
            getattr(hookManager, method)()
        except Exception:
            print_exc()
    return run


def openWeather(session, **kwargs):
    from .weather import HeadE2Weather
    session.open(HeadE2Weather)


# Name shown in the hotkey list, HookManager method.
HOTKEYS = (
    (_("HeadE2 TV guide"), "onGuide"),
    (_("HeadE2 channels"), "onChannels"),
    (_("HeadE2 recordings"), "onRecordings"),
    (_("HeadE2 timers"), "onTimers"),
    (_("HeadE2 apps and plugins"), "onPlugins"),
    (_("HeadE2 programme details"), "onInfo"),
    (_("HeadE2 search"), "onSearch"),
    (_("HeadE2 radio"), "onRadio"),
    (_("HeadE2 help"), "onHelp"),
)


def menuEntry(menuid, **kwargs):
    if menuid == "system":
        # Product name: never translated.
        return [("HeadE2", openSettings, "headE2_setup", 99)]
    return []


def Plugins(**kwargs):
    # OpenATV / OE-Alliance: WHERE_INFOBARLOADED hands over the InfoBar.
    # OpenPLi has no such hook: WHERE_SESSIONSTART + InfoBarWatcher instead.
    whereInfoBar = getattr(PluginDescriptor, "WHERE_INFOBARLOADED", None)
    if whereInfoBar is not None:
        descriptors = [PluginDescriptor(name="HeadE2",
                                        where=whereInfoBar,
                                        fnc=infobarLoaded,
                                        needsRestart=True)]
    else:
        descriptors = [
            PluginDescriptor(
                name="HeadE2",
                where=PluginDescriptor.WHERE_SESSIONSTART,
                fnc=sessionStart,
                needsRestart=True)]
    if hasattr(PluginDescriptor, "WHERE_SKINCHANGE"):
        descriptors.append(PluginDescriptor(
            name="HeadE2",
            where=PluginDescriptor.WHERE_SKINCHANGE,
            fnc=skinChanged))
    descriptors += [
        PluginDescriptor(
            name="HeadE2",
            description=_("Smart TV interface - settings") +
            f" ({PLUGIN_VERSION})",
            where=PluginDescriptor.WHERE_PLUGINMENU,
            icon="plugin.png",
            fnc=openSettings),
        PluginDescriptor(
            name=_("HeadE2 home"),
            description=_("Open the HeadE2 home"),
            where=PluginDescriptor.WHERE_EXTENSIONSMENU,
            fnc=openHome),
        PluginDescriptor(
            name=_("HeadE2 quick settings"),
            description=_("Audio, subtitles, aspect, sleep timer"),
            where=PluginDescriptor.WHERE_EXTENSIONSMENU,
            fnc=openQuick),
        PluginDescriptor(
            name="HeadE2",
            description=_("HeadE2 settings"),
            where=PluginDescriptor.WHERE_MENU,
            fnc=menuEntry),
    ]
    # OpenATV only. OpenPLi restarts the GUI after a skin change, and the
    # skins are applied again when the plugin is imported.
    whereSkin = getattr(PluginDescriptor, "WHERE_SKINCHANGE", None)
    if whereSkin is not None:
        descriptors.append(PluginDescriptor(name="HeadE2",
                                            where=whereSkin,
                                            fnc=skinChanged))
    # OpenATV's hotkey list (Impostazioni > Tasti rapidi) already shows the home and the quick panel
    # (extensions menu entries) and the settings (plugin menu); these add the other screens.
    where = getattr(PluginDescriptor, "WHERE_BUTTONSETUP", None)
    if where is not None:
        descriptors += [PluginDescriptor(name=name,
                                         description=name,
                                         where=where,
                                         fnc=hotkey(method)) for name,
                        method in HOTKEYS]
        descriptors.append(
            PluginDescriptor(
                name=_("HeadE2 weather"),
                description=_("HeadE2 weather"),
                where=where,
                fnc=openWeather))
    return descriptors
