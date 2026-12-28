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
"""About HeadE2: version, credits and the two QR codes to offer a coffee."""
from Components.ActionMap import ActionMap
from Components.Label import Label
from Screens.Screen import Screen

from .compat import fixSkin
from . import PLUGIN_VERSION, _
from . import theme as T
from .home import resolutionName
from .theme import FONT_BOLD, FONT_REGULAR, FONT_SEMI, accent, accentImagePath, e2, imagePath, registerFonts
from .ui import footer, header
from .update import GITHUB_REPO, UPDATES_PAUSED, checkVersion, isNewer, startUpdate

DONATIONS = (("PayPal", "qr_paypal"), ("Ko-fi", "qr_kofi"))


def buildSkin():
    T.applyTheme()
    a = e2(accent())
    # QR codes are drawn 1:1 on every resolution, so they stay sharp to scan.
    res = resolutionName()
    keys = footer([("OK", _("close"))] +
                  ([] if UPDATES_PAUSED else [("green", _("Check for updates"))]))
    qrs = ""
    for index, (_name, image) in enumerate(DONATIONS):
        x = 1162 + index * 330
        qrs += f"""
        <ePixmap pixmap="{imagePath(f'{image}_{res}.png')}" position="{x},430" size="290,290" alphaTest="blend" scale="scale" zPosition="1" />
        <widget name="qr{index}" position="{x},730" size="290,40" font="{FONT_SEMI};26" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.PANEL)}" transparent="1" horizontalAlignment="center" zPosition="1" />"""
    return f"""
    <screen name="HeadE2About" position="0,0" size="1920,1080" flags="wfNoBorder" backgroundColor="{e2(T.BG)}" resolution="1920,1080">
        {header()}
        <eLabel position="80,236" size="1000,770" backgroundColor="{e2(T.PANEL)}" cornerRadius="24" />
        <ePixmap pixmap="{accentImagePath('logo')}" position="120,276" size="92,92" alphaTest="blend" scale="scale" zPosition="1" />
        <ePixmap pixmap="{accentImagePath('wordmark')}" position="232,280" size="400,84" alphaTest="blend" scale="leftCenter" zPosition="1" />
        <widget name="version" position="120,390" size="920,40" font="{FONT_SEMI};28" foregroundColor="{a}" backgroundColor="{e2(T.PANEL)}" transparent="1" zPosition="1" />
        <widget name="features" position="120,446" size="920,130" font="{FONT_REGULAR};25" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{e2(T.PANEL)}" transparent="1" zPosition="1" />
        <widget name="update" position="120,584" size="920,44" font="{FONT_SEMI};25" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.PANEL)}" transparent="1" zPosition="1" />
        <eLabel position="120,640" size="920,2" backgroundColor="{e2(T.TRACK)}" zPosition="1" />
        <widget name="creditsTitle" position="120,660" size="920,40" font="{FONT_BOLD};26" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.PANEL)}" transparent="1" zPosition="1" />
        <widget name="credits" position="120,706" size="920,240" font="{FONT_REGULAR};22" foregroundColor="{e2(T.TEXT_2)}" backgroundColor="{e2(T.PANEL)}" transparent="1" zPosition="1" />
        <widget name="repo" position="120,952" size="920,36" font="{FONT_SEMI};22" foregroundColor="{a}" backgroundColor="{e2(T.PANEL)}" transparent="1" zPosition="1" />
        <eLabel position="1120,236" size="720,770" backgroundColor="{e2(T.PANEL)}" cornerRadius="24" />
        <eLabel position="1120,236" size="720,6" backgroundColor="{a}" cornerRadius="3" zPosition="1" />
        <widget name="donate" position="1160,280" size="640,110" font="{FONT_BOLD};30" foregroundColor="{e2(T.TEXT)}" backgroundColor="{e2(T.PANEL)}" transparent="1" horizontalAlignment="center" verticalAlignment="center" zPosition="1" />
        {qrs}
        <widget name="scan" position="1160,800" size="640,80" font="{FONT_REGULAR};23" foregroundColor="{e2(T.TEXT_3)}" backgroundColor="{e2(T.PANEL)}" transparent="1" horizontalAlignment="center" zPosition="1" />
        <widget name="thanks" position="1160,900" size="640,60" font="{FONT_BOLD};34" foregroundColor="{a}" backgroundColor="{e2(T.PANEL)}" transparent="1" horizontalAlignment="center" zPosition="1" />
        {keys}
    </screen>"""


class HeadE2About(Screen):
    def __init__(self, session):
        registerFonts()
        self.skin = fixSkin(buildSkin())
        Screen.__init__(self, session)
        self.skinName = "HeadE2About"
        self.setTitle(_("About HeadE2"))
        self["version"] = Label(_("Version %s") % PLUGIN_VERSION)
        self["features"] = Label(
            _("A smart TV style interface for Enigma2: home with live TV, channels, TV guide, recordings, timers, apps, weather and settings, all as cards."))
        self["creditsTitle"] = Label(_("Credits"))
        self["credits"] = Label(
            "\n".join(
                (_("Created by Lululla"),
                 _("Programme images: TMDB. This product uses the TMDB API but is not endorsed or certified by TMDB."),
                    _("Weather: OAWeather"),
                    _("Font: Inter by Rasmus Andersson (SIL Open Font License)"),
                    _("License: GNU GPL v3"),
                 )))
        self["repo"] = Label("github.com/" + GITHUB_REPO)
        self["donate"] = Label(
            _("Do you like HeadE2? Offer a coffee to the developer!"))
        self["qr0"] = Label(DONATIONS[0][0])
        self["qr1"] = Label(DONATIONS[1][0])
        self["scan"] = Label(_("Scan the code with your phone camera"))
        self["thanks"] = Label("♥  " + _("Thank you!"))
        self["update"] = Label("")
        self.remote = None
        self.checking = False
        self["actions"] = ActionMap(["OkCancelActions", "MenuActions", "ColorActions"], {
            "green": self.keyUpdate,
            "ok": self.close,
            "cancel": self.close,
            "menu": self.close,
        }, prio=-1)
        self.onLayoutFinish.append(self.check)
        self.onClose.append(self.closed)

    def closed(self):
        self.checking = False

    def check(self):
        if UPDATES_PAUSED:
            self["update"].setText(_("Online update is paused for now."))
            return
        self.checking = True
        self["update"].setText(_("Checking for updates…"))
        checkVersion(self.checked)

    def checked(self, remote):
        if not self.checking:
            return  # The screen was closed meanwhile.
        self.checking = False
        self.remote = remote
        if remote is None:
            self["update"].setText(
                _("GitHub can't be reached: try again later."))
        elif isNewer(remote):
            self["update"].setText(
                _("New version %s available: press GREEN to update.") %
                remote)
        else:
            self["update"].setText(_("HeadE2 is up to date."))

    def keyUpdate(self):
        if self.checking or UPDATES_PAUSED:
            return
        if not isNewer(self.remote):
            self.check()
            return
        from Screens.MessageBox import MessageBox
        self.session.openWithCallback(
            self.confirmed, MessageBox,
            _("Update HeadE2 from %s to %s?") % (PLUGIN_VERSION, self.remote),
            MessageBox.TYPE_YESNO)

    def confirmed(self, answer):
        if answer:
            startUpdate(self.session)
