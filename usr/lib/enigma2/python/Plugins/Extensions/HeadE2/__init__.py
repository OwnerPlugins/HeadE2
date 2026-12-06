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
import gettext
from os.path import dirname

from Components.Language import language
from Tools.Directories import SCOPE_PLUGINS, resolveFilename

__author__ = "Lululla"
__license__ = "GPLv3"
__version__ = "0.1.0"  # read by the release workflow: keep it a plain string

PLUGIN_NAME = "HeadE2"
PLUGIN_PATH = dirname(__file__)
PLUGIN_VERSION = __version__

PluginLanguageDomain = "HeadE2"
PluginLanguagePath = "Extensions/HeadE2/locale"


def localeInit():
    gettext.bindtextdomain(
        PluginLanguageDomain,
        resolveFilename(
            SCOPE_PLUGINS,
            PluginLanguagePath))


def _(text):
    """Plugin catalogue first, then enigma2's own (common words are already translated there)."""
    translated = gettext.dgettext(PluginLanguageDomain, text)
    return translated if translated != text else gettext.gettext(text)


localeInit()
language.addCallback(localeInit)
