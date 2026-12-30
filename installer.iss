; Installeur Pagelio (Inno Setup 6) — construit par build.bat
#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif

[Setup]
AppId=PDFStudio
AppName=Pagelio
AppVersion={#AppVersion}
AppPublisher=ACL
AppPublisherURL=https://github.com/acl42-fr/pagelio
DefaultDirName={localappdata}\Programs\Pagelio
DefaultGroupName=Pagelio
DisableProgramGroupPage=yes
DisableDirPage=auto
; AppId inchangé depuis « PDF Studio » : l'installeur remplace l'ancienne version au lieu de s'ajouter
; installation dans le profil : aucun droit administrateur demandé
PrivilegesRequired=lowest
OutputDir=dist
OutputBaseFilename=Pagelio-Setup-{#AppVersion}
SetupIconFile=assets\pdfstudio.ico
UninstallDisplayIcon={app}\Pagelio.exe
UninstallDisplayName=Pagelio
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
RestartApplications=no

[Languages]
Name: "fr"; MessagesFile: "compiler:Languages\French.isl"

[Tasks]
Name: "desktopicon"; Description: "Créer un raccourci sur le Bureau"; Flags: unchecked

[InstallDelete]
; évite de garder des fichiers d'une ancienne version
Type: filesandordirs; Name: "{app}\_internal"
; restes de l'ancien nom (jusqu'à la 1.4.0)
Type: files; Name: "{app}\PDF Studio.exe"
Type: files; Name: "{userprograms}\PDF Studio.lnk"
Type: files; Name: "{userdesktop}\PDF Studio.lnk"

[Files]
Source: "dist\Pagelio\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{userprograms}\Pagelio"; Filename: "{app}\Pagelio.exe"
Name: "{userdesktop}\Pagelio"; Filename: "{app}\Pagelio.exe"; Tasks: desktopicon
; remplace le raccourci du Bureau portant l'ancien nom
Name: "{userdesktop}\Pagelio"; Filename: "{app}\Pagelio.exe"; Check: HadOldDesktopIcon

[Run]
Filename: "{app}\Pagelio.exe"; Description: "Lancer Pagelio"; Flags: nowait postinstall skipifsilent
; mise à jour automatique (installation silencieuse) : relance l'appli
Filename: "{app}\Pagelio.exe"; Flags: nowait; Check: WizardSilent

[UninstallRun]
Filename: "{app}\Pagelio.exe"; Parameters: "--unregister"; Flags: waituntilterminated runhidden; RunOnceId: "Unregister"

[Code]
var
  OldIcon: Boolean;

function InitializeSetup(): Boolean;
begin
  // relevé avant [InstallDelete], qui supprime ce raccourci
  OldIcon := FileExists(ExpandConstant('{userdesktop}\PDF Studio.lnk'));
  Result := True;
end;

function HadOldDesktopIcon(): Boolean;
begin
  Result := OldIcon and not WizardIsTaskSelected('desktopicon');
end;
