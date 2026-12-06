[Setup]
AppName=yt-bg-downloader
AppVersion=1.0.0
AppPublisher=Nishant Kumar (@BurningHoax)
AppPublisherURL=https://github.com/BurningHoax/yt-bg-downloader
AppCopyright=Copyright (C) 2026 Nishant Kumar (@BurningHoax)
SetupIconFile=icon.ico
UninstallDisplayIcon={app}\yt-bg-downloader.exe
VersionInfoVersion=1.0.0.0
VersionInfoCompany=Nishant Kumar (@BurningHoax)
VersionInfoDescription=yt-bg-downloader Setup
VersionInfoCopyright=Copyright (C) 2026 Nishant Kumar (@BurningHoax)
VersionInfoProductName=yt-bg-downloader
VersionInfoProductVersion=1.0.0
DefaultDirName={localappdata}\Programs\yt-bg-downloader
DefaultGroupName=yt-bg-downloader
OutputDir=release
OutputBaseFilename=yt-bg-downloader-setup
Compression=lzma2
SolidCompression=yes
PrivilegesRequired=lowest

[Tasks]
Name: "desktopicon"; Description: "Create a &Desktop shortcut"; GroupDescription: "Additional icons:"
Name: "startup"; Description: "Start automatically in background when Windows starts"; GroupDescription: "Startup:"

[Files]
Source: "dist\yt-bg-downloader\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\yt-bg-downloader"; Filename: "{app}\yt-bg-downloader.exe"
Name: "{autodesktop}\yt-bg-downloader"; Filename: "{app}\yt-bg-downloader.exe"; Tasks: desktopicon
Name: "{userstartup}\yt-bg-downloader"; Filename: "{app}\yt-bg-downloader.exe"; Tasks: startup

[Run]
Filename: "{app}\yt-bg-downloader.exe"; Description: "Launch yt-bg-downloader"; Flags: nowait postinstall skipifsilent