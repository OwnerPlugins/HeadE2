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
"""User guide: every HeadE2 function, topic by topic (Help card, hotkey, settings INFO)."""
from Components.ActionMap import ActionMap
from Components.Label import Label
from .ui import ScrollLabel
from .compat import List
from Screens.Screen import Screen

from .compat import fixSkin
from . import _
from . import theme as T
from .theme import FONT_BOLD, FONT_REGULAR, FONT_SEMI, accent, e2, iconPath, loadPixmap, registerFonts
from .ui import footer, header


def topics():
    """(chip icon key, title, text).  Translated when the screen opens."""
    return (
        ("headE2", _("Getting started"), _(
            "HeadE2 turns the box into a smart TV: the TV starts as always, and MENU opens the HeadE2 home.\n\n"
            "• MENU: HeadE2 home. EXIT: back to TV.\n"
            "• In the home, BLUE opens the classic OpenATV menu.\n"
            "• Every HeadE2 screen has its keys written at the bottom.\n"
            "• Settings: the HeadE2 card in the home, or Menu › Setup › System › HeadE2. There you can turn HeadE2 off: every key then works as in standard OpenATV.\n"
            "• Programme pictures, cast and votes come from TMDB and need an internet connection.")),
        ("live", _("Home"), _(
            "At the top: the channel on now with programme, progress, description, poster and backdrop, then clock, date and weather.\n\n"
            "• LEFT / RIGHT: move on the cards. OK: open.\n"
            "• DOWN: the rows under the cards, one after the other: On now (the channels of the bouquet), Favourites (the channels you watch the most), Continue watching (recordings started and not finished). The label on the right tells the next row.\n"
            "• OK on a channel: watch it. OK on a recording: play it from where you stopped.\n"
            "• UP: back to the cards. INFO: details of the programme on now, or of the channel selected in a row. EPG: TV guide.\n"
            "• Favourites fill in by themselves: a channel counts after a minute of viewing, recent viewing counts more.")),
        ("channels", _("Channels and radio"), _(
            "Bouquets and channels as cards, with the programme on now, its progress bar and a panel on the right with poster and description.\n\n"
            "• OK: watch the channel, or open a bouquet. The '..' card goes one level up.\n"
            "• CH+ / CH−: next / previous bouquet. 0–9: type a channel number.\n"
            "• BLUE: from TV channels to radio and back. The Radio card and the RADIO key open the radio directly.\n"
            "• On the top level: All channels, Satellites and Providers.\n"
            "• EXIT: back to TV. RED (or the '..' card): up to the bouquets. In the HeadE2 settings EXIT can go up one level instead.\n"
            "• YELLOW: classic OpenATV list, to edit bouquets. INFO: programme details (TMDB). EPG: TV guide.")),
        ("epg", _("TV guide"), _(
            "Channels in rows, programmes along two hours; the coloured line is now.\n\n"
            "• Arrows: move between programmes and channels. CH+ / CH−: page.\n"
            "• OK or INFO: programme details. GREEN: watch. RED: record.\n"
            "• YELLOW / BLUE: previous / next day.\n"
            "• Genres: the coloured strip at the left of a programme tells its genre: purple films, blue news, green sport, yellow kids, orange shows, magenta music, teal culture. The genre comes from the EPG; when the EPG has none, from the title (Tg, Calcio...).\n"
            "• 0: highlights one genre (the others fade), press again for the next one, until all are back.\n"
            "• Genre colours can be turned off in the HeadE2 settings.")),
        ("information", _("Programme details"), _(
            "INFO on the TV, in the home, in the channels or OK in the guide.\n\n"
            "• Backdrop and poster of the programme, from TMDB.\n"
            "• Under the title: year, genres, vote (★), seasons or length, original title (TMDB).\n"
            "• On the right: director, cast (TMDB) and the next broadcasts of the same title on any channel (EPG).\n"
            "• Buttons: Watch the channel, Record, Reminder, Remove timer / reminder. GREEN watch, RED record, YELLOW reminder.\n"
            "• BLUE: the TMDB plot (with the tagline) in place of the EPG text, and back.\n"
            "• UP / DOWN: scroll a long description.\n"
            "• TMDB finds films and series by title: a news or a show may have no picture or cast.")),
        ("movies", _("Recordings"), _(
            "The recordings folder as cards, with TMDB posters and how much you watched.\n\n"
            "• OK: play (from where you stopped) or open a folder. EXIT: folder up.\n"
            "• YELLOW: sort by date or by name.\n"
            "• BLUE: classic OpenATV list, to delete, move or rename.\n"
            "• Recordings started and not finished also appear in the home, in Continue watching.")),
        ("timers", _("Timers and reminders"), _(
            "Record timers and HeadE2 reminders as cards, with a coloured state.\n\n"
            "• OK: edit a timer. RED: delete. BLUE: classic OpenATV timer list (new manual timer, log).\n"
            "• A reminder is set with YELLOW in the programme details or in the guide details. A few minutes before the start a notice appears: OK switches to the channel, EXIT closes it. Nothing changes channel by itself.\n"
            "• How many minutes before: HeadE2 settings › Reminders.")),
        ("search", _("Search"), _(
            "Find a channel by name or a programme in the EPG.\n\n"
            "• Type with the virtual keyboard (at least 2 letters).\n"
            "• Results as cards: Channel, On air, Later.\n"
            "• OK on a channel or a programme on air: watch it. OK on a later programme: details, with Record and Reminder.\n"
            "• GREEN: new search. INFO: details.")),
        ("weather", _("Weather"), _(
            "Needs a weather plugin (Plugins › Download plugins): OAWeather, or the Weather plugin (MSN) on OpenPLi.\n\n"
            "• Now: temperature, conditions, feels like, humidity, wind.\n"
            "• Next days: LEFT / RIGHT choose the day. With OAWeather, under it the forecast hour by hour.\n"
            "• OK: the full weather plugin. BLUE: weather settings (city).")),
        ("quick", _("Quick settings"), _(
            "A panel on the right, over the picture: audio track, subtitles, aspect ratio, sleep timer, record now, video settings, channel information.\n\n"
            "• Open it from the Quick card or assign it to a key in the hotkeys (HeadE2 quick settings).")),
        ("buttonsetup_setup", _("Keys and hotkeys"), _(
            "HeadE2 opens its screens where OpenATV would open the classic ones, with the image's own keys.\n\n"
            "• MENU home, EPG guide, INFO details, PVR / VIDEO recordings, TIMER timers, plugin key apps, list keys channels, RADIO radio.\n"
            "• GREEN: without subservices it opens the HeadE2 timers or apps, as chosen in OpenATV (Setup › Usage › green key).\n"
            "• Hotkeys (Menu › Setup › System › Hotkeys): the list has HeadE2 home, guide, channels, radio, search, recordings, timers, apps, weather, programme details, quick settings, help. Hotkeys set to Plugin Browser or Timers open the HeadE2 version.\n"
            "• Each key can be given back to OpenATV in the HeadE2 settings.")),
        ("setup", _("Settings and appearance"), _(
            "HeadE2 settings: the HeadE2 card in the home or Menu › Setup › System › HeadE2.\n\n"
            "• Theme and accent colour. In the plugin: Night blue, OLED black, Light. To download with YELLOW (Themes): Christmas (snow, lights and a tree on the home), Halloween (bats, moon and a jack-o'-lantern), Red, Purple, Graphite and the ones that follow; they are installed outside the plugin, stay when HeadE2 is updated and can be removed.\n"
            "• Settings with HeadE2 look: every OpenATV settings page takes the HeadE2 style.\n"
            "• HeadE2 InfoBar (experimental): the bar shown when you change channel takes the HeadE2 style: poster, programme now and next, progress, video format, audio track, tuner, signal, encryption, recording, weather and clock. Needs a GUI restart. If something looks wrong, turn it off there.\n"
            "• Audio tracks with HeadE2 look: the audio key opens the OpenATV audio and subtitle screen as a card on the right of the picture.\n"
            "• Dialogs with HeadE2 look: messages and questions, lists of choices (also the extensions list on long BLUE), text input and the 'please wait' bar. Volume, mute and the pause / fast forward sign have their own option.\n"
            "• System screens with HeadE2 look: information, hotkeys, input devices, language, tuners and scans, plugin management, software update, flashing, backups, multiboot, network and mounts, devices, timers, softcam, scripts. They are made from the screens of your skin, so every function stays the same; each group (settings pages, information, network, devices, software, tuners, timers, softcam, plugins, other) can keep the skin's look. Classic menu with the skin's look: BLUE in the home opens the image's menu and its screens as the skin draws them.\n"
            "• Rows of the home, reminder minutes, TMDB key, image cache on hard disk or USB.\n"
            "• In the settings: YELLOW themes to download, BLUE about and credits, INFO this guide.") + "\n" + _(
            "• With the HeadE2 InfoBar, the second info bar (OK twice) takes the HeadE2 style too, on images that draw it only from the skin (OpenPLi): programme now and next with their full description.")),
        ("about", _("About and credits"), _(
            "Version, credits and licence: the About card in the home or BLUE in the HeadE2 settings.\n\n"
            "• Updates: the About screen says whether a newer version is on GitHub; GREEN checks again or installs it, then restarts the GUI. A minute after the box starts, HeadE2 also asks by itself when there is a new version (setting Check for updates at startup).\n"
            "• HeadE2 is free software (GNU GPL v3).\n"
            "• If you like it, you can offer a coffee to the developer with the PayPal or Ko-fi QR code on that screen. Thank you!")),
    )


def buildSkin():
    T.applyTheme()
    a = e2(accent())
    keys = footer(
        [("▲ ▼", _("topic")), ("◀ ▶", _("scroll text")), ("EXIT", _("close"))])
    return f"""
    <screen name="HeadE2Help" position="0,0" size="1920,1080" flags="wfNoBorder" backgroundColor="{e2(T.BG)}" resolution="1920,1080">
        {header()}
        <widget source="topics" render="Listbox" position="80,236" size="470,786" itemWidth="470" itemHeight="60" backgroundColor="{e2(T.BG)}" backgroundColorSelected="{e2(T.BG)}" scrollbarMode="showNever" zPosition="1">
            <template name="Default" fonts="{FONT_SEMI};23" itemWidth="470" itemHeight="60">
                <mode name="default">
                    <rectangle index="Title" position="0,4" size="460,52" backgroundColor="{e2(T.BG)}" backgroundColorSelected="{e2(T.PANEL_SEL)}" cornerRadius="16" />
                    <pixmap index="Icon" position="12,10" size="40,40" alpha="blend" scale="scale" />
                    <text index="Title" position="66,4" size="384,52" font="0" verticalAlignment="center" foregroundColor="{e2(T.TEXT_2)}" foregroundColorSelected="{e2(T.TEXT)}" />
                </mode>
            </template>
        </widget>
        <eLabel position="580,236" size="1260,786" backgroundColor="{e2(T.PANEL)}" cornerRadius="24" />
        <eLabel position="580,236" size="1260,6" backgroundColor="{a}" cornerRadius="3" zPosition="1" />
        <widget name="topic" position="624,266" size="1170,56" font="{FONT_BOLD};38" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.PANEL)}" transparent="1" noWrap="1" zPosition="1" />
        <widget name="text" position="624,340" size="1180,660" font="{FONT_REGULAR};25" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{e2(T.PANEL)}" transparent="1" scrollbarMode="showOnDemand" zPosition="1" />
        {keys}
    </screen>"""


class HeadE2Help(Screen):
    def __init__(self, session, start=0):
        registerFonts()
        self.skin = fixSkin(buildSkin())
        Screen.__init__(self, session)
        self.skinName = "HeadE2Help"
        self.setTitle(_("Help"))
        self.topics = topics()
        self.start = start
        self["topic"] = Label("")
        self["text"] = ScrollLabel("")
        self["topics"] = List([], indexNames={"Icon": 0, "Title": 1})
        self["topics"].onSelectionChanged.append(self.topicChanged)
        self["actions"] = ActionMap(["OkCancelActions", "DirectionActions", "MenuActions"], {
            "ok": lambda: self["text"].pageDown(),
            "cancel": self.close,
            "menu": self.close,
            "up": lambda: self["topics"].goLineUp(),
            "down": lambda: self["topics"].goLineDown(),
            "left": lambda: self["text"].pageUp(),
            "right": lambda: self["text"].pageDown(),
        }, prio=-1)
        self.onLayoutFinish.append(self.layoutFinished)

    def layoutFinished(self):
        self["topics"].enableAutoNavigation(False)
        self["topics"].setList([(loadPixmap(iconPath(icon, "chips")), title)
                               for icon, title, _text in self.topics])
        self["topics"].setIndex(self.start)
        self.topicChanged()

    def topicChanged(self):
        index = self["topics"].getIndex()
        if 0 <= index < len(self.topics):
            _icon, title, text = self.topics[index]
            self["topic"].setText(title)
            self["text"].setText(text)
