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
"""Actions shared by the HeadE2 screens: timers and zapping."""
from .log import print_exc

from enigma import eServiceReference

from Screens.MessageBox import MessageBox

from . import _
from .data import serviceEvent


def addTimer(session, refString, event, zap=False, callback=None):
    """Opens the OpenATV timer editor prefilled with the event; saves it with conflict handling.

    zap=True creates a reminder (zap timer) instead of a recording.
    """
    try:
        from RecordTimer import RecordTimerEntry
        from ServiceReference import ServiceReference
        from Components.UsageConfig import preferredTimerPath
        from .compat import parseEvent, timerEditScreen
        RecordTimerEdit = timerEditScreen()
    except Exception:
        print_exc()
        return
    epgEvent = serviceEvent(refString, event)
    if epgEvent is None:
        session.open(
            MessageBox,
            _("Programme not found in the guide, the timer cannot be created."),
            MessageBox.TYPE_ERROR,
            timeout=6)
        return
    entry = RecordTimerEntry(
        ServiceReference(
            eServiceReference(refString)),
        *
        parseEvent(
            epgEvent,
            zap),
        checkOldTimers=True,
        dirname=preferredTimerPath(),
        justplay=zap)

    def edited(answer):
        if answer and answer[0]:
            saveTimer(session, answer[1], callback)
        elif callback:
            callback(False)
    session.openWithCallback(edited, RecordTimerEdit, entry)


def saveTimer(session, entry, callback=None):
    """Same conflict handling as the OpenATV EPG (simple margin conflicts are trimmed)."""
    try:
        recordTimer = session.nav.RecordTimer
        conflicts = recordTimer.record(entry)
        if conflicts is not None:
            for timer in conflicts:
                if timer.setAutoincreaseEnd(entry):
                    recordTimer.timeChanged(timer)
            conflicts = recordTimer.record(entry)
        if conflicts is not None:
            from Screens.TimerEdit import TimerSanityConflict

            def resolved(answer):
                if answer and answer[0]:
                    saveTimer(session, answer[1], callback)
                elif callback:
                    callback(False)
            session.openWithCallback(resolved, TimerSanityConflict, conflicts)
            return
        if callback:
            callback(True)
    except Exception:
        print_exc()
        if callback:
            callback(False)


def timerFor(session, refString, event):
    """The timer already set for this event, or None."""
    try:
        compare = eServiceReference(refString).toCompareString()
        for timer in session.nav.RecordTimer.timer_list + \
                session.nav.RecordTimer.processed_timers:
            if timer.service_ref.ref.toCompareString() == compare and timer.begin <= event.begin + \
                    60 and timer.end >= event.end - 60:
                return timer
    except Exception:
        print_exc()
    return None


def removeTimer(session, timer, callback=None):
    def answered(confirmed):
        if confirmed:
            try:
                timer.afterEvent = 0
                session.nav.RecordTimer.removeEntry(timer)
            except Exception:
                print_exc()
        if callback:
            callback(confirmed)
    session.openWithCallback(
        answered,
        MessageBox,
        _("Delete the timer '%s'?") %
        timer.name,
        MessageBox.TYPE_YESNO,
        default=False)


def zapToService(infobar, refString):
    """Zaps inside the current bouquet when possible, so CH+/CH- keep working."""
    try:
        from .channels import isRadioRef, setListMode
        ref = eServiceReference(refString)
        servicelist = infobar.servicelist
        # A radio channel from the TV list (or back).
        setListMode(servicelist, isRadioRef(ref))
        infobar.selectAndStartService(ref, servicelist.getRoot())
        return True
    except Exception:
        print_exc()
        try:
            infobar.session.nav.playService(eServiceReference(refString))
            return True
        except Exception:
            print_exc()
    return False


def playMovie(infobar, ref):
    """Starts a recording or a video file through the info bar.  OpenATV's movieSelected has
    fromMovieSelection (False: not opened from the movie list); OpenPLi's takes the service only."""
    try:
        from inspect import signature
        extra = "fromMovieSelection" in signature(
            infobar.movieSelected).parameters
    except (TypeError, ValueError):
        extra = False
    if extra:
        infobar.movieSelected(ref, fromMovieSelection=False)
    else:
        infobar.movieSelected(ref)


def runResult(infobar, result):
    """Runs what a HeadE2 screen asked for once it has closed.

    Opening a screen while another one is still closing crashes enigma2
    ('returnValue' error), so screens close with a result and the opener runs it.
    """
    if not result or infobar is None:
        return
    try:
        if isinstance(result, tuple) and result[0] == "play":
            infobar.lastservice = infobar.session.nav.getCurrentlyPlayingServiceOrGroup()
            playMovie(infobar, result[1])
        elif result == "classicMovies":
            from .hooks import hookManager
            hookManager.callOriginalMethod("showMovies")
        elif result == "classicTimers":
            from .hooks import hookManager
            hookManager.callOriginalMethod("openTimerList")
        elif result == "record":
            infobar.instantRecord()
    except Exception:
        print_exc()
