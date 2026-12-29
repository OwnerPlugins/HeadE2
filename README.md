<h1 align="center">📺 HeadE2</h1>

<p align="center"><b>A smart TV interface for Enigma2.</b><br>
Home screen, channels, TV guide, recordings, weather and settings, all as cards, on top of the image you already use.</p>

<p align="center">
  <a href="https://github.com/OwnerPlugins/HeadE2"><img src="https://img.shields.io/badge/Version-0.1.5-blue.svg" alt="Version"></a>
  <a href="https://www.opena.tv"><img src="https://img.shields.io/badge/OpenATV-7.x%20%7C%208.x-ff6600.svg" alt="OpenATV"></a>
  <a href="https://openpli.org"><img src="https://img.shields.io/badge/OpenPLi-supported-1e88e5.svg" alt="OpenPLi"></a>
  <a href="https://www.egami-image.com"><img src="https://img.shields.io/badge/EGAMI-supported-6a1b9a.svg" alt="EGAMI"></a>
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
- **Channels and radio** as cards: bouquets, sub-bouquets, all channels, satellites and providers, programme on now with progress, picons, channel number by keys, CH+/CH− between bouquets, BLUE from TV to radio. EXIT back to TV, RED up to the bouquets.
- **TV guide**: channels × two hours grid, now line, detail panel with poster, record and watch keys, previous / next day, coloured genre strips with a genre filter (key 0).
- **Programme details**: backdrop, poster, year, genres, vote, seasons, director and cast from TMDB, and the next broadcasts of the same title on any channel; BLUE shows the TMDB plot. Watch, Record, Reminder. INFO opens it from the TV, the home rows, the channel cards and the guide.
- **Reminders**: a HeadE2 notice a few minutes before the programme starts; OK switches to the channel. Nothing changes channel by itself.
- **Search**: channels by name and programmes in the EPG, with the virtual keyboard.
- **Recordings**: folders and recordings as cards with TMDB posters and how much you watched; plays from where you stopped.
- **Timers**: record timers and reminders as cards with a coloured state.
- **Weather** (OAWeather): now, six days and the forecast hour by hour, for MSN, Open-Meteo and OpenWeatherMap.
- **Apps and plugins** as a grid, **quick settings** panel (audio, subtitles, aspect, sleep timer, record now), every **settings page** of the image as cards.
- **HeadE2 InfoBar** (experimental): poster, programme now and next with progress, video format, audio, tuner, signal, encryption, recording badge, weather and clock.
- **HeadE2 look for the screens of the image**: settings pages (also the skin settings), audio tracks and subtitles, messages and questions, choice lists, the 'please wait' bar, volume, mute, pause / fast forward, and the system screens (information, tuner, scans, signal finder, network, devices, plugin management, software update, flashing, backups, multiboot, timers, softcam, quick launch menu, EPG import...). It works with any skin: each group of screens can be left with the skin's look.
- **Online update**: the About screen checks GitHub and installs the new version (GREEN); a minute after boot HeadE2 also asks by itself when there is one.
- **Help** card with the whole user guide, **About** with credits.
- Themes: Night blue, OLED black and Light in the plugin; Christmas, New Year, Valentine's Day, Carnival, Easter, Halloween, Red, Purple and Graphite to download from the settings (see [Themes](#themes)). Six accent colours (blue, orange, magenta, green, red, gold).
- HD, FHD and WQHD: screens are drawn at 1920×1080 and scaled by Enigma2.
- Languages: English, Italian, German, French, Spanish, Portuguese and more (gettext).

## What's new in 0.1.5

- One plugin for OpenATV, OpenPLi and EGAMI: HeadE2 finds the image by itself (card lists, menus, keys and EPG screens for each image).
- Weather: hour-by-hour row for 24 hours (DOWN / UP between days and hours); the weather settings and favourites take the HeadE2 look.
- Programme information: CH+ / CH- show the next / previous programme of the channel.
- Card lists wrap around (LEFT on the first card goes to the last) on every image.
- More screens with the HeadE2 look: channel history (RECALL), tuner choice, scan help notes; on OpenPLi also the EPG lists and the graphical EPG.
- EGAMI: EPG and INFO keys follow the image's keymap; the softcam list in the BLUE panel keeps its size.
- Smoother screens on OpenPLi: with python3-pillow installed, the shades are blended into the background picture once, so the home, the programme page and the second info bar no longer flicker when they redraw.

## What's new in 0.1.4

- Themes to download: **HeadE2 settings › YELLOW (Themes)**, with preview; install, use, update and remove. They live outside the plugin and stay when HeadE2 is updated.
- New theme **Halloween**: bats flying by the moon, a cobweb and a jack-o'-lantern with a flickering candle on the home.
- New themes **New Year** (fireworks, sparkles and streamers, a firework bursting on the home), **Valentine's Day** (hearts floating up, a branch of hearts, a heart beating on the home), **Carnival** (confetti, streamers, a sparkling Venetian mask) and **Easter** (flowers and little eggs, a blossoming branch, a decorated egg that wobbles).
- Christmas, Red, Purple and Graphite are now downloads: the plugin is about half the size. Whoever uses one of them gets it back by itself a minute after the update.
- In the HeadE2 settings: YELLOW themes, BLUE about, INFO help.
- Debug log: the InfoBar of the image (to support new images).

## What's new in 0.1.3

- System screens with the HeadE2 look on any skin: they are made from OpenATV's own screens, with all coloured keys and labels; fonts sized like the HeadE2 pages.
- More screens: plugin browser and plugin / package management, quick launch menu, skin settings (`<skin> - Setup`), extensions list (long BLUE), 'please wait' bar, softcam settings with ECM info, EPG import sources and log, logs, task list and more.
- Messages with the type icon (question, info, warning, error).
- Settings: each group of system screens (settings pages, information, network, devices, software, tuners, timers, softcam, plugins, other) can keep the skin's look; volume and pause signs have their own switch.
- BLUE in the home opens the classic menu with the skin's look.
- Settings pages show the yellow and blue keys too (for example EPG import › BLUE sources).
- Plugin management: screen no longer black after the 'please wait' bar.
- Information pages: the two columns no longer overlap.
- Works on OpenATV 7.x too (no 'plugin not available' message).
- HeadE2 log in `/tmp/HeadE2.log` (see [Log](#log)).

## What's new in 0.1.2

- Three new themes (Red, Light, Christmas) and two accents (red, gold); text colours follow the theme.
- HeadE2 InfoBar: larger poster, weather and clock, technical data of the channel.
- HeadE2 look for the audio track screen, dialogs, volume, mute, pause, and for the system screens of the image.
- Channel list: EXIT back to TV, RED up to the bouquets (setting for the old behaviour); progress bar on the channel cards.
- Programme details: BLUE shows the TMDB plot; INFO also works on the home rows and in the guide.
- Online update from GitHub (About screen and a question at startup).
- Missing images fixed (HeadE2 card in the home), translations completed.

## Screenshots

| Home | Home: shortcuts and rows |
|:---:|:---:|
| <img src="screen/home.jpeg" width="420"> | <img src="screen/home2.jpeg" width="420"> |
| **Channels** (progress on every card) | **Bouquets** |
| <img src="screen/channellist.jpg" width="420"> | <img src="screen/bouquet.jpeg" width="420"> |
| **TV guide** | **Programme details (TMDB)** |
| <img src="screen/epgguide.jpeg" width="420"> | <img src="screen/tmdb.jpg" width="420"> |
| **Search** | **Recordings** |
| <img src="screen/cerca.jpeg" width="420"> | <img src="screen/pvr.jpeg" width="420"> |
| **Weather** | **Apps and plugins** |
| <img src="screen/weather.jpeg" width="420"> | <img src="screen/browserplugins.jpeg" width="420"> |
| **Quick settings** | **Settings as cards** |
| <img src="screen/rapide.jpeg" width="420"> | <img src="screen/setup.jpeg" width="420"> |
| **Information** | **Power menu** |
| <img src="screen/info.jpeg" width="420"> | <img src="screen/power.jpeg" width="420"> |
| **HeadE2 settings** | **Help** |
| <img src="screen/Heade2.jpeg" width="420"> | <img src="screen/help.png" width="420"> |
| **About** | **Channels (first version)** |
| <img src="screen/about_preview.png" width="420"> | <img src="screen/listacanali.jpeg" width="420"> |

## Themes

**HeadE2 settings › Theme / Accent colour**: three themes are in the plugin (Night blue, OLED black, Light), the others are downloaded with **HeadE2 settings › YELLOW (Themes)**: the list of the [`themes`](themes) folder of this repository, with a preview; OK installs or updates, GREEN uses, YELLOW removes. Downloaded themes are kept in `/usr/share/enigma2/HeadE2/themes` (they stay when HeadE2 is updated), so the plugin stays light.

| Christmas | New Year |
|:---:|:---:|
| <img src="themes/christmas.png" width="420"> | <img src="themes/newyear.png" width="420"> |
| **Valentine's Day** | **Carnival** |
| <img src="themes/valentine.png" width="420"> | <img src="themes/carnival.png" width="420"> |
| **Easter** | **Halloween** |
| <img src="themes/easter.png" width="420"> | <img src="themes/halloween.png" width="420"> |
| **Red** | **Purple** |
| <img src="themes/red.png" width="420"> | <img src="themes/purple.png" width="420"> |
| **Graphite** | |
| <img src="themes/graphite.png" width="420"> | |

### Christmas (download)

Pine green, red channel cards, falling snow, a blinking string of lights and a small tree on the home.

| Home | InfoBar |
|:---:|:---:|
| <img src="screen/home_natale.jpg" width="420"> | <img src="screen/infobarnatale.jpg" width="420"> |

### Light

White panels and dark text, for bright rooms.

| Home | Channels |
|:---:|:---:|
| <img src="screen/home%20white.jpg" width="420"> | <img src="screen/lista%20canali%20white.jpg" width="420"> |
| **Programme details (TMDB)** | **Weather** |
| <img src="screen/tmdbWhite.jpg" width="420"> | <img src="screen/meteow.jpg" width="420"> |
| **InfoBar** | **Second InfoBar** |
| <img src="screen/infobarw.jpg" width="420"> | <img src="screen/secondinfobarw.jpg" width="420"> |

## Installation

From the receiver's telnet / SSH console:

```sh
wget -q --no-check-certificate "https://raw.githubusercontent.com/OwnerPlugins/HeadE2/main/installer.sh" -O - | /bin/sh
```

or install the `.ipk` from the [upload feed](https://github.com/OwnerPlugins/upload) / LinuxsatPanel. Then restart the GUI.

**Requirements**: OpenATV 7.x or 8.x, OpenPLi or EGAMI (Python 3): one plugin for all three. Optional: [OAWeather](https://github.com/oe-alliance/OAWeather) (or the Weather plugin (MSN) on OpenPLi) for the weather, an internet connection for TMDB pictures and cast.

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
| AUDIO | Audio tracks and subtitles (HeadE2 look) |
| GREEN | HeadE2 timers or apps, as chosen in OpenATV (Setup › Usage › green key) |

Every HeadE2 screen shows its keys at the bottom, and the **Help** card explains each screen. HeadE2 functions can be assigned to any key in **Menu › Setup › System › Hotkeys** (HeadE2 home, guide, channels, radio, search, recordings, timers, apps, weather, programme details, quick settings, help).

## Settings

**Menu › Setup › System › HeadE2**, the HeadE2 card in the home, or Plugins › HeadE2:

- HeadE2 on / off, and each key on its own (MENU, SETUP, channel list, EPG, INFO, PVR, TIMER, plugin key, GREEN), respecting the hotkeys you already set.
- Theme, accent colour, settings pages with the HeadE2 look, audio track / subtitle screen with the HeadE2 look.
- Experimental HeadE2 InfoBar: poster, programme now and next, progress, video format (resolution, fps, aspect, codec, HDR), audio track, tuner and transponder, signal (SNR, dB, AGC), encryption (CA system and CAID), recording badge.
- EXIT in the channel list: back to TV (default) or up one level.
- Dialogs with the HeadE2 look: messages and questions, choice lists (also the extensions list on long BLUE), text input, the 'please wait' bar. Volume, mute and pause / fast forward signs: own switch.
- System screens with the HeadE2 look: information, hotkeys, input devices, language, tuner, scans, signal finder, plugin management, software update, online flash, image backup, multiboot, settings backup, network and mounts, devices, timers, softcam, scripts. Each group can keep the skin's look.
- Classic menu with the skin's look: BLUE in the home opens the image's menu and its screens as the skin draws them.
- Debug log (see [Log](#log)).
- Home rows (On now, Favourites, Continue watching), genre colours in the guide, reminder notice time.
- TMDB: posters and backdrops, posters on recordings, language, your own API key (see [TMDB key](#tmdb-key)), image cache on hard disk / USB with a size limit.

## Log

HeadE2 always writes its own log in `/tmp/HeadE2.log` (also in the enigma2 log): start line with version, image and skin, the screens with the HeadE2 look, errors. With **HeadE2 settings › Debug log** on it also writes every screen that opens (name, module, look). When something looks wrong, send that file:

```sh
cat /tmp/HeadE2.log
```

## Translations

Strings are in English in the code and translated with gettext (`locale/`). The **Update Translations** workflow (Actions) updates the catalogues, applies the hand-made translations (Italian, German, French, Spanish, Portuguese) and fills the rest online, keeping product names such as HeadE2 and TMDB untouched. Translations made by hand are welcome: open a pull request with the `.po` file of your language.

## Credits

- Created by **Lululla**.
- Programme images and data: [TMDB](https://www.themoviedb.org). This product uses the TMDB API but is not endorsed or certified by TMDB.
- Weather: OAWeather.
- Font: [Inter](https://rsms.me/inter/) by Rasmus Andersson (SIL Open Font License).

If you like HeadE2 you can offer a coffee ☕ to the developer: [PayPal](https://www.paypal.com/paypalme/belfagor2005) · [Ko-fi](https://ko-fi.com/lululla) (QR codes in the About screen).

## License

HeadE2 is free software, released under the [GNU General Public License v3](LICENSE).
