# HeadE2 0.1.0 – First Test Release

Smart TV-style interface for OpenATV 8.x (Python 3). Skins are designed at 1920×1080 and automatically scaled by Enigma2 for HD (1280×720) and WQHD (2560×1440) resolutions.

## Features

- Startup behavior remains unchanged: the receiver boots directly to the currently selected channel.
- Press **MENU** to open the HeadE2 home screen, featuring the currently playing program (picon, title, start/end times, progress bar, plot, and next program), tiles, and an "On Now" row displaying channels from the current bouquet.
- On the home screen: use the arrow keys to navigate, up/down to move between tiles and channels, **OK** to open, **BLUE** to access the classic menu, and **EXIT** or **MENU** to return to Live TV.
- Settings, Information, Full Menu, and Shutdown are displayed as card grids, following each level of `menu.xml`.
- **Apps & Plugins** (including the plugin/directory button): displays a grid of installed plugins. Press **YELLOW** to open the classic plugin browser to download or remove plugins.
- Weather: uses OAWeather if installed.
- TMDB posters and backgrounds: optional features requiring an internet connection and a free TMDB API key.

## Settings

Go to **Plugins > HeadE2**, or **Menu > Settings > Usage & Interface > HeadE2**.

From there, you can completely disable HeadE2 and restore the standard OpenATV key behavior.

## Logs

If something goes wrong, please provide the contents of `/home/root/logs/` (Enigma2 debug logs) along with any available crash log.

When **Debug Logging** is enabled, HeadE2 writes log entries starting with `[HeadE2]`.

## Licenses

Code licensed under GPLv2.

Inter font licensed under the SIL Open Font License 1.1 (`fonts/LICENSE-Inter.txt`).