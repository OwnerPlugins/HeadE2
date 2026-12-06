<h1 align="center">📺 HeadE2</h1>

<p align="center"><b>A smart TV interface for Enigma2.</b><br>
Home screen, channels, TV guide, recordings, weather and settings, all as cards, on top of the image you already use.</p>

<p align="center">
  <a href="https://github.com/OwnerPlugins/HeadE2"><img src="https://img.shields.io/badge/Version-0.1.1-blue.svg" alt="Version"></a>
  <a href="https://www.opena.tv"><img src="https://img.shields.io/badge/OpenATV-7.x%20%7C%208.x-ff6600.svg" alt="OpenATV"></a>
  <a href="https://www.python.org"><img src="https://img.shields.io/badge/Python-3-blue.svg" alt="Python 3"></a>
  <a href="https://www.gnu.org/licenses/gpl-3.0.html"><img src="https://img.shields.io/badge/License-GPLv3-blue.svg" alt="GPLv3"></a>
  <a href="https://github.com/OwnerPlugins/HeadE2/actions/workflows/flake8.yml"><img src="https://github.com/OwnerPlugins/HeadE2/actions/workflows/flake8.yml/badge.svg" alt="PEP8"></a>
</p>

<p align="center"><img src="screen/home.jpeg" width="860" alt="HeadE2 home"></p>

## What it is

HeadE2 turns an Enigma2 receiver into a modern smart TV. The box starts on TV as always; **MENU** opens the HeadE2 home, and from there every part of the receiver opens as cards: channels and radio, a grid TV guide, programme details with posters and cast, recordings, timers, weather, search, apps and every settings page.

HeadE2 is not a skin. It works with the skin you have and opens its own screens where OpenATV would open the classic ones, with the keys and hotkeys of your image. It can be switched off at any time: every key then goes back to standard OpenATV.

## Features

- **Home**: the channel on now with programme, progress, plot, TMDB poster and backdrop, clock, date and weather. Under the cards, three rows: **On now** (the bouquet), **Favourites** (the channels you watch the most, learned by itself) and **Continue watching** (recordings started and not finished).
- **Channels and radio** as cards: bouquets, sub-bouquets, all channels, satellites and providers, programme on now with progress, picons, channel number by keys, CH+/CH− between bouquets, BLUE from TV to radio.
- **TV guide**: channels × two hours grid, now line, detail panel with poster, record and watch keys, previous / next day, coloured genre strips with a genre filter (key 0).
- **Programme details**: backdrop, poster, year, genres, vote, seasons, director and cast from TMDB, and the next broadcasts of the same title on any channel. Watch, Record, Reminder.
- **Reminders**: a HeadE2 notice a few minutes before the programme starts; OK switches to the channel. Nothing changes channel by itself.
- **Search**: channels by name and programmes in the EPG, with the virtual keyboard.
- **Recordings**: folders and recordings as cards with TMDB posters and how much you watched; plays from where you stopped.
- **Timers**: record timers and reminders as cards with a coloured state.
- **Weather** (OAWeather): now, six days and the forecast hour by hour, for MSN, Open-Meteo and OpenWeatherMap.
- **Apps and plugins** as a grid, **quick settings** panel (audio, subtitles, aspect, sleep timer, record now), every **settings page** of the image as cards.
- **Help** card with the whole user guide, **About** with credits.
- Themes (Night blue, Graphite, Purple, OLED black) and four accent colours.
- HD, FHD and WQHD: screens are drawn at 1920×1080 and scaled by Enigma2.
- Languages: English, Italian, German, French, Spanish, Portuguese and more (gettext).

## Screenshots

| Home | Home: shortcuts and rows |
|:---:|:---:|
| <img src="screen/home.jpeg" width="420"> | <img src="screen/home2.jpeg" width="420"> |
| **Channels** | **Bouquets** |
| <img src="screen/listacanali.jpeg" width="420"> | <img src="screen/bouquet.jpeg" width="420"> |
| **TV guide** | **Search** |
| <img src="screen/epgguide.jpeg" width="420"> | <img src="screen/cerca.jpeg" width="420"> |
| **Recordings** | **Weather** |
| <img src="screen/pvr.jpeg" width="420"> | <img src="screen/weather.jpeg" width="420"> |
| **Apps and plugins** | **Quick settings** |
| <img src="screen/browserplugins.jpeg" width="420"> | <img src="screen/rapide.jpeg" width="420"> |
| **Settings as cards** | **Information** |
| <img src="screen/setup.jpeg" width="420"> | <img src="screen/info.jpeg" width="420"> |
| **Power menu** | **HeadE2 settings** |
| <img src="screen/power.jpeg" width="420"> | <img src="screen/Heade2.jpeg" width="420"> |
| **Help** | **About** |
| <img src="screen/help.png" width="420"> | <img src="screen/about_preview.png" width="420"> |

## Installation

From the receiver's telnet / SSH console:

```sh
wget -q --no-check-certificate "https://raw.githubusercontent.com/OwnerPlugins/HeadE2/main/installer.sh" -O - | /bin/sh
```

or install the `.ipk` from the [upload feed](https://github.com/OwnerPlugins/upload) / LinuxsatPanel. Then restart the GUI.

**Requirements**: OpenATV 7.x or 8.x (Python 3). Optional: [OAWeather](https://github.com/oe-alliance/OAWeather) for the weather, an internet connection for TMDB pictures and cast.

### TMDB key

Posters, backdrops and cast work right away with the key included in the plugin. If you prefer your own key (free), create it on [themoviedb.org](https://www.themoviedb.org/settings/api) › Settings › API and copy the v3 **API Key**, then either:

- type it in **HeadE2 settings › TMDB API key (v3)**, or
- put it, alone on the first line, in the file `/etc/enigma2/HeadE2/tmdb.key` (easier than typing it with the remote).

Your own key always takes priority over the included one.

## Keys

| Key | HeadE2 |
|---|---|
| MENU | HeadE2 home (BLUE in the home: classic menu) |
| OK / list keys | Channels as cards (YELLOW: classic list to edit bouquets) |
| EPG | TV guide |
| INFO | Programme details |
| PVR / VIDEO | Recordings |
| TIMER | Timers and reminders |
| Plugin key | Apps and plugins |
| RADIO | Radio channels |
| GREEN | HeadE2 timers or apps, as chosen in OpenATV (Setup › Usage › green key) |

Every HeadE2 screen shows its keys at the bottom, and the **Help** card explains each screen. HeadE2 functions can be assigned to any key in **Menu › Setup › System › Hotkeys** (HeadE2 home, guide, channels, radio, search, recordings, timers, apps, weather, programme details, quick settings, help).

## Settings

**Menu › Setup › System › HeadE2**, the HeadE2 card in the home, or Plugins › HeadE2:

- HeadE2 on / off, and each key on its own (MENU, SETUP, channel list, EPG, INFO, PVR, TIMER, plugin key, GREEN), respecting the hotkeys you already set.
- Theme, accent colour, settings pages with the HeadE2 look, experimental HeadE2 InfoBar.
- Home rows (On now, Favourites, Continue watching), genre colours in the guide, reminder notice time.
- TMDB: posters and backdrops, posters on recordings, language, your own API key (see [TMDB key](#tmdb-key)), image cache on hard disk / USB with a size limit.

## Translations

Strings are in English in the code and translated with gettext (`locale/`). `update_translations.py` updates the catalogues; with `TRANSLATE_ONLINE=1` it fills the missing translations (product names such as HeadE2 and TMDB are protected). Translations made by hand are welcome: open a pull request with the `.po` file of your language.

## Credits

- Created by **Lululla**.
- Programme images and data: [TMDB](https://www.themoviedb.org). This product uses the TMDB API but is not endorsed or certified by TMDB.
- Weather: OAWeather.
- Font: [Inter](https://rsms.me/inter/) by Rasmus Andersson (SIL Open Font License).

If you like HeadE2 you can offer a coffee ☕ to the developer: [PayPal](https://www.paypal.com/paypalme/belfagor2005) · [Ko-fi](https://ko-fi.com/lululla) (QR codes in the About screen).

## License

HeadE2 is free software, released under the [GNU General Public License v3](LICENSE).
