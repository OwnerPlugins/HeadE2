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
"""Screens of the image that HeadE2 restyles: settings screens (Setup look) and information
screens.  Generated from the OpenSkin-Designer catalog of OpenATV (widgets as the catalog lists
them, base classes included).  A screen missing in an image is skipped."""

SETTINGS_SCREENS = {  # name: (module, class, optional widgets the screen has)
    "AutocamSetup": ("Screens.SoftcamSetup", "AutocamSetup", ('description', 'footnote', 'HelpWindow', 'key_yellow', 'key_blue')),
    "CCcamInfoProfileSetup": ("Screens.CCcamInfo", "CCcamInfoProfileSetup", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "CCcamLineEdit": ("Screens.CCcamInfo", "CCcamLineEdit", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "CamSetupCommon": ("Screens.SoftcamSetup", "CamSetupCommon", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "CardserverSetup": ("Screens.SoftcamSetup", "CardserverSetup", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "ChannelSelectionSetup": ("Screens.ChannelSelection", "ChannelSelectionSetup", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "ChkrootSlotManager": ("Screens.MultiBootManager", "ChkrootSlotManager", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "DNSSettings": ("Screens.NetworkSetup", "DNSSettings", ('description', 'footnote', 'HelpWindow', 'key_yellow', 'key_blue')),
    "DateTime": ("Screens.DateTime", "DateTime", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "DeviceManagerMountPoints": ("Screens.DeviceManager", "DeviceManagerMountPoints", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "DeviceManagerSetup": ("Screens.DeviceManager", "DeviceManagerSetup", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "DiseqcTesterTestTypeSelection": ("Plugins.SystemPlugins.DiseqcTester.plugin", "DiseqcTesterTestTypeSelection", ('HelpWindow', 'key_yellow')),
    "EPGJumpTime": ("Screens.DateTimeInput", "EPGJumpTime", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "FCCSetup": ("Plugins.SystemPlugins.FastChannelChange.plugin", "FCCSetup", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "FactoryReset": ("Screens.FactoryReset", "FactoryReset", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "FastScanSettings": ("Plugins.SystemPlugins.FastScan.plugin", "FastScanSettings", ('description', 'footnote', 'HelpWindow', 'key_yellow', 'key_blue')),
    "FileCommanderSetup": ("Plugins.Extensions.FileCommander.ui", "FileCommanderSetup", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "FlashExpander": ("Screens.FlashExpander", "FlashExpander", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "GPTSlotManager": ("Screens.MultiBootManager", "GPTSlotManager", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "InputDeviceSetup": ("Screens.InputDeviceSetup", "InputDeviceSetup", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "InstantRecordTimerEdit": ("Screens.Timers", "InstantRecordTimerEdit", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "InstantRecordTimerEntry": ("Screens.TimerEntry", "InstantRecordTimerEntry", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "InstantRecordingEndTime": ("Screens.DateTimeInput", "InstantRecordingEndTime", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "KexecSlotManager": ("Screens.MultiBootManager", "KexecSlotManager", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "KeyboardSelection": ("Screens.InputDeviceSetup", "KeyboardSelection", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "LCNScannerSetup": ("Plugins.SystemPlugins.LCNScanner.plugin", "LCNScannerSetup", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "LocaleSettings": ("Screens.LocaleSelection", "LocaleSettings", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "MediaPlayerSetup": ("Plugins.Extensions.MediaPlayer.settings", "MediaPlayerSetup", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "MovieMaintenanceReview": ("Screens.MovieSelectionActions", "MovieMaintenanceReview", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "MovieMetadataEditor": ("Screens.MovieSelectionActions", "MovieMetadataEditor", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "MovieSelectionSetup": ("Screens.MovieSelection", "MovieSelectionSetup", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "NativeSlotManager": ("Screens.MultiBootManager", "NativeSlotManager", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "NetworkAdapterSetup": ("Screens.NetworkSetup", "NetworkAdapterSetup", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "NetworkCredentials": ("Screens.NetworkMounts", "NetworkCredentials", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "NetworkInadynSetup": ("Screens.NetworkServices", "NetworkInadynSetup", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "NetworkMiniDLNASetup": ("Screens.NetworkServices", "NetworkMiniDLNASetup", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "NetworkMountSetup": ("Screens.NetworkMounts", "NetworkMountSetup", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "NetworkNFSSetup": ("Screens.NetworkServices", "NetworkNFSSetup", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "NetworkPassword": ("Screens.NetworkServices", "NetworkPassword", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "NetworkSambaSetup": ("Screens.NetworkServices", "NetworkSambaSetup", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "NetworkServicesSetup": ("Screens.NetworkServices", "NetworkServicesSetup", ('description', 'footnote', 'HelpWindow', 'key_yellow', 'key_blue')),
    "NetworkWiFiSetup": ("Screens.NetworkSetup", "NetworkWiFiSetup", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "NetworkZeroTierSetup": ("Screens.NetworkServices", "NetworkZeroTierSetup", ('description', 'footnote', 'HelpWindow', 'key_yellow', 'key_blue')),
    "NetworkuShareSetup": ("Screens.NetworkServices", "NetworkuShareSetup", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "OSCamInfoSetup": ("Screens.OScamInfo", "OSCamInfoSetup", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "ParentalControlChangePin": ("Screens.ParentalControlSetup", "ParentalControlChangePin", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "ParentalControlSetup": ("Screens.ParentalControlSetup", "ParentalControlSetup", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "Pic_Setup": ("Plugins.Extensions.PicturePlayer.ui", "Pic_Setup", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "PiconSettings": ("Screens.Picon", "PiconSettings", ('description', 'footnote', 'HelpWindow', 'key_yellow', 'key_blue')),
    "PlaybackSettings": ("Screens.Playback", "PlaybackSettings", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "PluginBrowserSetup": ("Screens.PluginBrowser", "PluginBrowserSetup", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "RTLSDRSetup": ("Screens.RTLSDRSetup", "RTLSDRSetup", ('description', 'footnote', 'HelpWindow', 'key_yellow', 'key_blue')),
    "RecordTimerEdit": ("Screens.Timers", "RecordTimerEdit", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "RecordTimerEntry": ("RecordTimer", "RecordTimerEntry", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "RecordingSettings": ("Screens.Recording", "RecordingSettings", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "RemoteControlType": ("Screens.InputDeviceSetup", "RemoteControlType", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "SchedulerEdit": ("Screens.Timers", "SchedulerEdit", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "SchedulerEntry": ("Scheduler", "SchedulerEntry", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "SecParameterSettings": ("Plugins.SystemPlugins.SatelliteEquipmentControl.plugin", "SecParameterSettings", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "SetupDateTime": ("Screens.DateTimeInput", "DateTime", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "SetupFallbacktuner": ("Screens.SetupFallbacktuner", "SetupFallbacktuner", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "SleepTimer": ("Screens.Timers", "SleepTimer", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "SleepTimerButton": ("Screens.Timers", "SleepTimerButton", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "StorageDeviceAction": ("Screens.DeviceManager", "StorageDeviceAction", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "StreamRelaySetup": ("Screens.SoftcamSetup", "StreamRelaySetup", ('description', 'footnote', 'HelpWindow', 'key_yellow', 'key_blue')),
    "SwapAutostartSetup": ("Screens.SwapManager", "SwapAutostartSetup", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "SwapCreate": ("Screens.SwapManager", "SwapCreate", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "TimerEntry": ("Screens.TimerEntry", "TimerEntry", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "TimeshiftSettings": ("Screens.Timeshift", "TimeshiftSettings", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "UBISlotManager": ("Screens.MultiBootManager", "UBISlotManager", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "VPS_Setup": ("Plugins.SystemPlugins.vps.src_py.Vps_setup", "VPS_Setup", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "VideoEnhancementPreview": ("Plugins.SystemPlugins.VideoEnhancement.plugin", "VideoEnhancementPreview", ('HelpWindow', 'key_yellow')),
    "VideoEnhancementSetup": ("Plugins.SystemPlugins.VideoEnhancement.plugin", "VideoEnhancementSetup", ('description', 'footnote', 'HelpWindow', 'key_yellow', 'key_blue')),
    "VideoSettings": ("Screens.VideoMode", "VideoSettings", ('description', 'footnote', 'HelpWindow', 'key_yellow')),
    "VolumeAdjustSettings": ("Screens.VolumeControl", "VolumeAdjustSettings", ('description', 'footnote', 'HelpWindow', 'key_yellow', 'key_blue')),
}

INFORMATION_SCREENS = {  # name: (module, class)
    "InformationBenchmark": ("Screens.Information", "InformationBenchmark"),
    "InformationBuild": ("Screens.Information", "InformationBuild"),
    "InformationCommit": ("Screens.Information", "InformationCommit"),
    "InformationDebug": ("Screens.Information", "InformationDebug"),
    "InformationDistribution": ("Screens.Information", "InformationDistribution"),
    "InformationGeolocation": ("Screens.Information", "InformationGeolocation"),
    "InformationMemory": ("Screens.Information", "InformationMemory"),
    "InformationMultiBoot": ("Screens.Information", "InformationMultiBoot"),
    "InformationNetwork": ("Screens.Information", "InformationNetwork"),
    "InformationReceiver": ("Screens.Information", "InformationReceiver"),
    "InformationService": ("Screens.Information", "InformationService"),
    "InformationStorage": ("Screens.Information", "InformationStorage"),
    "InformationStreaming": ("Screens.Information", "InformationStreaming"),
    "InformationSystem": ("Screens.Information", "InformationSystem"),
    "InformationTranslation": ("Screens.Information", "InformationTranslation"),
    "InformationTuner": ("Screens.Information", "InformationTuner"),
    "NetworkInformation": ("Screens.NetworkSetup", "NetworkInformation"),
}
