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
from Components.config import ConfigSelection, ConfigSubsection, ConfigText, ConfigYesNo, config

from . import _

ACCENT_CHOICES = [
    ("blue", _("Blue")),
    ("orange", _("Orange")),
    ("magenta", _("Magenta")),
    ("green", _("Green")),
    ("red", _("Red")),
    ("gold", _("Gold")),
]

config.plugins.HeadE2 = ConfigSubsection()
cfg = config.plugins.HeadE2
cfg.enabled = ConfigYesNo(default=True)
cfg.menuKey = ConfigYesNo(default=True)  # MENU opens the HeadE2 home.
cfg.setupKey = ConfigYesNo(default=True)  # SETUP opens the settings as cards.
# Every channel list key opens the HeadE2 channel browser.
cfg.channelKey = ConfigYesNo(default=True)
# EXIT in the channel list: back to TV, or up one level (bouquets) as before.
cfg.channelsExit = ConfigSelection(
    default="close", choices=[
        ("close", _("Close the list")), ("up", _("Go up one level"))])
cfg.pluginKey = ConfigYesNo(default=True)
cfg.guideKey = ConfigYesNo(default=True)  # EPG opens the HeadE2 guide.
# INFO opens the HeadE2 programme details.
cfg.infoKey = ConfigYesNo(default=True)
# PVR / VIDEO opens the HeadE2 recordings.
cfg.recordingsKey = ConfigYesNo(default=True)
cfg.timersKey = ConfigYesNo(default=True)  # TIMER opens the HeadE2 timers.
# GREEN without subservices opens the HeadE2 timers / app grid.
cfg.greenKey = ConfigYesNo(default=True)
# Settings pages with the HeadE2 look.
cfg.setupSkin = ConfigYesNo(default=True)
# InfoBar with the HeadE2 look (experimental, needs a GUI restart).
cfg.infobarSkin = ConfigYesNo(default=False)
# Audio track / subtitle screen (audio key) with the HeadE2 look.
cfg.audioSkin = ConfigYesNo(default=True)
# Messages, choices, input, volume, mute and pause / fast forward with the
# HeadE2 look.
cfg.dialogSkin = ConfigYesNo(default=True)
# Other screens of the image (information, tuner, scans, network, devices,
# software...).
cfg.systemSkin = ConfigYesNo(default=True)
# Leave keys assigned in ButtonSetup to the user.
cfg.respectHotkeys = ConfigYesNo(default=True)
cfg.accent = ConfigSelection(default="blue", choices=ACCENT_CHOICES)
cfg.theme = ConfigSelection(
    default="night",
    choices=[
        ("night",
         _("Night blue")),
        ("graphite",
         _("Graphite")),
        ("purple",
         _("Purple")),
        ("oled",
         _("OLED black")),
        ("red",
         _("Red")),
        ("light",
         _("Light")),
        ("christmas",
         _("Christmas"))])
cfg.selectionZoom = ConfigYesNo(default=True)
cfg.showLiveRow = ConfigYesNo(default=True)
cfg.liveRowCount = ConfigSelection(
    default="0", choices=[
        ("0", _("All")), ("20", "20"), ("50", "50"), ("100", "100")])
# Uses the included key, or your own (settings or key file).
cfg.tmdbEnabled = ConfigYesNo(default=True)
cfg.tmdbApiKey = ConfigText(default="", fixed_size=False)
cfg.tmdbLanguage = ConfigSelection(
    default="it-IT",
    choices=[
        ("it-IT",
         "Italiano"),
        ("en-US",
         "English"),
        ("de-DE",
         "Deutsch"),
        ("fr-FR",
         "Français"),
        ("es-ES",
         "Español")])
cfg.tmdbCache = ConfigSelection(
    default="auto",
    choices=[
        ("auto",
         _("Hard disk or USB (kept after a restart)")),
        ("tmp",
         _("Memory (/tmp, lost at restart)"))])
cfg.tmdbCacheSize = ConfigSelection(
    default="200", choices=[
        ("50", "50 MB"), ("100", "100 MB"), ("200", "200 MB"), ("500", "500 MB"), ("1000", "1 GB")])
# Genre strip and key 0 filter in the guide.
cfg.guideGenres = ConfigYesNo(default=True)
# TMDB posters on the recording cards.
cfg.recordingPosters = ConfigYesNo(default=True)
# Home row with the most watched channels.
cfg.showFavouritesRow = ConfigYesNo(default=True)
# Home row with recordings started and not finished.
cfg.showContinueRow = ConfigYesNo(default=True)
cfg.reminderMinutes = ConfigSelection(
    default="2", choices=[
        ("1", "1"), ("2", "2"), ("3", "3"), ("5", "5"), ("10", "10")])
# Saved HeadE2 reminders (JSON), see reminders.py.
cfg.reminders = ConfigText(default="", fixed_size=False)
# Look for a newer version on GitHub once after boot.
cfg.checkUpdates = ConfigYesNo(default=True)
# Version the user said "No" to at boot: not asked again for it.
cfg.updateSkipped = ConfigText(default="", fixed_size=False)
cfg.debug = ConfigYesNo(default=False)


def debug(text):
    if cfg.debug.value:
        print(f"[HeadE2] {text}")
