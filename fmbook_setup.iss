[Setup]
AppName=FmBook
AppVersion=4.0
DefaultDirName={autopf}\FmBook
DefaultGroupName=FmBook
UninstallDisplayIcon={app}\fmbook.exe
Compression=lzma2
SolidCompression=yes
OutputDir=.
OutputBaseFilename=FmBook_Setup
SetupIconFile=fmbook_icon.ico

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "dist\fmbook.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "fmbook_icon.png"; DestDir: "{app}"; Flags: ignoreversion
Source: "parchment_bg.png"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\FmBook"; Filename: "{app}\fmbook.exe"
Name: "{autodesktop}\FmBook"; Filename: "{app}\fmbook.exe"; Tasks: desktopicon

[Registry]
; Ассоциация файлов .fm
Root: HKCR; Subkey: ".fm"; ValueType: string; ValueName: ""; ValueData: "FmBookFile"; Flags: uninsdeletevalue
Root: HKCR; Subkey: "FmBookFile"; ValueType: string; ValueName: ""; ValueData: "FmBook Летопись"; Flags: uninsdeletekey
Root: HKCR; Subkey: "FmBookFile\DefaultIcon"; ValueType: string; ValueName: ""; ValueData: "{app}\fmbook.exe,0"
Root: HKCR; Subkey: "FmBookFile\shell\open\command"; ValueType: string; ValueName: ""; ValueData: """{app}\fmbook.exe"" ""%1"""

[Run]
Filename: "{app}\fmbook.exe"; Description: "{cm:LaunchProgram,FmBook}"; Flags: nowait postinstall skipifsilent
