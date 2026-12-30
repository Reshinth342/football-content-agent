[Setup]
AppId=FootyTracker
AppName=FootyTracker
AppVersion=1.2.0
AppPublisher=Reshinth342
DefaultDirName={localappdata}\Programs\FootyTracker
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
DisableProgramGroupPage=yes
OutputDir=..\dist
OutputBaseFilename=FootyTracker-Setup-x64
Compression=lzma2/fast
SolidCompression=yes
WizardStyle=modern
UninstallDisplayName=FootyTracker
[Files]
Source: "..\bundle\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{userprograms}\FootyTracker"; Filename: "{app}\runtime\python.exe"; Parameters: "-I ""{app}\launcher.py"""; WorkingDir: "{app}"
[Run]
Filename: "{app}\runtime\python.exe"; Parameters: "-I ""{app}\launcher.py"""; WorkingDir: "{app}"; Description: "Start FootyTracker"; Flags: nowait postinstall skipifsilent
