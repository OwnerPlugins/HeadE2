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
"""Themes to download: the list from GitHub with a preview; OK installs (or updates), GREEN
uses the theme, YELLOW removes it."""
from Components.ActionMap import ActionMap
from Components.Pixmap import Pixmap
from Components.Sources.StaticText import StaticText
from Screens.MessageBox import MessageBox
from Screens.Screen import Screen

from . import _
from . import theme as T
from . import themes
from .compat import List, fixSkin
from .log import log, print_exc
from .settings import cfg, updateThemeChoices
from .theme import FONT_REGULAR, FONT_SEMI, accent, e2, loadPixmap, registerFonts
from .ui import footer, header


def versionTuple(version):
    try:
        return tuple(int(part) for part in str(version).split("."))
    except ValueError:
        return (0,)


def buildSkin():
    T.applyTheme()
    a = e2(accent())
    return f"""
    <screen name="HeadE2Themes" position="0,0" size="1920,1080" flags="wfNoBorder" backgroundColor="{e2(T.BG)}" resolution="1920,1080" title="{_("Themes")}">{header()}
        <widget source="list" render="Listbox" position="80,236" size="1180,760" scrollbarMode="showOnDemand" scrollbarWidth="6" scrollbarForegroundColor="{a}" scrollbarBackgroundColor="{e2(T.TRACK)}" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.BG)}" foregroundColorSelected="{e2(T.TEXT)}" backgroundColorSelected="{e2(T.PANEL_SEL)}" itemCornerRadiusSelected="14" zPosition="1">
            <convert type="TemplatedMultiContent">
                {{"template": [
                    MultiContentEntryText(pos=(24, 8), size=(760, 42), font=0, flags=RT_VALIGN_CENTER, text=0),
                    MultiContentEntryText(pos=(24, 50), size=(760, 34), font=1, flags=RT_VALIGN_CENTER, text=1, color={int(T.TEXT_3[1:], 16)}),
                    MultiContentEntryText(pos=(800, 8), size=(356, 42), font=1, flags=RT_HALIGN_RIGHT | RT_VALIGN_CENTER, text=2, color={int(accent()[1:], 16)}),
                    MultiContentEntryText(pos=(800, 50), size=(356, 34), font=1, flags=RT_HALIGN_RIGHT | RT_VALIGN_CENTER, text=3, color={int(T.MUTED[1:], 16)})
                ],
                "fonts": [gFont("{FONT_SEMI}", 28), gFont("{FONT_REGULAR}", 21)],
                "itemHeight": 96}}
            </convert>
        </widget>
        <eLabel position="1332,236" size="508,760" backgroundColor="{e2(T.PANEL)}" cornerRadius="20" zPosition="0" />
        <widget name="preview" position="1348,252" size="476,268" alphaTest="blend" scale="scale" zPosition="2" />
        <widget source="description" render="Label" position="1356,540" size="460,440" font="{FONT_REGULAR};23" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{e2(T.PANEL)}" transparent="1" zPosition="1" />
        {footer([("OK", _("Install")), ("green", _("Use")), ("yellow", _("Remove")), ("EXIT", _("Back"))])}
    </screen>"""


class HeadE2Themes(Screen):
    def __init__(self, session):
        registerFonts()
        self.skin = fixSkin(buildSkin())
        Screen.__init__(self, session)
        self.setTitle(_("Themes"))
        # Themes on GitHub, with the installed ones not on the list too.
        self.entries = []
        self["list"] = List([])
        self["preview"] = Pixmap()
        self["description"] = StaticText(_("Loading the list of themes..."))
        self["actions"] = ActionMap(["OkCancelActions", "ColorActions"], {
            "ok": self.keyInstall,
            "cancel": self.close,
            "green": self.keyUse,
            "yellow": self.keyRemove,
            "red": self.close,
        }, -1)
        self["list"].onSelectionChanged.append(self.selectionChanged)
        self.onLayoutFinish.append(self.load)

    def load(self):
        self.showList([])
        themes.fetchIndex(self.showList, self.indexFailed)

    def indexFailed(self, error):
        log(f"[HeadE2] Themes: the list could not be read ({error}).")
        self.showList([])
        if not self.entries:
            self["description"].setText(
                _("The list of themes could not be read. Check the internet connection."))

    def showList(self, remote):
        installed = themes.installedThemes()
        entries = []
        seen = set()
        for entry in remote:
            entries.append(entry)
            seen.add(entry["id"])
        for themeId, info in installed.items():
            if themeId not in seen:
                entries.append({"id": themeId, "name": info.get("name"), "version": info.get(
                    "version", ""), "description": info.get("description", "")})
        self.entries = entries
        rows = []
        for entry in entries:
            info = installed.get(entry["id"])
            title = themes.localized(entry.get("name"), entry["id"])
            if info is None:
                status = _("Not installed")
            elif versionTuple(entry.get("version", "0")) > versionTuple(info.get("version", "0")):
                status = _("Update available")
            else:
                status = _("Installed")
            if cfg.theme.value == entry["id"]:
                status = _("In use")
            size = entry.get("size")
            sizeText = f"{size / 1048576:.1f} MB" if isinstance(
                size, (int, float)) and size > 0 else ""
            version = entry.get("version") or (info or {}).get("version", "")
            rows.append(
                (title, themes.localized(
                    entry.get("description"), ""), status, " · ".join(
                    part for part in (
                        f"v{version}" if version else "", sizeText) if part)))
        self["list"].setList(rows)
        if not rows:
            self["description"].setText(_("Loading the list of themes..."))
        self.selectionChanged()

    def current(self):
        index = self["list"].getIndex() if self.entries else None
        return self.entries[index] if index is not None and 0 <= index < len(
            self.entries) else None

    def selectionChanged(self):
        entry = self.current()
        if entry is None:
            self["preview"].hide()
            return
        installed = themes.installedThemes().get(entry["id"])
        text = themes.localized(entry.get("description"), "")
        if installed:
            text += "\n\n" + _("GREEN: use this theme.  YELLOW: remove it.")
        else:
            text += "\n\n" + _("OK: download and install this theme.")
        self["description"].setText(text.strip())
        self["preview"].hide()
        themeId = entry["id"]
        themes.fetchPreview(
            themeId, lambda path: self.showPreview(
                themeId, path))

    def showPreview(self, themeId, path):
        entry = self.current()
        if not path or entry is None or entry["id"] != themeId or self["preview"].instance is None:
            return
        pixmap = loadPixmap(path)
        if pixmap is not None:
            self["preview"].instance.setPixmap(pixmap)
            self["preview"].show()

    def keyInstall(self):
        entry = self.current()
        if entry is None:
            return
        self["description"].setText(_("Downloading the theme..."))
        themeId = entry["id"]

        def done(info, error=None):
            if info is None:
                log(f"[HeadE2] Themes: '{themeId}' not installed ({error}).")
                self.session.open(
                    MessageBox,
                    _("The theme could not be installed.") +
                    f"\n{error}",
                    MessageBox.TYPE_ERROR,
                    timeout=8)
                self.selectionChanged()
                return
            log(f"[HeadE2] Themes: '{themeId}' {info.get('version', '')} installed.")
            T.loadInstalledThemes()
            updateThemeChoices()
            self.session.openWithCallback(
                lambda answer: self.use(themeId) if answer else self.load(),
                MessageBox,
                _("Theme installed.  Use it now?"),
                MessageBox.TYPE_YESNO)
        themes.install(themeId, done)

    def keyUse(self):
        entry = self.current()
        if entry is None:
            return
        if entry["id"] not in themes.installedThemes():
            self.keyInstall()
            return
        self.use(entry["id"])

    def use(self, themeId):
        try:
            cfg.theme.value = themeId
            cfg.theme.save()
            from Components.config import configfile
            configfile.save()
            T.clearPixmapCache()
            from .skins import apply
            apply()  # Dialogs and system screens in the new colours.
        except Exception:
            print_exc()
        self.close(True)

    def keyRemove(self):
        entry = self.current()
        if entry is None or entry["id"] not in themes.installedThemes():
            return
        title = themes.localized(entry.get("name"), entry["id"])

        def answered(answer):
            if not answer:
                return
            themes.remove(entry["id"])
            log(f"[HeadE2] Themes: '{entry['id']}' removed.")
            T.loadInstalledThemes()
            updateThemeChoices()
            self.load()
        self.session.openWithCallback(
            answered, MessageBox, _("Remove the theme '%s'?") %
            title, MessageBox.TYPE_YESNO)


# Themes that were in the plugin up to 0.1.3: who used one gets it back by
# itself.
MOVED_THEMES = ("graphite", "purple", "red", "christmas")


def restoreMovedTheme():
    """After the update to a HeadE2 without that theme inside: downloads the theme in use
    (once the network is up), so the receiver looks as before.  Night blue meanwhile."""
    saved = getattr(cfg.theme, "saved_value", None)
    if saved not in MOVED_THEMES or saved in themes.installedThemes():
        return
    log(f"[HeadE2] Themes: '{saved}' is no longer in the plugin, downloading it.")

    def done(info, error=None):
        if info is None:
            log(f"[HeadE2] Themes: '{saved}' not downloaded ({error}); Night blue until the next start.")
            return
        try:
            T.loadInstalledThemes()
            updateThemeChoices()
            cfg.theme.value = saved
            cfg.theme.save()
            from Components.config import configfile
            configfile.save()
            T.clearPixmapCache()
            from .skins import apply
            apply()
            log(f"[HeadE2] Themes: '{saved}' downloaded and in use again.")
        except Exception:
            print_exc()
    themes.install(saved, done)
