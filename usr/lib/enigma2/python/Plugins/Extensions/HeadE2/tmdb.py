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
"""TMDB lookups: poster, backdrop and details (year, vote, genres, cast) for a title.

Uses a TMDB API key (v3): the one in the settings, a key file or a shared fallback key.
Network work runs in worker threads; results come back on the enigma2 main loop through
Twisted.  Images and answers are cached on the hard disk or USB (or in /tmp), so a title
is fetched only once; the cache is trimmed to the size chosen in the settings.
"""
from hashlib import md5
from json import dump, load, loads
from os import listdir, makedirs, remove, stat, utime
from os.path import getsize, isfile, ismount, join
from re import IGNORECASE, sub
from time import time
from .log import log, print_exc
from urllib.parse import quote
from urllib.request import Request, urlopen

from twisted.internet import threads

from . import _
from .settings import cfg, debug

TMP_DIR = "/tmp/HeadE2"
MOUNTS = (
    "/media/hdd",
    "/media/usb",
    "/media/mmc",
    "/media/usb1",
    "/media/usb2")
SEARCH = "https://api.themoviedb.org/3/search/multi?api_key=%s&language=%s&query=%s&include_adult=false"
DETAILS = "https://api.themoviedb.org/3/%s/%s?api_key=%s&language=%s&append_to_response=credits"
IMAGE = "https://image.tmdb.org/t/p/%s%s"
TIMEOUT = 8
KEY_FILES = ("/etc/enigma2/HeadE2/tmdb.key", "/etc/enigma2/headE2_tmdb.key")
# Shared key, used when the user has none of his own.
FALLBACK_KEY = "5f131735e0f3315715b3fdfb81f8ef5e"

# Clean title -> info dict (see _lookup) or None when TMDB has nothing.
_memory = {}
_pending = {}  # Clean title -> callbacks waiting for the same lookup.
_cacheDir = None
_lastTrim = 0


def cleanTitle(title):
    """Remove the decorations EPG providers add to titles."""
    title = sub(r"\s*[\(\[].*?[\)\]]", "", title or "")  # (2024), [HD] ...
    title = sub(
        r"\s*-\s*(1a|prima)\s*(tv|visione)\b.*$",
        "",
        title,
        flags=IGNORECASE)
    title = sub(
        r"\s*(st\.?|stagione|ep\.?|episodio|season|episode)\s*\d+.*$",
        "",
        title,
        flags=IGNORECASE)
    title = sub(r"[:|].*$", "", title) if len(title) > 40 else title
    return title.strip(" .-")


def apiKey():
    """The key typed in the settings, or the first line of a key file (easier than typing it with the remote)."""
    key = cfg.tmdbApiKey.value.strip()
    if key:
        return key
    for fileName in KEY_FILES:
        try:
            with open(fileName) as fd:
                key = fd.readline().strip()
            if key:
                return key
        except OSError:
            pass
    return FALLBACK_KEY


def enabled():
    return cfg.tmdbEnabled.value and len(apiKey()) >= 16


# Cache.
#
def cacheDir():
    """HeadE2/tmdb on the first mounted, writable hard disk / USB, else /tmp/HeadE2."""
    global _cacheDir
    if _cacheDir is None:
        _cacheDir = TMP_DIR
        if cfg.tmdbCache.value == "auto":
            for mount in MOUNTS:
                folder = join(mount, "HeadE2", "tmdb")
                try:
                    if ismount(mount):
                        makedirs(folder, exist_ok=True)
                        test = join(folder, ".write")
                        with open(test, "w") as fd:
                            fd.write("1")
                        remove(test)
                        _cacheDir = folder
                        break
                except OSError:
                    continue
        makedirs(_cacheDir, exist_ok=True)
        debug(f"TMDB cache: {_cacheDir}")
    return _cacheDir


def resetCache():
    """The cache settings changed: choose the folder again."""
    global _cacheDir
    _cacheDir = None


def trimCache():
    """Deletes the files not used for the longest time until the cache fits its size.  Worker thread."""
    folder = cacheDir()
    limit = int(cfg.tmdbCacheSize.value) * 1024 * 1024
    files = []
    total = 0
    for name in listdir(folder):
        path = join(folder, name)
        try:
            info = stat(path)
        except OSError:
            continue
        files.append((info.st_mtime, info.st_size, path))
        total += info.st_size
    files.sort()
    removed = 0
    while total > limit and files:
        _mtime, size, path = files.pop(0)
        try:
            remove(path)
            total -= size
            removed += 1
        except OSError:
            pass
    if removed:
        debug(f"TMDB cache trimmed: {removed} files removed.")


def _touch(path):
    """Marks a cached file as used (the trim keeps recently used files)."""
    try:
        utime(path, None)
    except OSError:
        pass


def _maybeTrim():
    global _lastTrim
    if time() - _lastTrim > 600:
        _lastTrim = time()
        threads.deferToThread(trimCache).addErrback(lambda failure: None)


# Network (worker threads).
#
def _fetch(url):
    request = Request(
        url,
        headers={
            "User-Agent": "HeadE2/Enigma2",
            "Accept": "application/json"})
    with urlopen(request, timeout=TIMEOUT) as response:
        return response.read()


def _download(path, size, target):
    if isfile(target) and getsize(target) > 0:
        _touch(target)
        return target
    data = _fetch(IMAGE % (size, path))
    with open(target, "wb") as fd:
        fd.write(data)
    return target


def _readJson(path):
    try:
        with open(path, encoding="utf-8") as fd:
            _touch(path)
            return load(fd)
    except (OSError, ValueError):
        return None


def _writeJson(path, data):
    try:
        with open(path, "w", encoding="utf-8") as fd:
            dump(data, fd, ensure_ascii=False)
    except OSError:
        pass


def _details(kind, tmdbId, key, language):
    data = loads(
        _fetch(
            DETAILS %
            (kind,
             tmdbId,
             key,
             language)).decode(
            "utf-8",
            "ignore"))
    date = data.get("release_date") or data.get("first_air_date") or ""
    cast = [
        person.get("name") for person in (
            data.get("credits") or {}).get(
            "cast", [])[
                :6] if person.get("name")]
    directors = [person.get("name") for person in (data.get("credits") or {}).get(
        "crew", []) if person.get("job") == "Director"][:2]
    creators = [person.get("name")
                for person in data.get("created_by", [])][:2]
    runtime = data.get("runtime") or (data.get("episode_run_time") or [0])[0]
    return {
        "year": date[:4],
        "genres": [genre.get("name") for genre in data.get("genres", []) if genre.get("name")][:3],
        "cast": cast,
        "directors": directors or creators,
        "runtime": runtime or 0,
        "seasons": data.get("number_of_seasons") or 0,
        "originalTitle": data.get("original_title") or data.get("original_name") or "",
        "overview": data.get("overview") or "",
        "tagline": data.get("tagline") or "",
    }


def _lookup(title, key, language, withDetails, withThumb=False):
    """Search, images and (optionally) details for a title.  Worker thread."""
    folder = cacheDir()
    name = md5(f"{language}:{title}".encode("utf-8")).hexdigest()
    infoFile = join(folder, f"{name}.json")
    info = _readJson(infoFile)
    if info is None:
        data = loads(
            _fetch(
                SEARCH %
                (key,
                 language,
                 quote(title))).decode(
                "utf-8",
                "ignore"))
        results = [
            x for x in data.get(
                "results",
                []) if x.get("media_type") in (
                "movie",
                "tv") and (
                x.get("poster_path") or x.get("backdrop_path"))]
        if not results:
            info = {"found": False}
        else:
            best = results[0]
            info = {
                "found": True,
                "id": best.get("id"),
                "kind": best.get("media_type"),
                "posterPath": best.get("poster_path"),
                "backdropPath": best.get("backdrop_path"),
                "vote": best.get("vote_average") or 0,
                "title": best.get("title") or best.get("name") or title,
            }
        _writeJson(infoFile, info)
    if not info.get("found"):
        return None
    if withDetails and "details" not in info and info.get("id"):
        try:
            info["details"] = _details(info["kind"], info["id"], key, language)
            _writeJson(infoFile, info)
        except Exception as err:
            log(f"[HeadE2] TMDB details for '{title}' failed: {err}")
    result = dict(info)
    result["poster"] = _download(info["posterPath"], "w500", join(
        folder, f"{name}_p.jpg")) if info.get("posterPath") else None
    result["backdrop"] = _download(info["backdropPath"], "w1280", join(
        folder, f"{name}_b.jpg")) if info.get("backdropPath") else None
    if withThumb and info.get("posterPath"):
        # Small poster for cards.
        result["thumb"] = _download(
            info["posterPath"], "w154", join(
                folder, f"{name}_t.jpg"))
    return result


# Main loop API.
#
def tmdbLanguage():
    """TMDB language: the one chosen, or the receiver's ('auto'), e.g. 'tr_TR' -> 'tr-TR'."""
    value = cfg.tmdbLanguage.value
    if value != "auto":
        return value
    try:
        from Components.Language import language
        code = language.getLanguage()  # 'tr_TR'
    except Exception:
        code = ""
    code = (code or "en_US").replace("_", "-")
    from .settings import TMDB_LANGUAGES
    codes = [choice for choice, name in TMDB_LANGUAGES]
    if code in codes:
        return code
    # Same language, other country (e.g. 'de-LU' -> 'de-DE'), else the bare
    # language.
    return next((choice for choice in codes if choice.split(
        "-")[0] == code.split("-")[0]), code.split("-")[0] or "en-US")


def requestInfo(title, callback, details=False, thumb=False):
    """callback(info dict or None) on the main loop.  info: poster, backdrop (files or None),
    vote, title, kind and, with details=True, info["details"] (year, genres, cast, directors,
    runtime, seasons, originalTitle, overview, tagline)."""
    title = cleanTitle(title)
    if not title or not enabled():
        callback(None)
        return
    known = _memory.get(title, False)
    if known is not False and (
        known is None or (
            (not details or "details" in known) and (
            not thumb or "thumb" in known))):
        callback(known)
        return
    key = (title, details, thumb)
    waiting = _pending.get(key)
    if waiting is not None:
        waiting.append(callback)  # Same lookup already running: answer both.
        return
    _pending[key] = [callback]

    def finish(result):
        if result is not None and isinstance(_memory.get(title), dict):
            # Keep what an earlier lookup found (details, thumb).
            result = {**_memory[title], **result}
        _memory[title] = result
        debug(f"TMDB '{title}' -> {bool(result)}")
        for function in _pending.pop(key, []):
            try:
                function(result)
            except Exception:
                print_exc()
        _maybeTrim()

    def failed(failure):
        log(
            f"[HeadE2] TMDB lookup for '{title}' failed: {failure.getErrorMessage()}")
        for function in _pending.pop(key, []):
            try:
                function(None)
            except Exception:
                print_exc()

    try:
        threads.deferToThread(
            _lookup,
            title,
            apiKey(),
            tmdbLanguage(),
            details,
            thumb).addCallbacks(
            finish,
            failed)
    except Exception:
        print_exc()
        _pending.pop(key, None)
        callback(None)


def factsText(info, eventTitle=""):
    """'2018   ·   Comedy, Drama   ·   ★ 6.8   ·   97 min   ·   Original title' from requestInfo()."""
    if not info:
        return ""
    details = info.get("details") or {}
    facts = []
    if details.get("year"):
        facts.append(details["year"])
    if details.get("genres"):
        facts.append(", ".join(details["genres"]))
    if info.get("vote"):
        facts.append("\u2605 %.1f" % info["vote"])
    if details.get("seasons"):
        facts.append(
            _("%d seasons") %
            details["seasons"] if details["seasons"] > 1 else _("1 season"))
    elif details.get("runtime"):
        facts.append(_("%d min") % details["runtime"])
    if details.get("originalTitle") and details["originalTitle"].lower() != (
            eventTitle or "").lower():
        facts.append(details["originalTitle"])
    return "   \u00b7   ".join(facts)


def creditsText(info):
    """'Directed by: A, B' and 'Cast: C, D, E' on two lines."""
    details = (info or {}).get("details") or {}
    lines = []
    if details.get("directors"):
        lines.append(f"{_('Directed by')}: {', '.join(details['directors'])}")
    if details.get("cast"):
        lines.append(f"{_('Cast')}: {', '.join(details['cast'][:5])}")
    return "\n".join(lines)


def requestArt(title, callback):
    """callback(posterFile or None, backdropFile or None, vote) on the main loop."""
    requestInfo(
        title,
        lambda info: callback(
            info.get("poster"),
            info.get("backdrop"),
            info.get(
                "vote",
                0)) if info else callback(
            None,
            None,
            0))
