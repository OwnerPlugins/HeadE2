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
"""Recordings (movie folder) as cards, with resume progress and a detail panel with poster."""
from os.path import basename, dirname, normpath
from time import localtime, strftime
from .log import print_exc

from enigma import ePicLoad, eServiceCenter, eServiceReference, eTimer, iServiceInformation

from .compat import ActionMap
from Components.config import config
from Components.Label import Label
from Components.Pixmap import Pixmap
from Components.ProgressBar import ProgressBar
from .compat import List
from Components.Sources.StaticText import StaticText
from Screens.Screen import Screen
from Tools.LoadPixmap import LoadPixmap

from .compat import fixSkin
from . import _, tmdb
from . import theme as T
from .home import resolutionName
from .settings import cfg
from .ui import footer, header
from .theme import FONT_BOLD, FONT_REGULAR, FONT_SEMI, accent, accentImagePath, e2, iconPath, loadPixmap, progressPixmap, registerFonts, themedImagePath

try:
    from enigma import eServiceReferenceFS
    DIRECTORY_TYPE = eServiceReferenceFS.directory
except (ImportError, AttributeError):
    DIRECTORY_TYPE = 1  # eServiceReferenceFS.directory

NO_BAR = None  # No progress image on the card.
TRANSPARENT = 0xFF000000
UP, FOLDER, MOVIE = 0, 1, 2


def startFolder():
    """Last folder of the movie list if it still exists, else the image's recording
    location (OpenPLi: the largest mounted disk, e.g. /media/usb), else /media/."""
    from os.path import isdir
    last = config.movielist.last_videodir.value
    if last and isdir(last):
        return last
    try:
        from Tools.Directories import defaultRecordingLocation
        path = defaultRecordingLocation(config.usage.default_path.value)
        if path and isdir(path):
            return path
    except Exception:
        print_exc()
    return "/media/"


def directoryRef(path):
    path = path if path.endswith("/") else path + "/"
    try:
        ref = eServiceReference(
            eServiceReference.idFile,
            eServiceReference.flagDirectory,
            DIRECTORY_TYPE)
    except TypeError:
        # OpenPLi exports only the string constructors: same reference as its
        # MovieSelection.
        return eServiceReference(
            "2:0:1:0:0:0:0:0:0:0:" +
            path.replace(
                ":",
                "%3a"))
    ref.setPath(path)
    return ref


def resumePercent(refString, length):
    try:
        from .compat import resumePoints
        entry = resumePoints().get(refString)
        if entry and entry[1]:
            total = entry[2] or (length * 90000 if length else 0)
            if total:
                return max(1, min(100, int(entry[1] * 100 / total)))
    except Exception:
        pass
    return None


def listFolder(path):
    """(kind, eServiceReference, name, begin, length seconds, description) of a movie folder."""
    entries = []
    serviceHandler = eServiceCenter.getInstance()
    contents = serviceHandler.list(directoryRef(path))
    if contents is None:
        return entries
    while True:
        ref = contents.getNext()
        if not ref.valid():
            break
        info = serviceHandler.info(ref)
        refPath = ref.getPath()
        if ref.flags & eServiceReference.mustDescent:
            name = basename(normpath(refPath)) or refPath
            if name.startswith(".") or name in (
                "Network Trash Folder",
                    "Temporary Items") or name.endswith(".AppleDouble"):
                continue
            entries.append((FOLDER, ref, name, 0, 0, ""))
            continue
        if refPath.endswith((".jpg", ".png", ".txt", ".srt")):
            continue
        name = info.getName(ref) if info else basename(refPath)
        if name.startswith("._"):
            continue
        begin = info.getInfo(
            ref, iServiceInformation.sTimeCreate) if info else 0
        length = info.getLength(ref) if info else 0
        description = info.getInfoString(
            ref, iServiceInformation.sDescription) if info else ""
        entries.append(
            (MOVIE, ref, name, begin if isinstance(
                begin, int) and begin > 0 else 0, length if isinstance(
                length, int) and length > 0 else 0, description or ""))
    return entries


def buildSkin():
    T.applyTheme()
    a = e2(accent())
    keys = footer([("OK", _("watch / open")), ("EXIT", _("folder up")), ("yellow",
                  _("sort")), ("blue", _("classic list (delete, move)")), ("MENU", _("close"))])
    ring = accentImagePath(f"ring_menu_{resolutionName()}")
    return f"""
    <screen name="HeadE2Recordings" position="0,0" size="1920,1080" flags="wfNoBorder" backgroundColor="{e2(T.BG)}" resolution="1920,1080">
        {header()}
        <widget name="position" position="1224,244" size="600,32" font="{FONT_REGULAR};21" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{e2(T.BG)}" transparent="1" horizontalAlignment="right" noWrap="1" zPosition="1" />
        <widget name="current" position="96,182" size="1100,56" font="{FONT_BOLD};44" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="1" />
        <widget source="description" render="Label" position="96,238" size="1100,40" font="{FONT_REGULAR};24" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="1" />
        <widget source="list" render="Listbox" position="80,292" size="1362,744" listOrientation="grid" itemWidth="336" itemHeight="248" backgroundColor="{e2(T.BG)}" backgroundColorSelected="{e2(T.BG)}" selectionPixmap="{ring}" scrollbarMode="showOnDemand" scrollbarWidth="6" scrollbarForegroundColor="{a}" scrollbarBackgroundColor="{e2(T.TRACK)}" scrollbarOffset="4" zPosition="1">
            <template name="Default" fonts="{FONT_SEMI};23,{FONT_REGULAR};19" itemWidth="336" itemHeight="248">
                <mode name="default">
                    <pixmap index="Background" position="8,8" size="320,232" alpha="blend" scale="scale" />
                    <pixmap index="Icon" position="36,30" size="68,68" alpha="blend" scale="scale" />
                    <pixmap index="Poster" position="36,20" size="60,88" scale="scale" />
                    <text index="Name" position="36,112" size="268,62" font="0" verticalAlignment="top" wrap="on" foregroundColor="{e2(T.TEXT)}" foregroundColorSelected="{e2(T.TEXT)}" />
                    <text index="Info" position="36,180" size="268,30" font="1" verticalAlignment="center" wrap="ellipsis" foregroundColor="{e2(T.TEXT_3)}" foregroundColorSelected="{e2(T.TEXT_2)}" />
                    <rectangle index="Track" position="36,220" size="264,6" backgroundColor="+Track" backgroundColorSelected="+Track" cornerRadius="3" />
                    <pixmap index="Progress" position="36,220" size="264,6" alpha="blend" scale="scale" />
                </mode>
            </template>
        </widget>
        <eLabel position="1460,296" size="376,728" backgroundColor="{e2(T.PANEL)}" cornerRadius="22" zPosition="0" />
        <widget name="panelIcon" position="1588,380" size="120,120" alphaTest="blend" scale="centerScaled" zPosition="1" />
        <widget name="poster" position="1548,318" size="200,300" zPosition="1" />
        <widget name="panelTitle" position="1484,636" size="328,72" font="{FONT_SEMI};26" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.PANEL)}" transparent="1" zPosition="1" />
        <widget name="panelTime" position="1484,712" size="328,30" font="{FONT_REGULAR};20" foregroundColor="{a}" backgroundColor="{e2(T.PANEL)}" transparent="1" noWrap="1" zPosition="1" />
        <widget name="panelProgress" position="1484,750" size="328,6" foregroundColor="{a}" backgroundColor="{e2(T.TRACK)}" borderWidth="0" cornerRadius="3" zPosition="1" />
        <widget name="panelDescription" position="1484,770" size="328,236" font="{FONT_REGULAR};19" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{e2(T.PANEL)}" transparent="1" zPosition="1" />
        {keys}
    </screen>"""


class HeadE2Recordings(Screen):
    def __init__(self, session, infobar):
        registerFonts()
        self.skin = fixSkin(buildSkin())
        Screen.__init__(self, session)
        self.skinName = "HeadE2Recordings"
        self.infobar = infobar
        path = startFolder()
        self.path = path if path.endswith("/") else path + "/"
        self.sortByName = False
        self.entries = []
        self.closing = False
        self.cardBackground = loadPixmap(themedImagePath("card_menu"))
        self.folderImage = loadPixmap(iconPath("bouquet", "chips"))
        self.movieImage = loadPixmap(iconPath("movies", "chips"))
        self.upImage = loadPixmap(iconPath("up", "chips"))
        self.track = int(e2(T.TRACK)[1:], 16)
        self["current"] = Label("")
        self["position"] = Label("")
        self["description"] = StaticText("")
        self["poster"] = Pixmap()
        self["panelIcon"] = Pixmap()
        self["panelTitle"] = Label("")
        self["panelTime"] = Label("")
        self["panelDescription"] = Label("")
        self["panelProgress"] = ProgressBar()
        self["list"] = List(
            [],
            indexNames={
                "Background": 0,
                "Icon": 1,
                "Name": 2,
                "Info": 3,
                "Progress": 4,
                "Track": 5,
                "Poster": 6})
        self.rows = []
        self.thumbsAsked = set()
        self["list"].onSelectionChanged.append(self.selectionChanged)
        self.posterLoad = ePicLoad()
        self.posterLoad.PictureData.get().append(self.posterDecoded)
        self.posterTimer = eTimer()
        self.posterTimer.callback.append(self.requestPoster)
        self.posterTitle = ""
        self["actions"] = ActionMap(["OkCancelActions",
                                     "DirectionActions",
                                     "ColorActions",
                                     "MenuActions"],
                                    {"ok": self.keyOk,
                                     "cancel": self.keyBack,
                                     "menu": self.close,
                                     "up": lambda: self["list"].goLineUp(),
                                     "down": lambda: self["list"].goLineDown(),
                                     "left": lambda: self["list"].goLeft(),
                                     "right": lambda: self["list"].goRight(),
                                     "chplus": lambda: self["list"].goPageUp(),
                                     "chminus": lambda: self["list"].goPageDown(),
                                     "yellow": self.keySort,
                                     "blue": self.keyClassic,
                                     },
                                    prio=-1)
        self.onLayoutFinish.append(self.layoutFinished)
        self.onClose.append(self.cleanup)

    def cleanup(self):
        self.closing = True
        self.posterTimer.stop()

    def layoutFinished(self):
        self["list"].enableAutoNavigation(False)
        self["poster"].hide()
        self.load()

    def load(self, select=None):
        try:
            entries = listFolder(self.path)
        except Exception:
            print_exc()
            entries = []
        folders = sorted([e for e in entries if e[0] == FOLDER],
                         key=lambda e: e[2].lower())
        movies = [e for e in entries if e[0] == MOVIE]
        movies.sort(
            key=(
                lambda e: e[2].lower()) if self.sortByName else (
                lambda e: -
                e[3]))
        self.entries = folders + movies
        if normpath(self.path) not in ("/", "/media"):
            self.entries.insert(0, (UP, None, "..", 0, 0, ""))
        rows = []
        index = 0
        for i, (kind, ref, name, begin, length,
                _description) in enumerate(self.entries):
            if kind == UP:
                rows.append(
                    (self.cardBackground,
                     self.upImage,
                     _("Back"),
                        dirname(
                         normpath(
                             self.path)),
                        NO_BAR,
                        TRANSPARENT,
                        None))
            elif kind == FOLDER:
                rows.append(
                    (self.cardBackground,
                     self.folderImage,
                     name,
                     _("Folder"),
                        NO_BAR,
                        TRANSPARENT,
                        None))
            else:
                info = strftime(
                    "%d/%m/%Y %H:%M",
                    localtime(begin)) if begin else ""
                if length:
                    info += f"  ·  {length // 60} min"
                percent = resumePercent(ref.toString(), length)
                rows.append(
                    (self.cardBackground,
                     self.movieImage,
                     name,
                     info,
                     progressPixmap(percent) if percent is not None else NO_BAR,
                     self.track if percent is not None else TRANSPARENT,
                     None))
            if select and ref is not None and ref.getPath() == select:
                index = i
        if not select and self.entries and self.entries[0][0] == UP and len(
                self.entries) > 1:
            index = 1  # Start on the first recording, not on "back".
        self.rows = rows
        self.thumbsAsked = set()
        self["list"].setList(rows)
        if rows:
            self["list"].setIndex(index)
        self.setTitle(_("Recordings") + "  ›  " +
                      (basename(normpath(self.path)) or self.path))
        self.selectionChanged()

    def selectionChanged(self):
        index = self["list"].getIndex() if self.entries else -1
        if not 0 <= index < len(self.entries):
            self["current"].setText(_("No recordings"))
            self["description"].setText(self.path)
            self["position"].setText("")
            self.showPanel(self.folderImage, "", "", -1, "", "")
            return
        kind, ref, name, begin, length, description = self.entries[index]
        self["position"].setText(f"{index + 1} / {len(self.entries)}")
        self.askThumbs(index)
        self["current"].setText(name if kind != UP else _("Back"))
        if kind == MOVIE:
            self["description"].setText(
                strftime(
                    "%A %d %B %Y, %H:%M",
                    localtime(begin)) if begin else "")
            percent = resumePercent(ref.toString(), length)
            timeText = f"{length // 60} min" if length else ""
            if percent is not None:
                timeText += "  ·  " + _("watched %d%%") % percent
            extended = ""
            try:
                event = eServiceCenter.getInstance().info(ref).getEvent(ref)
                extended = event.getExtendedDescription() if event else ""
            except Exception:
                pass
            text = "\n".join(part for part in (description, extended) if part)
            self.showPanel(
                self.movieImage,
                name,
                timeText,
                percent if percent is not None else -
                1,
                text,
                name)
        else:
            self["description"].setText(
                self.path if kind == UP else _("Folder"))
            self.showPanel(self.upImage if kind == UP else self.folderImage,
                           name if kind == FOLDER else _("Back"), "", -1, "", "")

    # Posters on the cards (small TMDB posters, asked for the cards near the focus).
    #
    def askThumbs(self, index):
        if not cfg.recordingPosters.value or not tmdb.enabled():
            return
        for i in range(max(0, index - 6), min(len(self.entries), index + 13)):
            if i in self.thumbsAsked or self.entries[i][0] != MOVIE:
                continue
            self.thumbsAsked.add(i)
            name = self.entries[i][2]
            tmdb.requestInfo(
                name,
                lambda info,
                i=i,
                name=name: self.thumbReady(
                    i,
                    name,
                    info),
                thumb=True)

    def thumbReady(self, index, name, info):
        if getattr(self, "closing", True) or not info or not info.get(
                "thumb") or index >= len(self.entries) or self.entries[index][2] != name:
            return  # Closed, nothing found, or another folder is shown now.
        picture = LoadPixmap(info["thumb"])
        if picture is None:
            return
        row = list(self.rows[index])
        row[1] = None  # The poster takes the place of the film icon.
        row[6] = picture
        self.rows[index] = tuple(row)
        self["list"].updateEntry(index, self.rows[index])

    # Detail panel.
    #
    def showPanel(
            self,
            icon,
            title,
            timeText,
            progress,
            description,
            posterTitle):
        self["panelTitle"].setText(title)
        self["panelTime"].setText(timeText)
        self["panelDescription"].setText(description)
        if progress >= 0:
            self["panelProgress"].setValue(progress)
            self["panelProgress"].show()
        else:
            self["panelProgress"].hide()
        if icon is not None:
            self["panelIcon"].instance.setPixmap(icon)
            self["panelIcon"].show()
        self["poster"].hide()
        self.posterTitle = posterTitle
        self.posterTimer.stop()
        if posterTitle and tmdb.enabled():
            self.posterTimer.start(450, True)

    def requestPoster(self):
        title = self.posterTitle
        tmdb.requestArt(
            title,
            lambda poster,
            backdrop,
            vote: self.posterReady(
                title,
                poster))

    def posterReady(self, title, posterFile):
        if getattr(
            self,
            "closing",
                True) or title != self.posterTitle or not posterFile:
            return
        try:
            size = self["poster"].instance.size()
            self.posterLoad.setPara(
                (size.width(), size.height(), 1, 1, False, 1, e2(T.PANEL)))
            self.posterLoad.startDecode(posterFile)
        except Exception:
            print_exc()

    def posterDecoded(self, picInfo=None):
        if getattr(self, "closing", True):
            return
        pointer = self.posterLoad.getData()
        if pointer is not None:
            self["panelIcon"].hide()
            self["poster"].instance.setPixmap(pointer)
            self["poster"].show()

    # Keys.
    #
    def keyOk(self):
        index = self["list"].getIndex() if self.entries else -1
        if not 0 <= index < len(self.entries):
            return
        kind, ref, name, begin, length, description = self.entries[index]
        if kind == UP:
            self.keyBack()
        elif kind == FOLDER:
            self.path = ref.getPath() if ref.getPath().endswith("/") else ref.getPath() + "/"
            self.load()
        else:
            self.play(ref)

    def keyBack(self):
        if normpath(self.path) in ("/", "/media"):
            self.close()
            return
        left = self.path
        self.path = dirname(normpath(self.path)) + "/"
        self.load(select=left)

    def keySort(self):
        self.sortByName = not self.sortByName
        self.load()

    def keyClassic(self):
        self.close("classicMovies")

    def play(self, ref):
        """The opener starts the player once this screen has closed (see actions.runResult)."""
        try:
            config.movielist.last_videodir.value = self.path
            config.movielist.last_videodir.save()
        except Exception:
            print_exc()
        self.close(("play", ref))
