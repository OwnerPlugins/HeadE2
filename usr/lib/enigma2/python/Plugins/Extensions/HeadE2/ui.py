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
"""Skin pieces shared by every HeadE2 card screen, so all of them look the same."""
from . import theme as T
from .theme import FONT_REGULAR, FONT_SEMI, TEXT, TEXT_3, accent, accentImagePath, e2


def header():
    """Top bar: logo, screen title, mini TV in a frame with channel and programme, clock.

    Needs the screen's "Title" source (every Screen has it); the rest uses session sources.
    """
    a = e2(accent())
    return f"""
        <eLabel position="0,0" size="1920,290" backgroundColor="{e2(T.TOP)},{e2(T.BG)},vertical" zPosition="-1" />
        <ePixmap pixmap="{accentImagePath('logo')}" position="96,53" size="46,46" alphaTest="blend" scale="scale" />
        <ePixmap pixmap="{accentImagePath('wordmark')}" position="156,52" size="220,52" alphaTest="blend" scale="leftCenter" />
        <widget source="Title" render="Label" position="390,52" size="820,52" font="{FONT_SEMI};30" foregroundColor="{e2(TEXT)}" backgroundColor="{e2(T.BG)}" transparent="1" verticalAlignment="center" noWrap="1" zPosition="1" />
        <eLabel position="1232,26" size="304,178" backgroundColor="{e2(T.TRACK)}" cornerRadius="16" zPosition="1" />
        <widget source="session.VideoPicture" render="Pig" position="1240,34" size="288,162" backgroundColor="#FF000000" zPosition="2" />
        <widget source="global.CurrentTime" render="Label" position="1556,26" size="268,56" font="{FONT_SEMI};42" foregroundColor="{e2(TEXT)}" backgroundColor="{e2(T.BG)}" transparent="1" horizontalAlignment="right" zPosition="1">
            <convert type="ClockToText">Format:%H:%M</convert>
        </widget>
        <widget source="session.CurrentService" render="Label" position="1556,92" size="268,32" font="{FONT_SEMI};22" foregroundColor="{a}" backgroundColor="{e2(T.BG)}" transparent="1" horizontalAlignment="right" noWrap="1" zPosition="1">
            <convert type="ServiceName">Name</convert>
        </widget>
        <widget source="session.Event_Now" render="Label" position="1556,126" size="268,60" font="{FONT_REGULAR};19" foregroundColor="{e2(TEXT_3)}" backgroundColor="{e2(T.BG)}" transparent="1" horizontalAlignment="right" zPosition="1">
            <convert type="EventName">Name</convert>
        </widget>"""


KEY_COLORS = {
    "red": "#E5484D",
    "green": "#30A46C",
    "yellow": "#F5C343",
    "blue": "#3E7BFA"}


def footer(items, y=1032):
    """Key hints at the bottom: items = [(colour key or button name, text), ...].

    A colour key ('red', 'green', 'yellow', 'blue') draws a coloured dot, anything else is
    written as a button name (e.g. 'OK', 'EXIT') before the text.
    """
    from .theme import FONT_SEMI, MUTED
    parts = []
    x = 96
    for key, text in items:
        text = text.replace(
            "&",
            "&amp;").replace(
            "<",
            "&lt;").replace(
            '"',
            "&quot;")
        if key in KEY_COLORS:
            parts.append(
                f'<eLabel position="{x},{y + 11}" size="18,18" backgroundColor="{e2(KEY_COLORS[key])}" cornerRadius="9" zPosition="3" />')
            x += 28
        else:
            width = 14 * len(key) + 16
            parts.append(f'<eLabel text="{key}" position="{x},{y + 2}" size="{width},36" font="{FONT_SEMI};19" foregroundColor="{e2(TEXT)}" backgroundColor="{e2(T.TRACK)}" cornerRadius="8" horizontalAlignment="center" verticalAlignment="center" zPosition="3" />')
            x += width + 10
        width = 11 * len(text) + 10
        parts.append(f'<eLabel text="{text}" position="{x},{y}" size="{width},40" font="{FONT_REGULAR};20" foregroundColor="{e2(MUTED)}" backgroundColor="{e2(T.BG)}" transparent="1" verticalAlignment="center" noWrap="1" zPosition="3" />')
        x += width + 30
    return "\n\t\t".join(parts)


try:
    from Components.ScrollLabel import ScrollLabel as _ScrollLabel
except ImportError:  # Test harness.
    _ScrollLabel = object


class ScrollLabel(_ScrollLabel):
    """OpenATV's ScrollLabel gives the skin zPosition only to its inner text label: its own
    container stays at z 0, under the panels and fades of the screen, and the text is not
    seen.  This one puts the container at the skin zPosition too."""

    def applySkin(self, desktop, parent):
        result = _ScrollLabel.applySkin(self, desktop, parent)
        for attribute, value in self.skinAttributes or ():
            if attribute == "zPosition":
                try:
                    self.instance.setZPosition(int(value))
                except Exception:
                    pass
        return result
