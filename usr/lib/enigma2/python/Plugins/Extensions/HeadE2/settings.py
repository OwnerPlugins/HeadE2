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
	("green", _("Green"))
]

config.plugins.HeadE2 = ConfigSubsection()
cfg = config.plugins.HeadE2
cfg.enabled = ConfigYesNo(default=True)
cfg.menuKey = ConfigYesNo(default=True)  # MENU opens the HeadE2 home.
cfg.setupKey = ConfigYesNo(default=True)  # SETUP opens the settings as cards.
cfg.channelKey = ConfigYesNo(default=True)  # Every channel list key opens the HeadE2 channel browser.
cfg.pluginKey = ConfigYesNo(default=True)
cfg.guideKey = ConfigYesNo(default=True)  # EPG opens the HeadE2 guide.
cfg.infoKey = ConfigYesNo(default=True)  # INFO opens the HeadE2 programme details.
cfg.recordingsKey = ConfigYesNo(default=True)  # PVR / VIDEO opens the HeadE2 recordings.
cfg.timersKey = ConfigYesNo(default=True)  # TIMER opens the HeadE2 timers.
cfg.greenKey = ConfigYesNo(default=True)  # GREEN without subservices opens the HeadE2 timers / app grid.
cfg.setupSkin = ConfigYesNo(default=True)  # Settings pages with the HeadE2 look.
cfg.infobarSkin = ConfigYesNo(default=False)  # InfoBar with the HeadE2 look (experimental, needs a GUI restart).  # DIRECTORY / plugin key opens the HeadE2 app grid.
cfg.respectHotkeys = ConfigYesNo(default=True)  # Leave keys assigned in ButtonSetup to the user.
cfg.accent = ConfigSelection(default="blue", choices=ACCENT_CHOICES)
cfg.theme = ConfigSelection(default="night", choices=[("night", _("Night blue")), ("graphite", _("Graphite")), ("purple", _("Purple")), ("oled", _("OLED black"))])
cfg.selectionZoom = ConfigYesNo(default=True)
cfg.showLiveRow = ConfigYesNo(default=True)
cfg.liveRowCount = ConfigSelection(default="0", choices=[("0", _("All")), ("20", "20"), ("50", "50"), ("100", "100")])
cfg.tmdbEnabled = ConfigYesNo(default=True)  # Works only once an API key is set (settings or key file).
cfg.tmdbApiKey = ConfigText(default="", fixed_size=False)
cfg.tmdbLanguage = ConfigSelection(default="it-IT", choices=[("it-IT", "Italiano"), ("en-US", "English"), ("de-DE", "Deutsch"), ("fr-FR", "Français"), ("es-ES", "Español")])
cfg.tmdbCache = ConfigSelection(default="auto", choices=[("auto", _("Hard disk or USB (kept after a restart)")), ("tmp", _("Memory (/tmp, lost at restart)"))])
cfg.tmdbCacheSize = ConfigSelection(default="200", choices=[("50", "50 MB"), ("100", "100 MB"), ("200", "200 MB"), ("500", "500 MB"), ("1000", "1 GB")])
cfg.guideGenres = ConfigYesNo(default=True)  # Genre strip and key 0 filter in the guide.
cfg.recordingPosters = ConfigYesNo(default=True)  # TMDB posters on the recording cards.
cfg.showFavouritesRow = ConfigYesNo(default=True)  # Home row with the most watched channels.
cfg.showContinueRow = ConfigYesNo(default=True)  # Home row with recordings started and not finished.
cfg.reminderMinutes = ConfigSelection(default="2", choices=[("1", "1"), ("2", "2"), ("3", "3"), ("5", "5"), ("10", "10")])
cfg.reminders = ConfigText(default="", fixed_size=False)  # Saved HeadE2 reminders (JSON), see reminders.py.
cfg.debug = ConfigYesNo(default=False)


def debug(text):
	if cfg.debug.value:
		print(f"[HeadE2] {text}")
