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
"""Data for the HeadE2 InfoBar: a converter and a renderer for the InfoBar skin.

The skin engine imports converters and renderers by name from Components.Converter and
Components.Renderer.  register() publishes this module there as "HeadE2Info" (converter) and
"HeadE2Poster" (renderer), so the HeadE2 InfoBar skin can use them without files outside the
plugin.  The data is the same the web interface publishes (api/about, api/tunersignal,
api/getaudiotracks), read directly from the playing service and the tuner.

HeadE2Info tokens (source: session.CurrentService):
- Video: "1920×1080i · 25 fps · 16:9 · AVC · HDR10"
- Quality: "UHD", "FHD", "HD" or "SD"
- Audio: "AC3 · Italian · 3 tracks · SUB · TXT"
- Tuner: "Tuner B · DVB-S2 · 13.0°E · 11766 H · 27500"
- Crypt: "Free to air" or "Encrypted · Nagra · 1810"
- Signal: "SNR 78% · 12.4 dB · AGC 90%";  SignalValue: SNR 0..100 for a Progress renderer
- Temperature: "14°";  WeatherDetail: "Partly cloudy · Rome" (OAWeather, as in the home)
HeadE2Poster (source: session.Event_Now): TMDB poster of the programme on air.
HeadE2WeatherIcon (source: global.CurrentTime): HeadE2 icon of the weather now.
"""
import sys
from re import IGNORECASE, search
from .log import log, print_exc

from enigma import eLabel, ePixmap, iServiceInformation

from Components.Converter.Converter import Converter
from Components.Converter.Poll import Poll
from Components.Renderer.Renderer import Renderer

from . import _

VIDEO_CODECS = (
    "MPEG2",
    "AVC",
    "H263",
    "VC1",
    "MPEG4",
    "VC1-SM",
    "MPEG1",
    "HEVC",
    "VP8",
    "VP9",
    "XVID")
# sAspect values, as in ServiceInfo.py.
WIDESCREEN = (1, 3, 4, 7, 8, 11, 12, 15, 16)
GAMMA = {1: "HDR", 2: "HDR10", 3: "HLG"}
# CAID ranges -> conditional access system.
CA_SYSTEMS = (
    (0x0100, 0x01FF, "Seca"), (0x0500, 0x05FF, "Viaccess"), (0x0600, 0x06FF, "Irdeto"),
    (0x0900, 0x09FF, "NDS"), (0x0B00, 0x0BFF, "Conax"), (0x0D00, 0x0DFF, "CryptoWorks"),
    (0x0E00, 0x0EFF, "PowerVu"), (0x1010, 0x1010, "Tandberg"), (0x1700, 0x17FF, "Betacrypt"),
    (0x1800, 0x18FF, "Nagra"), (0x2600, 0x26FF, "BISS"), (0x4AE0, 0x4AE1, "DRE"))
ECM_FILES = ("/tmp/ecm.info", "/tmp/ecm0.info")
SIGNAL_TOKENS = ("Signal", "SignalValue")
SEPARATOR = " · "


def caSystem(caid):
    return next(
        (name for low,
         high,
         name in CA_SYSTEMS if low <= caid <= high),
        "")


def orbitalText(position):
    if not position:
        return ""
    if position > 1800:
        return f"{(3600 - position) / 10.0:.1f}°W"
    return f"{position / 10.0:.1f}°E"


def languageName(code):
    code = (code or "").strip()
    if not code:
        return ""
    try:
        from Tools.ISO639 import LanguageCodes
        first = code.split("/")[0].strip().lower()
        if first in LanguageCodes:
            return _(LanguageCodes[first][0])
    except Exception:
        pass
    return code


_weather = None


def weather():
    """The HeadE2 weather reader (OAWeather data), or None before the InfoBar exists."""
    global _weather
    if _weather is None:
        try:
            from Screens.InfoBar import InfoBar
            from .data import Weather
            if InfoBar.instance is not None:
                _weather = Weather(InfoBar.instance.session)
        except Exception:
            print_exc()
    return _weather


def decodingCaid():
    """CAID being decoded, from the softcam's ecm.info (None if there is none)."""
    for fileName in ECM_FILES:
        try:
            with open(fileName) as fd:
                match = search(
                    r"caid:?\s*0x([0-9a-f]{3,4})",
                    fd.read(2048),
                    IGNORECASE)
            if match:
                return int(match.group(1), 16)
        except OSError:
            continue
    return None


class HeadE2Info(Poll, Converter):
    def __init__(self, tokens):
        Converter.__init__(self, tokens)
        Poll.__init__(self)
        self.type = tokens.strip()
        # Signal changes all the time; the rest is refreshed now and then too (ecm.info,
        # audio tracks found late).  Polling stops while the InfoBar is hidden.
        self.poll_interval = 2000 if self.type in SIGNAL_TOKENS else 5000
        self.poll_enabled = True

    def service(self):
        try:
            return self.source.service
        except Exception:
            return None

    def getText(self):
        if self.type in ("Temperature", "WeatherDetail"):
            return self.weatherText()
        service = self.service()
        if service is None:
            return ""
        try:
            return {
                "Video": self.videoText,
                "Quality": self.qualityText,
                "Audio": self.audioText,
                "Tuner": self.tunerText,
                "Crypt": self.cryptText,
                "Signal": self.signalText,
            }.get(self.type, lambda service: "")(service)
        except Exception:
            print_exc()
            return ""

    text = property(getText)

    def getValue(self):
        if self.type != "SignalValue":
            return 0
        status = self.frontendStatus(self.service())
        quality = status.get("tuner_signal_quality") if status else None
        return int(quality * 100 / 65536) if quality else 0

    value = property(getValue)
    range = 100

    def getBoolean(self):
        return bool(self.getText())

    boolean = property(getBoolean)

    # Texts.
    #
    def weatherText(self):
        reader = weather()
        if reader is None:
            return ""
        try:
            if self.type == "Temperature":
                return reader.temperature()
            if not reader.temperature():
                return ""
            return SEPARATOR.join(
                part for part in (
                    reader.condition(),
                    reader.city()) if part)
        except Exception:
            return ""

    @staticmethod
    def videoSize(info):
        width = info.getInfo(iServiceInformation.sVideoWidth)
        height = info.getInfo(iServiceInformation.sVideoHeight)
        return (width, height) if width > 0 and height > 0 else (0, 0)

    def videoText(self, service):
        info = service.info()
        if info is None:
            return ""
        parts = []
        width, height = self.videoSize(info)
        if height:
            scan = "p" if info.getInfo(
                iServiceInformation.sProgressive) == 1 else "i"
            parts.append(f"{width}×{height}{scan}")
        rate = info.getInfo(iServiceInformation.sFrameRate)
        if rate and rate > 0:
            parts.append(_("%d fps") % ((rate + 500) // 1000))
        aspect = info.getInfo(iServiceInformation.sAspect)
        if aspect >= 0 and height:
            parts.append("16:9" if aspect in WIDESCREEN else "4:3")
        codec = info.getInfo(iServiceInformation.sVideoType)
        if 0 <= codec < len(VIDEO_CODECS):
            parts.append(VIDEO_CODECS[codec])
        gammaType = getattr(iServiceInformation, "sGamma", None)
        if gammaType is not None:
            gamma = GAMMA.get(info.getInfo(gammaType))
            if gamma:
                parts.append(gamma)
        return SEPARATOR.join(parts)

    def qualityText(self, service):
        info = service.info()
        if info is None:
            return ""
        width, height = self.videoSize(info)
        if not height:
            return ""
        if height >= 2160 or width >= 3840:
            return "UHD"
        if height >= 1080:
            return "FHD"
        if height >= 720:
            return "HD"
        return "SD"

    def audioText(self, service):
        parts = []
        tracks = service.audioTracks()
        count = tracks.getNumberOfTracks() if tracks else 0
        if count:
            current = tracks.getCurrentTrack()
            if 0 <= current < count:
                track = tracks.getTrackInfo(current)
                description = (track.getDescription() or "").strip()
                if description:
                    parts.append(description)
                language = languageName(track.getLanguage())
                if language:
                    parts.append(language)
            if count > 1:
                parts.append(_("%d tracks") % count)
        try:
            subtitle = service.subtitle()
            if subtitle and subtitle.getSubtitleList():
                parts.append(_("SUB"))
        except Exception:
            pass
        info = service.info()
        if info is not None and info.getInfo(iServiceInformation.sTXTPID) > 0:
            parts.append(_("TXT"))
        return SEPARATOR.join(parts)

    def tunerText(self, service):
        frontend = service.frontendInfo()
        raw = frontend.getAll(False) if frontend else None
        if not raw:
            info = service.info()
            reference = info.getInfoString(
                iServiceInformation.sServiceref) if info else ""
            return _("Stream") if "%3a//" in reference.lower() else ""
        parts = []
        number = raw.get("tuner_number")
        if isinstance(number, int) and number >= 0:
            parts.append(_("Tuner %s") % chr(65 + number))
        try:
            from Tools.Transponder import ConvertToHumanReadable
            data = ConvertToHumanReadable(raw)
        except Exception:
            data = {}
        system = data.get("system") or raw.get("tuner_type") or ""
        if system:
            parts.append(str(system))
        orbital = orbitalText(raw.get("orbital_position"))
        if orbital:
            parts.append(orbital)
        frequency = raw.get("frequency")
        if frequency:
            # Satellite and cable in kHz, terrestrial in Hz.
            mhz = frequency // 1000000 if frequency > 100000000 else frequency // 1000
            polarization = data.get("polarization_abbreviation") or ""
            parts.append(f"{mhz} {polarization}".strip())
        symbolRate = raw.get("symbol_rate")
        if symbolRate and "DVB-T" not in str(raw.get("tuner_type", "")):
            parts.append(str(symbolRate // 1000))
        return SEPARATOR.join(parts)

    def cryptText(self, service):
        info = service.info()
        if info is None:
            return ""
        if info.getInfo(iServiceInformation.sIsCrypted) != 1:
            return _("Free to air")
        parts = [_("Encrypted")]
        caid = decodingCaid()
        if caid is None:
            caids = info.getInfoObject(iServiceInformation.sCAIDs) or []
            caid = caids[0] if caids else None
        if caid is not None:
            name = caSystem(caid)
            if name:
                parts.append(name)
            parts.append(f"{caid:04X}")
        return SEPARATOR.join(parts)

    @staticmethod
    def frontendStatus(service):
        try:
            frontend = service.frontendInfo() if service else None
            return frontend.getFrontendStatus() if frontend else None
        except Exception:
            return None

    def signalText(self, service):
        status = self.frontendStatus(service)
        if not status:
            return ""
        parts = []
        quality = status.get("tuner_signal_quality")
        if quality:
            parts.append(f"SNR {quality * 100 // 65536}%")
        decibel = status.get("tuner_signal_quality_db")
        if decibel and decibel != 0x12345678:
            parts.append(f"{decibel / 100.0:.1f} dB")
        power = status.get("tuner_signal_power")
        if power:
            parts.append(f"AGC {power * 100 // 65536}%")
        return SEPARATOR.join(parts)


class HeadE2Poster(Renderer):
    """TMDB poster of the programme on air (from the HeadE2 cache when it was seen before)."""
    GUI_WIDGET = ePixmap

    def __init__(self):
        Renderer.__init__(self)
        self.title = None

    def postWidgetCreate(self, instance):
        instance.setScale(1)
        instance.setAlphatest(2)  # Blend: no dark square around the icon.
        instance.hide()

    def changed(self, what):
        if not self.instance:
            return
        try:
            event = self.source.event
            title = event.getEventName() if event else ""
        except Exception:
            title = ""
        if title == self.title:
            return
        self.title = title
        self.instance.hide()
        from . import tmdb
        if title and tmdb.enabled():
            tmdb.requestArt(
                title,
                lambda poster,
                backdrop,
                vote,
                title=title: self.posterReady(
                    title,
                    poster))

    def posterReady(self, title, posterFile):
        if not self.instance or title != self.title or not posterFile:
            return
        try:
            self.instance.setPixmapFromFile(posterFile)
            self.instance.show()
        except Exception:
            print_exc()


class _TmdbRenderer(Renderer):
    """TMDB data of the programme on air, looked up once per title (HeadE2 cache)."""

    def __init__(self):
        Renderer.__init__(self)
        self.title = None

    def changed(self, what):
        if not self.instance:
            return
        try:
            event = self.source.event
            title = event.getEventName() if event else ""
        except Exception:
            title = ""
        if title == self.title:
            return
        self.title = title
        self.clearInfo()
        from . import tmdb
        if title and tmdb.enabled():
            tmdb.requestInfo(
                title, lambda info, title=title: self.ready(
                    title, info), details=True)

    def ready(self, title, info):
        if not self.instance or title != self.title or not info:
            return
        try:
            self.showInfo(info)
        except Exception:
            print_exc()

    def clearInfo(self):
        pass

    def showInfo(self, info):
        pass


class HeadE2Backdrop(_TmdbRenderer):
    """TMDB backdrop of the programme on air (second info bar).  Decoded with ePicLoad to the
    size of the widget, as the backdrop of the home."""
    GUI_WIDGET = ePixmap

    def __init__(self):
        _TmdbRenderer.__init__(self)
        self.picLoad = None

    def postWidgetCreate(self, instance):
        instance.hide()
        from enigma import ePicLoad
        self.picLoad = ePicLoad()
        self.picLoad.PictureData.get().append(self.decoded)

    def preWidgetRemove(self, instance):
        if self.picLoad is not None:
            try:
                self.picLoad.PictureData.get().remove(self.decoded)
            except Exception:
                pass
            self.picLoad = None

    def clearInfo(self):
        self.instance.hide()

    def showInfo(self, info):
        if not info.get("backdrop") or self.picLoad is None:
            return
        from . import theme as T
        from .theme import e2
        from . import flatart
        size = self.instance.size()
        size = (size.width(), size.height())
        fileName, title = info["backdrop"], self.title

        def show(flat=None):
            if not self.instance or self.picLoad is None or self.title != title:
                return
            self.picLoad.setPara((size[0], size[1], 1, 1, False, 1, e2(T.BG)))
            self.picLoad.startDecode(flat or fileName)
        if flatart.AVAILABLE:
            flatart.composeAsync(fileName, size, T.fadeLayers(
                size, 1039, 584, [("fade_left", 0, 0, 400, 584), ("fade_top", 0, 0, 1039, 160)]),
                "/tmp/heade2_flat", show)
        else:
            show()

    def decoded(self, picInfo=None):
        if not self.instance or self.picLoad is None:
            return
        pointer = self.picLoad.getData()
        if pointer is not None:
            self.instance.setPixmap(pointer)
            self.instance.show()


class HeadE2Facts(_TmdbRenderer):
    """'2018 · Comedy · ★ 6.8 · 97 min · Original title' of the programme on air."""
    GUI_WIDGET = eLabel

    def clearInfo(self):
        self.instance.setText("")

    def showInfo(self, info):
        from . import tmdb
        self.instance.setText(tmdb.factsText(info, self.title or ""))


class HeadE2Credits(_TmdbRenderer):
    """'Directed by: …' and 'Cast: …' of the programme on air."""
    GUI_WIDGET = eLabel

    def clearInfo(self):
        self.instance.setText("")

    def showInfo(self, info):
        from . import tmdb
        self.instance.setText(tmdb.creditsText(info))


class HeadE2WeatherIcon(Renderer):
    """HeadE2 icon of the weather now (OAWeather); hidden while there is no data."""
    GUI_WIDGET = ePixmap

    def __init__(self):
        Renderer.__init__(self)
        self.icon = None

    def postWidgetCreate(self, instance):
        instance.setScale(1)
        instance.setAlphatest(2)  # Blend: no dark square around the icon.
        instance.hide()

    def changed(self, what):
        if not self.instance:
            return
        reader = weather()
        try:
            name = reader.iconName() if reader is not None and reader.temperature() else ""
        except Exception:
            name = ""
        if name == self.icon:
            return
        self.icon = name
        if not name:
            self.instance.hide()
            return
        from .theme import weatherIconPath
        try:
            self.instance.setPixmapFromFile(weatherIconPath(name))
            self.instance.show()
        except Exception:
            print_exc()


_registered = None


def register():
    """Publishes the converter and the renderer to the skin engine.  True when it worked."""
    global _registered
    if _registered is None:
        try:
            from importlib import import_module
            module = sys.modules[__name__]
            for package, name in (("Components.Converter", "HeadE2Info"), (
                    "Components.Renderer", "HeadE2Poster"), ("Components.Renderer", "HeadE2WeatherIcon"),
                    ("Components.Renderer", "HeadE2Backdrop"), ("Components.Renderer", "HeadE2Facts"),
                    ("Components.Renderer", "HeadE2Credits")):
                sys.modules[f"{package}.{name}"] = module
                setattr(import_module(package), name, module)
            _registered = True
        except Exception:
            log("[HeadE2] Error: Unable to register the InfoBar converter and renderer.")
            print_exc()
            _registered = False
    return _registered
