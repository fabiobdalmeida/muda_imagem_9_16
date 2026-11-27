param(
    [string]$Python = "python",
    [string]$InnoSetup
)

$ErrorActionPreference = "Stop"
$projectRoot = Split-Path -Parent $PSScriptRoot

if (-not $InnoSetup) {
    $command = Get-Command ISCC.exe -ErrorAction SilentlyContinue
    if ($command) {
        $InnoSetup = $command.Source
    } else {
        $InnoSetup = @(
            ${env:ProgramFiles(x86)}
            $env:ProgramFiles
            (Join-Path $env:LOCALAPPDATA "Programs")
        ) |
            Where-Object { $_ } |
            ForEach-Object { Join-Path $_ "Inno Setup 6/ISCC.exe" } |
            Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } |
            Select-Object -First 1
    }
}
if (-not $InnoSetup) {
    throw "Compilador Inno Setup ausente. Instale o Inno Setup 6 ou informe -InnoSetup."
}
$InnoSetup = (Resolve-Path -LiteralPath $InnoSetup).Path

Push-Location $projectRoot
try {
    $appVersion = & $Python -c "from importlib.metadata import version; print(version('muda-imagem-9-16'))"
    if ($LASTEXITCODE -ne 0) { throw "Instale o pacote com o extra windows-build antes de compilar." }

    & $Python -m PyInstaller --noconfirm --clean --onefile --windowed --name MudaImagem `
        --paths . --specpath build muda_imagem_9_16/gui.py
    if ($LASTEXITCODE -ne 0) { throw "Falha na compilacao do executavel." }

    & $InnoSetup "/DAppVersion=$appVersion" "scripts/MudaImagem.iss"
    if ($LASTEXITCODE -ne 0) { throw "Falha na compilacao do instalador." }
} finally {
    Pop-Location
}
