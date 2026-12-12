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
cfg.dialogSkin = ConfigYesNo(default=True)
# Messages, choices, input and the 'please wait' bar with the HeadE2 look.
# Volume, mute and pause / fast forward signs with the HeadE2 look.
cfg.osdSkin = ConfigYesNo(default=True)
# Other screens of the image (information, tuner, scans, network, devices, software...).
cfg.systemSkin = ConfigYesNo(default=True)
# Groups of system screens, each can keep the skin's look (skins.GROUPS).
for _group in ("settings", "information", "network", "devices", "software", "tuner", "timers", "softcam", "plugins", "other"):
    setattr(cfg, "skin" + _group.capitalize(), ConfigYesNo(default=True))
del _group
# The classic menu (BLUE in the HeadE2 home) and what it opens keep the skin's look.
cfg.classicMenuOriginal = ConfigYesNo(default=True)
# Leave keys assigned in ButtonSetup to the user.
cfg.respectHotkeys = ConfigYesNo(default=True)
cfg.accent = ConfigSelection(default="blue", choices=ACCENT_CHOICES)
BUILTIN_THEME_CHOICES = [
    ("night", _("Night blue")),
    ("oled", _("OLED black")),
    ("light", _("Light"))]


def themeChoices():
    """The built-in themes and the ones downloaded (themes.py)."""
    from .themes import installedThemes, themeTitle
    builtin = {key for key, _text in BUILTIN_THEME_CHOICES}
    return BUILTIN_THEME_CHOICES + [(key, themeTitle(info)) for key, info in installedThemes().items() if key not in builtin]


def updateThemeChoices():
    """After installing or removing a theme: the Theme setting lists the themes there are (a
    removed theme in use goes back to Night blue)."""
    value = cfg.theme.value
    choices = themeChoices()
    cfg.theme.setChoices(choices, default="night")
    cfg.theme.value = value if value in [key for key, _text in choices] else "night"
    cfg.theme.save()


cfg.theme = ConfigSelection(default="night", choices=themeChoices())
cfg.selectionZoom = ConfigYesNo(default=True)
cfg.showLiveRow = ConfigYesNo(default=True)
cfg.liveRowCount = ConfigSelection(
    default="0", choices=[
        ("0", _("All")), ("20", "20"), ("50", "50"), ("100", "100")])
# Uses the included key, or your own (settings or key file).
cfg.tmdbEnabled = ConfigYesNo(default=True)
cfg.tmdbApiKey = ConfigText(default="", fixed_size=False)
# Languages of the TMDB translations (ISO 639-1 language - ISO 3166-1 country).
# "auto": the language of the receiver.
TMDB_LANGUAGES = [
        ("af-ZA", "Afrikaans"),
        ("ar-AE", "العربية (الإمارات)"),
        ("ar-SA", "العربية"),
        ("be-BY", "Беларуская"),
        ("bg-BG", "Български"),
        ("bn-BD", "বাংলা"),
        ("ca-ES", "Català"),
        ("cs-CZ", "Čeština"),
        ("cy-GB", "Cymraeg"),
        ("da-DK", "Dansk"),
        ("de-AT", "Deutsch (Österreich)"),
        ("de-CH", "Deutsch (Schweiz)"),
        ("de-DE", "Deutsch"),
        ("el-GR", "Ελληνικά"),
        ("en-AU", "English (Australia)"),
        ("en-CA", "English (Canada)"),
        ("en-GB", "English (UK)"),
        ("en-IE", "English (Ireland)"),
        ("en-NZ", "English (New Zealand)"),
        ("en-US", "English (US)"),
        ("eo-EO", "Esperanto"),
        ("es-ES", "Español"),
        ("es-MX", "Español (México)"),
        ("et-EE", "Eesti"),
        ("eu-ES", "Euskara"),
        ("fa-IR", "فارسی"),
        ("fi-FI", "Suomi"),
        ("fr-CA", "Français (Canada)"),
        ("fr-FR", "Français"),
        ("ga-IE", "Gaeilge"),
        ("gd-GB", "Gàidhlig"),
        ("gl-ES", "Galego"),
        ("he-IL", "עברית"),
        ("hi-IN", "हिन्दी"),
        ("hr-HR", "Hrvatski"),
        ("hu-HU", "Magyar"),
        ("id-ID", "Bahasa Indonesia"),
        ("it-IT", "Italiano"),
        ("ja-JP", "日本語"),
        ("ka-GE", "ქართული"),
        ("kk-KZ", "Қазақ"),
        ("kn-IN", "ಕನ್ನಡ"),
        ("ko-KR", "한국어"),
        ("ky-KG", "Кыргызча"),
        ("lt-LT", "Lietuvių"),
        ("lv-LV", "Latviešu"),
        ("ml-IN", "മലയാളം"),
        ("mr-IN", "मराठी"),
        ("ms-MY", "Bahasa Melayu"),
        ("ms-SG", "Bahasa Melayu (Singapura)"),
        ("nb-NO", "Norsk bokmål"),
        ("nl-BE", "Nederlands (België)"),
        ("nl-NL", "Nederlands"),
        ("no-NO", "Norsk"),
        ("pa-IN", "ਪੰਜਾਬੀ"),
        ("pl-PL", "Polski"),
        ("pt-BR", "Português (Brasil)"),
        ("pt-PT", "Português"),
        ("ro-RO", "Română"),
        ("ru-RU", "Русский"),
        ("si-LK", "සිංහල"),
        ("sk-SK", "Slovenčina"),
        ("sl-SI", "Slovenščina"),
        ("sq-AL", "Shqip"),
        ("sr-RS", "Српски"),
        ("sv-SE", "Svenska"),
        ("ta-IN", "தமிழ்"),
        ("te-IN", "తెలుగు"),
        ("th-TH", "ไทย"),
        ("tl-PH", "Tagalog"),
        ("tr-TR", "Türkçe"),
        ("uk-UA", "Українська"),
        ("vi-VN", "Tiếng Việt"),
        ("zh-CN", "中文 (简体)"),
        ("zh-HK", "中文 (香港)"),
        ("zh-SG", "中文 (新加坡)"),
        ("zh-TW", "中文 (繁體)"),
        ("zu-ZA", "isiZulu"),
]
cfg.tmdbLanguage = ConfigSelection(
    default="auto",
    choices=[("auto", _("Same as the receiver"))] + TMDB_LANGUAGES)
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
    from .log import debug as logDebug
    logDebug(text)
