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
"""HeadE2's own log: /tmp/HeadE2.log.

Written whatever the enigma2 log settings are, so there is always something to look at.  Every
line also goes to the enigma2 log (stdout).  log() and print_exc() always write; debug() only
with the HeadE2 setting 'Debug log' on.  The file is in memory (gone at the next boot) and is
started again when it grows past LOG_MAX.
"""
from time import strftime
from traceback import format_exc

LOG_FILE = "/tmp/HeadE2.log"
LOG_MAX = 512 * 1024


def _write(line):
    print(line)
    try:
        from os.path import getsize, exists
        mode = "w" if exists(LOG_FILE) and getsize(LOG_FILE) > LOG_MAX else "a"
        with open(LOG_FILE, mode) as fd:
            fd.write(f"{strftime('%Y-%m-%d %H:%M:%S')} {line}\n")
    except Exception:
        pass


def log(text):
    """A line in the HeadE2 log (and in the enigma2 log)."""
    text = str(text)
    _write(text if text.startswith("[HeadE2]") else f"[HeadE2] {text}")


def debugEnabled():
    try:
        from .settings import cfg
        return bool(cfg.debug.value)
    except Exception:
        return False


def debug(text):
    """A detail line, only with 'Debug log' on in the HeadE2 settings."""
    if debugEnabled():
        log(text)


def print_exc():
    """The current error with its traceback, in the HeadE2 log (same name as traceback's)."""
    trace = format_exc().rstrip()
    for line in trace.splitlines():
        _write(f"[HeadE2] {line}")
