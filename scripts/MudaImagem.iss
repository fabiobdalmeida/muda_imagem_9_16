[Setup]
AppId={{C4D855B2-374C-427C-BCE0-462E9232152D}
AppName=Muda Imagem
AppVersion={#AppVersion}
AppPublisher=Fábio Almeida
AppPublisherURL=https://github.com/fabiobdalmeida/muda_imagem_9_16
DefaultDirName={localappdata}\Programs\Muda Imagem
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\dist
OutputBaseFilename=MudaImagem-Setup
UninstallDisplayIcon={app}\MudaImagem.exe
WizardStyle=modern

[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Files]
Source: "..\dist\MudaImagem.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\Muda Imagem"; Filename: "{app}\MudaImagem.exe"

[Run]
Filename: "{app}\MudaImagem.exe"; Description: "{cm:LaunchProgram,Muda Imagem}"; Flags: nowait postinstall skipifsilent
