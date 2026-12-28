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
"""Weather: current conditions and 5-day forecast from OAWeather, in the HeadE2 style."""
from .log import print_exc

from Components.ActionMap import ActionMap
from Components.Label import Label
from Components.Pixmap import Pixmap
from .compat import List
from Screens.Screen import Screen

from .compat import fixSkin
from . import _
from . import theme as T
from .data import Weather, findPlugin
from .ui import footer, header
from .home import resolutionName
from .theme import FONT_BOLD, FONT_REGULAR, FONT_SEMI, accent, accentImagePath, e2, loadPixmap, registerFonts, themedImagePath, weatherIconPath


def buildSkin():
    T.applyTheme()
    a = e2(accent())
    keys = footer([("▲ ▼",
                    _("days / hours")),
                   ("◀ ▶",
                    _("day / hour")),
                   ("OK",
                    _("full weather plugin")),
                   ("blue",
                    _("weather settings (city)")),
                   ("EXIT",
                    _("back"))])
    return f"""
    <screen name="HeadE2Weather" position="0,0" size="1920,1080" flags="wfNoBorder" backgroundColor="{e2(T.BG)}" resolution="1920,1080">
        {header()}
        <widget name="city" position="96,180" size="1100,48" font="{FONT_SEMI};30" foregroundColor="{a}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="1" />
        <widget name="icon" position="96,236" size="150,150" alphaTest="blend" scale="centerScaled" zPosition="1" />
        <widget name="temperature" position="270,220" size="500,130" font="{FONT_BOLD};104" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="1" />
        <widget name="condition" position="276,350" size="700,40" font="{FONT_SEMI};30" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="1" />
        <widget name="details" position="1000,250" size="820,150" font="{FONT_REGULAR};25" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{e2(T.BG)}" transparent="1" zPosition="1" />
        <widget name="forecastLabel" position="96,416" size="800,40" font="{FONT_BOLD};28" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.BG)}" transparent="1" zPosition="1" />
        <widget source="days" render="Listbox" position="80,460" size="1760,260" listOrientation="horizontal" itemWidth="290" itemHeight="250" backgroundColor="{e2(T.BG)}" backgroundColorSelected="{e2(T.BG)}" selectionPixmap="{accentImagePath(f'ring_day_{resolutionName()}')}" scrollbarMode="showNever" zPosition="1">
            <template name="Default" fonts="{FONT_SEMI};26,{FONT_BOLD};34,{FONT_REGULAR};21" itemWidth="290" itemHeight="250">
                <mode name="default">
                    <pixmap index="Background" position="8,8" size="274,234" alpha="blend" scale="scale" />
                    <text index="Day" position="20,22" size="250,36" font="0" horizontalAlignment="center" foregroundColor="{e2(T.TEXT)}" foregroundColorSelected="{e2(T.TEXT)}" />
                    <pixmap index="Icon" position="105,64" size="80,80" alpha="blend" scale="centerScaled" />
                    <text index="Temperatures" position="20,150" size="250,44" font="1" horizontalAlignment="center" foregroundColor="{e2(T.TEXT)}" foregroundColorSelected="{e2(T.TEXT)}" />
                    <text index="Rain" position="20,198" size="250,32" font="2" horizontalAlignment="center" foregroundColor="{e2(T.TEXT_3)}" foregroundColorSelected="{e2(T.TEXT_2)}" />
                </mode>
            </template>
        </widget>
        <widget name="hourLabel" position="96,734" size="1720,40" font="{FONT_BOLD};26" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.BG)}" transparent="1" noWrap="1" zPosition="1" />
        <widget source="hours" render="Listbox" position="80,780" size="1760,240" listOrientation="horizontal" itemWidth="146" itemHeight="232" backgroundColor="{e2(T.BG)}" backgroundColorSelected="{e2(T.BG)}" scrollbarMode="showNever" zPosition="1">
            <template name="Default" fonts="{FONT_SEMI};22,{FONT_BOLD};30,{FONT_REGULAR};19" itemWidth="146" itemHeight="232">
                <mode name="default">
                    <rectangle index="Time" position="6,6" size="134,220" backgroundColor="{e2(T.PANEL)}" backgroundColorSelected="{e2(T.PANEL_SEL)}" cornerRadius="18" />
                    <text index="Time" position="6,20" size="134,32" font="0" horizontalAlignment="center" foregroundColor="{e2(T.TEXT_2)}" foregroundColorSelected="{e2(T.TEXT_2)}" />
                    <pixmap index="Icon" position="37,62" size="72,72" alpha="blend" scale="centerScaled" />
                    <text index="Temperature" position="6,140" size="134,40" font="1" horizontalAlignment="center" foregroundColor="{e2(T.TEXT)}" foregroundColorSelected="{e2(T.TEXT)}" />
                    <text index="Rain" position="6,184" size="134,30" font="2" horizontalAlignment="center" foregroundColor="{e2(T.TEXT_3)}" foregroundColorSelected="{e2(T.TEXT_3)}" />
                </mode>
            </template>
        </widget>
        {keys}
    </screen>"""


class HeadE2Weather(Screen):
    def __init__(self, session):
        registerFonts()
        self.skin = fixSkin(buildSkin())
        Screen.__init__(self, session)
        self.skinName = "HeadE2Weather"
        self.setTitle(_("Weather"))
        self.weather = Weather(session)
        for name in (
            "temperature",
            "condition",
            "city",
            "details",
            "forecastLabel",
                "hourLabel"):
            self[name] = Label("")
        self["icon"] = Pixmap()
        self["days"] = List(
            [],
            indexNames={
                "Background": 0,
                "Day": 1,
                "Icon": 2,
                "Temperatures": 3,
                "Text": 4,
                "Rain": 5,
                "Offset": 6})
        self["days"].onSelectionChanged.append(self.dayChanged)
        self["hours"] = List(
            [],
            indexNames={
                "Time": 0,
                "Icon": 1,
                "Temperature": 2,
                "Rain": 3})
        self["hours"].onSelectionChanged.append(self.hourChanged)
        # Left / right move the days, or the hours (down / up).
        self.onHours = False
        self.hourDetails = []
        self.current = ""  # Details of now, shown again when back on the days.
        self["actions"] = ActionMap(["OkCancelActions",
                                     "ColorActions",
                                     "MenuActions",
                                     "DirectionActions"],
                                    {"left": lambda: self.focused().goLeft(),
                                     "right": lambda: self.focused().goRight(),
                                     "down": self.toHours,
                                     "up": self.toDays,
                                     "ok": self.openPlugin,
                                     "blue": self.openSettings,
                                     "cancel": self.close,
                                     "menu": self.close,
                                     },
                                    prio=-1)
        self.onLayoutFinish.append(self.layoutFinished)
        self.weather.watch(self.load)
        self.onClose.append(lambda: self.weather.unwatch(self.load))

    def layoutFinished(self):
        # A bound method: Enigma2 passes anything else in onLayoutFinish to
        # exec().
        self["hours"].selectionEnabled(False)
        self.load()

    def load(self):
        source = self.weather.source()
        if source is None:
            self["city"].setText(_("No weather plugin installed"))
            self["condition"].setText(
                _("Install OAWeather or the Weather plugin (MSN) from Plugins > Download plugins to see the weather."))
            self["icon"].hide()
            return
        self["icon"].show()
        icon = loadPixmap(
            weatherIconPath(self.weather.iconName() or 'cloud'))
        if icon is not None:
            self["icon"].instance.setPixmap(icon)
        self["temperature"].setText(self.weather.temperature() or "--")
        self["condition"].setText(self.weather.condition())
        self["city"].setText(
            self.weather.city() or _("City not set (BLUE key)"))
        details = []
        for label, getter in ((_("Feels like"), lambda: source.getFeeltemp()), (_("Humidity"), lambda: source.getHumidity(
        )), (_("Wind"), lambda: f"{source.getWindSpeed()} {source.getWindDirName()}")):
            try:
                value = str(getter()).strip()
                if value and _("n/a") not in value:
                    details.append(f"{label}:  {value}")
            except Exception:
                pass
        self.current = "\n".join(details)
        if not self.onHours:
            self["details"].setText(self.current)
        self["forecastLabel"].setText(_("Forecast"))
        background = loadPixmap(themedImagePath("card_menu"))
        days = []
        for day in range(0, 6):
            try:
                name = _("Today") if day == 0 else str(
                    source.getKeyforDay("day", day, "")).strip()
                if not name:
                    continue
                code = str(source.getYahooCode(day)).strip()
                icon = loadPixmap(
                    weatherIconPath(Weather.YAHOO_ICONS.get(code, 'cloud')))
                temperatures = f"{source.getMaxTemp(day)}  /  {source.getMinTemp(day)}".replace(
                    " °", "°")
                text = str(source.getKeyforDay("text", day, "")).strip()
                try:
                    rain = str(source.getPrecipitation(day, True)).strip()
                except Exception:
                    rain = ""
                days.append(
                    (background,
                     name.capitalize(),
                     icon,
                     temperatures,
                     text,
                     rain,
                     day))
            except Exception:
                print_exc()
        self["days"].setList(days)
        self.dayChanged()

    def dayChanged(self):
        """Hourly forecast of the day chosen with left / right."""
        current = self["days"].getCurrent()
        if not current:
            self["hourLabel"].setText("")
            self["hours"].setList([])
            return
        _background, name, _icon, _temperatures, text, _rain, day = current
        hours = self.weather.hourly(day)
        self.hourDetails = [
            details for _time,
            _temperature,
            _rain,
            _icon,
            details in hours]
        if not hours and self.weather.provider() == "WeatherPlugin":
            # The MSN plugin has no hourly forecast.
            self["hourLabel"].setText("")
            self["hours"].setList([])
            return
        self["hourLabel"].setText(
            "   ·   ".join(
                part for part in (
                    _("Next 24 hours") if day == 0 else _("Hour by hour"),
                    name.capitalize(),
                    text) if part))
        rows = [
            (time,
             loadPixmap(
                 weatherIconPath(icon)),
                f"{temperature}°",
                _("rain %d%%") %
                rain) for time,
            temperature,
            rain,
            icon,
            _details in hours]
        if not rows:
            rows = [(_("n/a"), None, "", "")]
            self.hourDetails = []
            self.toDays()
        keep = self["hours"].getIndex() or 0 if self.onHours else 0
        self["hours"].setList(rows)
        if self.onHours:  # Data refreshed while on the hours: stay on the same hour.
            self["hours"].setIndex(min(keep, len(rows) - 1))
            self.hourChanged()

    def focused(self):
        return self["hours"] if self.onHours else self["days"]

    def toHours(self):
        """Down: into the hours of the chosen day."""
        if self.onHours or not getattr(self, "hourDetails", None):
            return
        self.onHours = True
        self["hours"].selectionEnabled(True)
        self["hours"].setIndex(0)
        self.hourChanged()

    def toDays(self):
        """Up: back to the days; the details of now come back."""
        if not self.onHours:
            return
        self.onHours = False
        self["hours"].selectionEnabled(False)
        self["details"].setText(self.current)

    def hourChanged(self):
        """The details of the chosen hour, where the details of now are."""
        if not self.onHours:
            return
        index = self["hours"].getIndex() or 0
        current = self["hours"].getCurrent()
        details = self.hourDetails[index] if index < len(
            getattr(self, "hourDetails", [])) else {}
        if not current:
            return
        lines = [f"{current[0]}   {details['text']}" if details.get(
            "text") else current[0]]
        pairs = ((("feels", _("Feels like")), ("humidity", _("Humidity"))),
                 (("wind", _("Wind")), ("gusts", _("Gusts"))),
                 (("uv", _("UV index")), ("pressure", _("Pressure"))))
        for pair in pairs:  # Two values a line: four lines fit the box.
            line = "     ".join(
                f"{label}:  {details[key]}" for key,
                label in pair if details.get(key))
            if line:
                lines.append(line)
        self["details"].setText("\n".join(lines))

    def openPlugin(self):
        plugin = findPlugin("OAWeather") if self.weather.provider(
        ) != "WeatherPlugin" else findPlugin("WeatherPlugin")
        if plugin is not None:
            plugin(session=self.session)

    def openSettings(self):
        if self.weather.provider() == "WeatherPlugin":
            try:
                from Plugins.Extensions.WeatherPlugin.setup import MSNWeatherPluginEntriesListConfigScreen

                def closed(*args):
                    source = self.weather.source()
                    if source is not None:
                        source.refresh()
                self.session.openWithCallback(
                    closed, MSNWeatherPluginEntriesListConfigScreen)
            except Exception:
                print_exc()
            return
        try:
            from Plugins.Extensions.OAWeather.plugin import WeatherSettingsView
            self.session.openWithCallback(
                lambda *args: self.load(), WeatherSettingsView)
        except Exception:
            print_exc()
            self.openPlugin()
