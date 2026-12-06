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
"""Read-only data for the HeadE2 screens: current event, bouquet, plugins, weather."""
from time import localtime, strftime, time
from traceback import print_exc

from enigma import eEPGCache, eServiceCenter, eServiceReference

from Components.PluginComponent import plugins
from Plugins.Plugin import PluginDescriptor
from ServiceReference import ServiceReference

from . import _

WEEKDAYS = (
    _("Mon"),
    _("Tue"),
    _("Wed"),
    _("Thu"),
    _("Fri"),
    _("Sat"),
    _("Sun"))
MONTHS = (
    _("Jan"),
    _("Feb"),
    _("Mar"),
    _("Apr"),
    _("May"),
    _("Jun"),
    _("Jul"),
    _("Aug"),
    _("Sep"),
    _("Oct"),
    _("Nov"),
    _("Dec"))


# DVB content nibble (level 1) -> genre group shown in the guide.
GENRE_GROUPS = {
    1: "movie",
    2: "news",
    3: "show",
    4: "sport",
    5: "kids",
    6: "music",
    7: "culture",
    8: "news",
    9: "culture",
    10: "show"}
# Title words for EPG providers that send no genre data (checked on whole
# words, lower case).
GENRE_WORDS = (
    ("news",
     ("tg",
      "tg1",
      "tg2",
      "tg3",
      "tg4",
      "tg5",
      "telegiornale",
      "notiziario",
      "news",
      "meteo",
      "rassegna stampa")),
    ("sport",
     ("calcio",
      "serie a",
      "serie b",
      "champions",
      "formula 1",
      "f1",
      "motogp",
      "tennis",
      "basket",
      "volley",
      "ciclismo",
      "sport",
      "rugby",
      "golf")),
    ("kids",
     ("cartoni",
      "cartoon",
      "peppa",
      "paw patrol",
      "pokemon",
      "winx")),
    ("movie",
     ("film",
      )),
)


def genreFromData(data):
    """Genre group from the EPG 'W' field: [(level1, level2, user1, user2), ...]."""
    for item in data or ():
        try:
            group = GENRE_GROUPS.get(int(item[0]))
        except (TypeError, ValueError, IndexError):
            continue
        if group:
            return group
    return ""


def genreFromTitle(title, short=""):
    words = f" {title} {short[:60]} ".lower()
    for group, names in GENRE_WORDS:
        for name in names:
            if f" {name} " in words or f" {name}:" in words:
                return group
    return ""


class Event:
    __slots__ = (
        "title",
        "begin",
        "duration",
        "short",
        "extended",
        "eventId",
        "genre")

    def __init__(
            self,
            title="",
            begin=0,
            duration=0,
            short="",
            extended="",
            eventId=0,
            genre=""):
        self.title = title or ""
        self.begin = begin or 0
        self.duration = duration or 0
        self.short = short or ""
        self.extended = extended or ""
        self.eventId = eventId or 0
        self.genre = genre or ""

    @property
    def end(self):
        return self.begin + self.duration

    def progress(self, now=None):
        if not self.duration:
            return 0
        now = now or time()
        return max(0, min(100, int((now - self.begin) * 100 / self.duration)))

    def remainingMinutes(self, now=None):
        now = now or time()
        return max(0, int((self.end - now + 59) // 60))

    def timeRange(self):
        if not self.begin:
            return ""
        return f"{strftime('%H:%M', localtime(self.begin))} – {strftime('%H:%M', localtime(self.end))}"

    def description(self):
        text = self.short.strip()
        extended = self.extended.strip()
        if extended and extended != text:
            text = f"{text}\n{extended}" if text else extended
        return text


def dateText(now=None):
    t = localtime(now or time())
    return f"{WEEKDAYS[t.tm_wday]} {t.tm_mday} {MONTHS[t.tm_mon - 1]}"


def eventFromServiceEvent(event):
    if event is None:
        return None
    try:
        return Event(
            event.getEventName(),
            event.getBeginTime(),
            event.getDuration(),
            event.getShortDescription(),
            event.getExtendedDescription(),
            event.getEventId())
    except Exception:
        return None


def lookupEvents(refString, count=2):
    """Now/next events of a service from the EPG cache."""
    events = []
    try:
        result = eEPGCache.getInstance().lookupEvent(
            ["IBDTSE", (refString, 0, -1, 600)]) or []
        for eventId, begin, duration, title, short, extended in result[:count]:
            if title:
                events.append(
                    Event(
                        title,
                        begin,
                        duration,
                        short,
                        extended,
                        eventId))
    except Exception:
        print_exc()
    return events


def eventsInRange(refString, start, minutes):
    """Events of a service from start (epoch) for the given minutes, as Event objects."""
    events = []
    try:
        result = eEPGCache.getInstance().lookupEvent(
            ["IBDTSEW", (refString, 0, int(start), int(minutes))]) or []
        for eventId, begin, duration, title, short, extended, genres in result:
            if title and begin is not None and duration:
                genre = genreFromData(genres) or genreFromTitle(
                    title, short or "")
                events.append(
                    Event(
                        title,
                        begin,
                        duration,
                        short,
                        extended,
                        eventId,
                        genre))
    except Exception:
        print_exc()
    return events


def nextAirings(title, after, count=4):
    """Later broadcasts of the same title on any channel: list of (reference string, channel name, begin)."""
    airings = []
    try:
        found = eEPGCache.getInstance().search(
            ("RBN", 60, getattr(
                eEPGCache, "EXAKT_TITLE_SEARCH", 1), title, getattr(
                eEPGCache, "NO_CASE_CHECK", 1))) or []
        seen = set()
        for refString, begin, channel in sorted(
                found, key=lambda item: item[1]):
            if begin <= after + 60 or (refString, begin) in seen:
                continue
            seen.add((refString, begin))
            airings.append(
                (refString, (channel or "").replace(
                    "\x86", "").replace(
                    "\x87", ""), begin))
            if len(airings) >= count:
                break
    except Exception:
        print_exc()
    return airings


def serviceEvent(refString, event):
    """The eServiceEvent behind an Event (needed to create timers)."""
    try:
        epgcache = eEPGCache.getInstance()
        if event.eventId:
            result = epgcache.lookupEventId(
                eServiceReference(refString), event.eventId)
            if result is not None:
                return result
        return epgcache.lookupEventTime(
            eServiceReference(refString), event.begin + 1)
    except Exception:
        print_exc()
        return None


def currentService(session):
    """(reference, reference string, name, channel number or '')"""
    ref = session.nav.getCurrentlyPlayingServiceOrGroup()
    if ref is None:
        return None, "", "", ""
    refString = ref.toString()
    name = ServiceReference(ref).getServiceName().replace(
        "\x86", "").replace(
        "\x87", "")
    number = ""
    try:
        channelNumber = ref.getChannelNum()
        if channelNumber:
            number = str(channelNumber)
    except Exception:
        pass
    return ref, refString, name, number


def currentEvents(session):
    """Now and next event of the service being watched."""
    now = nextEvent = None
    service = session.nav.getCurrentService()
    info = service and service.info()
    if info:
        now = eventFromServiceEvent(info.getEvent(0))
        nextEvent = eventFromServiceEvent(info.getEvent(1))
    if now is None or not now.title:
        ref = session.nav.getCurrentlyPlayingServiceOrGroup()
        if ref is not None:
            events = lookupEvents(ref.toString())
            now = events[0] if events else None
            nextEvent = events[1] if len(events) > 1 else nextEvent
    return now, nextEvent


def bouquetServices(infobar, limit=12):
    """Services of the current bouquet starting from the one being watched.

    Returns a list of (eServiceReference, name, number).
    """
    services = []
    try:
        servicelist = infobar.servicelist
        root = servicelist.getRoot()
        if root is None:
            return services
        serviceHandler = eServiceCenter.getInstance()
        contents = serviceHandler.list(root)
        if contents is None:
            return services
        playing = infobar.session.nav.getCurrentlyPlayingServiceOrGroup()
        playingString = playing.toString() if playing else ""
        allServices = []
        while True:
            ref = contents.getNext()
            if not ref.valid():
                break
            if ref.flags & (eServiceReference.isMarker |
                            eServiceReference.isDirectory):
                continue
            info = serviceHandler.info(ref)
            name = info.getName(ref) if info else ""
            try:
                number = str(ref.getChannelNum() or "")
            except Exception:
                number = ""
            allServices.append(
                (ref, name.replace(
                    "\x86", "").replace(
                    "\x87", ""), number))
        start = 0
        for index, entry in enumerate(allServices):
            if entry[0].toString() == playingString:
                start = index
                break
        services = (allServices[start:] + allServices[:start])[:limit]
    except Exception:
        print_exc()
    return services


def bouquetChannels(infobar, limit=0):
    """All services of the current bouquet in bouquet order (channel 1 first).

    Returns (list of (eServiceReference, name, number), index of the service being watched).
    With a limit, a window of that size around the service being watched.
    """
    services = bouquetServices(
        infobar,
        100000)  # Starts at the playing service: rotate back to bouquet order.
    if not services:
        return [], 0
    try:
        root = infobar.servicelist.getRoot()
        serviceHandler = eServiceCenter.getInstance()
        contents = serviceHandler.list(root)
        order = []
        while contents is not None:
            ref = contents.getNext()
            if not ref.valid():
                break
            if not ref.flags & (eServiceReference.isMarker |
                                eServiceReference.isDirectory):
                order.append(ref.toString())
        position = {refString: i for i, refString in enumerate(order)}
        services.sort(key=lambda entry: position.get(entry[0].toString(), 0))
    except Exception:
        print_exc()
    playing = infobar.session.nav.getCurrentlyPlayingServiceOrGroup()
    playingString = playing.toString() if playing else ""
    index = next((i for i, entry in enumerate(services)
                 if entry[0].toString() == playingString), 0)
    if limit and len(services) > limit:
        start = max(0, min(index - limit // 2, len(services) - limit))
        services = services[start:start + limit]
        index -= start
    return services, index


def bouquetRoot(infobar):
    try:
        return infobar.servicelist.getRoot()
    except Exception:
        return None


def pluginEntries():
    """Installed plugins as (name, description, icon pixmap, descriptor).

    Same rules as the classic plugin browser: plugins hidden there are left out and the
    order follows config.usage.plugins_sort_mode (alphabetical, default or user defined).
    """
    from Components.config import config
    weights = config.usage.plugin_sort_weight
    mode = config.usage.plugins_sort_mode.value
    entries = []
    seen = set()
    for weight, plugin in enumerate(plugins.getPlugins(
            PluginDescriptor.WHERE_PLUGINMENU), start=1):
        key = (plugin.name, plugin.path)
        if key in seen:
            continue
        seen.add(key)
        name = plugin.name.lower()
        if weights.getConfigValue(name, "hidden"):
            continue
        try:
            icon = plugin.icon
        except Exception:
            icon = None
        listWeight = weights.getConfigValue(name, "sort") or weight * 10
        entries.append(
            (listWeight, (plugin.name, plugin.description or "", icon, plugin)))
    if mode == "a_z" or (mode == "user" and not weights.value):
        entries.sort(key=lambda x: x[1][0].lower())
    elif mode == "user":
        entries.sort(key=lambda x: x[0])
    return [entry for _weight, entry in entries]


def findPlugin(pathPart):
    """First plugin-menu plugin whose folder contains pathPart (e.g. 'OAWeather')."""
    for plugin in plugins.getPlugins(PluginDescriptor.WHERE_PLUGINMENU):
        if plugin.path and pathPart.lower() in plugin.path.lower():
            return plugin
    return None


class Weather:
    """Reads the OAWeather source if that plugin is installed."""

    def __init__(self, session):
        self.session = session

    def source(self):
        try:
            return self.session.screen.get("OAWeather")
        except Exception:
            return None

    def available(self):
        return self.source() is not None

    # Yahoo condition codes (used by OAWeather for every weather service) ->
    # HeadE2 icon.
    YAHOO_ICONS = {}
    for _codes, _icon in (
        ((0, 1, 2, 3, 4, 37, 38, 39, 45, 47), "storm"),
        ((5, 7, 13, 14, 15, 16, 41, 42, 43, 46), "snow"),
        ((6, 8, 9, 10, 11, 12, 17, 18, 35, 40), "rain"),
        ((19, 20, 21, 22), "fog"),
        ((23, 24), "wind"),
        ((25, 26, 27, 28), "cloud"),
        ((29, 30, 44), "partly"),
        ((31, 33), "moon"),
            ((32, 34, 36), "sun")):
        for _code in _codes:
            YAHOO_ICONS[str(_code)] = _icon

    def temperature(self):
        """'6°' or '' when there is no data."""
        source = self.source()
        if source is None:
            return ""
        try:
            value = str(source.getCurrentVal("temp", "")).strip()
            if not value or value == _("n/a"):
                return ""
            try:
                value = str(round(float(value.replace(",", "."))))
            except ValueError:
                return ""  # "n/a" in any language: no data yet.
            return f"{value}°"
        except Exception:
            print_exc()
            return ""

    def condition(self):
        source = self.source()
        if source is None:
            return ""
        try:
            text = str(source.getCurrentVal("text", "")).strip()
            return "" if text == _("n/a") else text
        except Exception:
            return ""

    def city(self):
        source = self.source()
        if source is None:
            return ""
        try:
            text = str(source.getCity() or "").strip()
            return "" if text == _("n/a") else text.split(",")[0]
        except Exception:
            return ""

    def hourly(self, day=0):
        """Hours of a day (0 = today, from now on): list of (\"HH:MM\", temperature, rain chance %, icon).
        Read from the raw data OAWeather keeps for MSN, Open-Meteo or OpenWeatherMap."""
        try:
            from datetime import datetime, timedelta
            from Components.config import config
            from Plugins.Extensions.OAWeather.plugin import weatherhandler
            service = config.plugins.OAWeather.weatherservice.value
            full = weatherhandler.getFulldata() or {}
            converter = weatherhandler.WI.convert2icon
        except Exception:
            return []
        wanted = (datetime.now() + timedelta(days=day)).date()
        now = datetime.now() - timedelta(minutes=30)
        hours = []

        def add(when, temp, rain, mode, code):
            if when.date() != wanted or (day == 0 and when < now):
                return
            try:
                yahoo = str(converter(mode, code).get("yahooCode", ""))
            except Exception:
                yahoo = ""
            hours.append(
                (when.strftime("%H:%M"), round(
                    float(
                        temp or 0)), round(
                    float(
                        rain or 0)), self.YAHOO_ICONS.get(
                    yahoo, "cloud")))

        try:
            if service == "MSN":
                for forecastDay in full.get(
                    "responses", [
                        {}])[0].get(
                    "weather", [
                        {}])[0].get(
                    "forecast", {}).get(
                        "days", []):
                    for hour in forecastDay.get("hourly", []):
                        if hour.get("valid"):
                            add(datetime.fromisoformat(hour["valid"]).replace(tzinfo=None), hour.get(
                                "temp"), hour.get("precip"), "MSN", hour.get("symbol", ""))
            elif service == "OpenMeteo":
                hourlyData = full.get("hourly", {})
                times = hourlyData.get("time", [])
                temps, rains, codes = hourlyData.get(
                    "temperature_2m", []), hourlyData.get(
                    "precipitation_probability", []), hourlyData.get(
                    "weathercode", [])
                for index, iso in enumerate(times):
                    add(datetime.fromisoformat(iso),
                        temps[index] if index < len(temps) else 0,
                        rains[index] if index < len(rains) else 0,
                        "OMW",
                        codes[index] if index < len(codes) else 0)
            elif service == "OpenWeather":
                for hour in full.get("list", []):  # Every 3 hours.
                    weather = (hour.get("weather") or [{}])[0]
                    add(
                        datetime.fromisoformat(
                            hour.get(
                                "dt_txt",
                                "1900-01-01 00:00:00")),
                        hour.get(
                            "main",
                            {}).get("temp"),
                        (hour.get("pop") or 0) *
                        100,
                        "OWM",
                        weather.get(
                            "id",
                            "n/a"))
        except Exception:
            print_exc()
        return hours

    def iconName(self):
        """HeadE2 weather icon for the current conditions, or '' if unknown."""
        source = self.source()
        if source is None:
            return ""
        try:
            code = str(source.getYahooCode(0)).strip()
            return self.YAHOO_ICONS.get(code, "cloud" if code else "")
        except Exception:
            return ""

    def shortText(self):
        source = self.source()
        if source is None:
            return ""
        try:
            temperature = str(source.getCurrentVal("temp", "")).strip()
            unit = str(getattr(source, "tempunit", "") or "").strip()
            text = str(source.getCurrentVal("text", "")).strip()
            if not temperature or temperature == _("n/a"):
                return ""
            unit = unit if unit.startswith("°") else "°"
            return f"{temperature}{unit} {text}".strip()
        except Exception:
            print_exc()
            return ""
