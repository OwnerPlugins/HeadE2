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
"""Themes to download: they are not in the plugin, so it stays light.

On GitHub (folder themes/ of the HeadE2 repository):
  index.json        list of the themes: [{"id", "name": {"en", "it"...}, "version",
                    "size" (bytes), "description": {...}}]
  <id>.tar.gz       the theme: theme.json and its images
  <id>.png          preview shown before installing

A theme folder has theme.json:
  {"id": "halloween", "version": "1.0", "name": {"en": "Halloween"},
   "palette": {"BG", "TOP", "PANEL", "PANEL_SEL", "TRACK", "TEXT", "TEXT_2", "TEXT_3", "MUTED"},
   "decorations": [{"file": "pumpkin.png", "position": [x, y], "size": [w, h]}],
   "blink": {"frames": ["candle_0.png", "candle_1.png"], "position": [x, y], "size": [w, h],
             "interval": 500}}
and the images that contain the background colour, named like the built-in ones without the
theme suffix: fade_left.png, fade_top.png, fade_bottom.png, card_live.png, card_menu.png,
tile_<family>.png.  A missing image falls back to the Night blue one.

Installed themes live in THEMES_DIR, outside the plugin: they stay when HeadE2 is updated.
This module reads files only; it does not import the settings (settings.py imports it).
"""
from json import load, loads
from os import makedirs, remove as removeFile
from os.path import basename, isdir, isfile, join, normpath
from shutil import rmtree

GITHUB_REPO = "OwnerPlugins/HeadE2"
RAW = "https://raw.githubusercontent.com/" + GITHUB_REPO + "/main/themes/"
INDEX_URL = RAW + "index.json"
THEMES_DIR = "/usr/share/enigma2/HeadE2/themes"
TIMEOUT = 20
MAX_SIZE = 20 * 1024 * 1024  # A theme pack is about 1 MB.
PALETTE_KEYS = ("BG", "TOP", "PANEL", "PANEL_SEL", "TRACK")
TEXT_KEYS = ("TEXT", "TEXT_2", "TEXT_3", "MUTED")


def validId(themeId):
    return isinstance(themeId, str) and themeId.isidentifier(
    ) and themeId.islower() and len(themeId) <= 32


def validColour(value):
    return isinstance(value, str) and len(value) == 7 and value[0] == "#" and all(
        c in "0123456789abcdefABCDEF" for c in value[1:])


def readTheme(folder):
    """theme.json of an installed theme, checked; None when it is not usable."""
    try:
        with open(join(folder, "theme.json"), encoding="utf-8") as fd:
            info = load(fd)
        palette = info.get("palette", {})
        if not validId(
            info.get("id")) or not all(
            validColour(
                palette.get(key)) for key in PALETTE_KEYS):
            return None
        info["palette"] = {
            key: palette[key] for key in PALETTE_KEYS +
            TEXT_KEYS if validColour(
                palette.get(key))}
        info["path"] = folder
        return info
    except Exception:
        return None


def installedThemes():
    """id -> theme.json (with "path") of the themes installed in THEMES_DIR."""
    themes = {}
    try:
        from os import listdir
        for name in sorted(listdir(THEMES_DIR)):
            folder = join(THEMES_DIR, name)
            if isdir(folder):
                info = readTheme(folder)
                if info is not None and info["id"] == name:
                    themes[name] = info
    except Exception:
        pass
    return themes


def localized(value, fallback=""):
    """A text of theme.json / index.json: a string, or {"en": ..., "it": ...} by language."""
    if isinstance(value, str):
        return value
    if not isinstance(value, dict):
        return fallback
    try:
        from Components.Language import language
        code = language.getLanguage()[:2]
    except Exception:
        code = "en"
    return value.get(code) or value.get(
        "en") or next(iter(value.values()), fallback)


def themeTitle(info):
    return localized(info.get("name"), info.get("id", ""))


def _get(url, limit=MAX_SIZE):
    from urllib.request import Request, urlopen
    request = Request(url, headers={"User-Agent": "HeadE2"})
    with urlopen(request, timeout=TIMEOUT) as response:
        data = response.read(limit + 1)
    if len(data) > limit:
        raise ValueError("file too big")
    return data


def fetchIndex(callback, errback):
    """The list of the themes on GitHub, in a thread: callback(list) or errback(text)."""
    from twisted.internet import threads

    def read():
        entries = loads(_get(INDEX_URL, 512 * 1024).decode("utf-8"))
        return [
            entry for entry in entries if isinstance(
                entry, dict) and validId(
                entry.get("id"))]
    threads.deferToThread(read).addCallbacks(
        callback, lambda failure: errback(
            failure.getErrorMessage()))


def fetchPreview(themeId, callback):
    """The preview image of a theme in /tmp, in a thread: callback(path or None)."""
    from twisted.internet import threads

    def read():
        path = f"/tmp/HeadE2_theme_{themeId}.png"
        if not isfile(path):
            data = _get(f"{RAW}{themeId}.png", 2 * 1024 * 1024)
            with open(path, "wb") as fd:
                fd.write(data)
        return path
    threads.deferToThread(read).addCallbacks(
        callback, lambda failure: callback(None))


def _extract(themeId, data):
    """Unpacks a theme into THEMES_DIR/<id>: only plain files (png, json) inside the theme's
    own folder are taken, nothing else of the archive."""
    import tarfile
    from io import BytesIO
    target = join(THEMES_DIR, themeId)
    work = target + ".new"
    if isdir(work):
        rmtree(work)
    makedirs(work)
    count = 0
    with tarfile.open(fileobj=BytesIO(data), mode="r:gz") as archive:
        for member in archive.getmembers():
            name = basename(normpath(member.name))
            if not member.isfile() or not name or name.startswith(
                    ".") or not name.endswith((".png", ".json")):
                continue
            source = archive.extractfile(member)
            if source is None:
                continue
            with open(join(work, name), "wb") as fd:
                fd.write(source.read())
            count += 1
    info = readTheme(work)
    if info is None or info["id"] != themeId or count < 2:
        rmtree(work, ignore_errors=True)
        raise ValueError("not a HeadE2 theme")
    if isdir(target):
        rmtree(target)
    from os import rename
    rename(work, target)
    return info


def install(themeId, callback):
    """Downloads and installs a theme, in a thread: callback(info) or callback(None, error)."""
    from twisted.internet import threads
    if not validId(themeId):
        callback(None, "invalid theme")
        return

    def run():
        makedirs(THEMES_DIR, exist_ok=True)
        return _extract(themeId, _get(f"{RAW}{themeId}.tar.gz"))
    threads.deferToThread(run).addCallbacks(
        callback, lambda failure: callback(
            None, failure.getErrorMessage()))


def remove(themeId):
    """Removes an installed theme; True when it was there."""
    folder = join(THEMES_DIR, themeId)
    if not validId(themeId) or not isdir(folder):
        return False
    rmtree(folder, ignore_errors=True)
    preview = f"/tmp/HeadE2_theme_{themeId}.png"
    if isfile(preview):
        removeFile(preview)
    return True
