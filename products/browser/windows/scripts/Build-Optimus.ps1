#requires -Version 7.0
[CmdletBinding()]
param(
    [string]$Dotnet = 'dotnet',
    [string]$Python = 'python',
    [ValidateSet('net10', 'net11')][string]$RuntimeProfile = 'net10'
)
$ErrorActionPreference = 'Stop'
$repo = Split-Path -Parent $PSScriptRoot
$search = [IO.Path]::GetFullPath((Join-Path $repo '../search'))
$working = $repo
$expectedSdk = '10.0.403'
$runtimeVersion = '10.0.14'
$properties = @('-p:OptimusUseNet11=false')
$outputName = 'win-x64'
if ($RuntimeProfile -eq 'net11') {
    $working = Join-Path $search 'ci/net11'
    $expectedSdk = '11.0.100'
    $runtimeVersion = '11.0.0'
    $properties = @('-p:OptimusUseNet11=true')
    $outputName = 'win-x64-net11'
}
$publishProperties = $properties + @("-p:RuntimeFrameworkVersion=$runtimeVersion", '-p:TargetLatestRuntimePatch=false')
$output = Join-Path $repo "artifacts/$outputName"
if (Test-Path -LiteralPath $output) { throw 'La salida ya existe; revisa y conserva sus pruebas antes de preparar otra publicación.' }
$packager = Join-Path $repo 'tools/release/package_optimus.py'
Push-Location $working
try {
    $selectedSdk = (& $Dotnet --version | Out-String).Trim()
    if ($LASTEXITCODE -ne 0 -or $selectedSdk -cne $expectedSdk) { throw "SDK revisado $expectedSdk no disponible para $RuntimeProfile." }
    foreach ($suite in @('Optimus.Core.Tests', 'Optimus.Search.Tests', 'Optimus.Privacy.Tests')) {
        & $Dotnet run --project (Join-Path $repo "tests/$suite") -c Release @properties
        if ($LASTEXITCODE -ne 0) { throw "Pruebas fallidas: $suite" }
    }
    & $Dotnet run --project (Join-Path $search 'tests/Optimus.Search.Tests') -c Release @properties
    if ($LASTEXITCODE -ne 0) { throw 'Pruebas del servicio fallidas.' }
    & $Python -m unittest discover -s (Join-Path $repo 'tools/release') -v
    if ($LASTEXITCODE -ne 0) { throw 'Pruebas del empaquetador fallidas.' }
    # Claim a new directory without replacing either runtime's earlier evidence.
    $parent = Split-Path -Parent $output
    if ((Test-Path -LiteralPath $parent) -and ((Get-Item -LiteralPath $parent -Force).Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw 'El directorio de artefactos no puede ser un enlace.'
    }
    New-Item -ItemType Directory -Force $parent | Out-Null
    New-Item -ItemType Directory $output -ErrorAction Stop | Out-Null
    & $Dotnet publish (Join-Path $repo 'src/Optimus.App/Optimus.App.csproj') -c Release -r win-x64 --self-contained true -p:EnableWindowsTargeting=true -m:1 @publishProperties -o $output
    if ($LASTEXITCODE -ne 0) { throw 'Publicación Windows fallida.' }
    & $Dotnet publish (Join-Path $search 'src/Optimus.Search/Optimus.Search.csproj') -c Release -r win-x64 --self-contained true -p:Version=0.3.3-alpha -m:1 @publishProperties -o (Join-Path $output 'Search')
    if ($LASTEXITCODE -ne 0) { throw 'Publicación del servicio fallida.' }
    & $Dotnet publish (Join-Path $repo 'scripts/WindowsSmoke/Optimus.Windows.Smoke.csproj') -c Release -r win-x64 --self-contained true -p:EnableWindowsTargeting=true -m:1 @publishProperties -o (Join-Path $output 'Diagnostics')
    if ($LASTEXITCODE -ne 0) { throw 'Publicación del diagnóstico fallida.' }
    Copy-Item (Join-Path $repo 'scripts/Test-OptimusWindows.ps1') (Join-Path $output 'Test-OptimusWindows.ps1')
    & $Dotnet run --project (Join-Path $search 'src/Optimus.Search/Optimus.Search.csproj') -c Release @properties -- index --input (Join-Path $search 'catalog/optimus-help.json') --output (Join-Path $output 'Search/index.json')
    if ($LASTEXITCODE -ne 0) { throw 'Importación del catálogo público de ayuda fallida.' }
    foreach ($doc in @('PILOTO.md', 'GUIA_0_3.md', 'GUIA_0_3_1.md', 'GUIA_0_3_2.md', 'GUIA_0_3_3.md', 'VALIDATION_0_3_3.md')) {
        Copy-Item (Join-Path $repo "docs/$doc") (Join-Path $output $doc)
    }
    $notices = Join-Path $repo 'docs/third-party'
    $targetNotices = Join-Path $output 'third-party'
    New-Item -ItemType Directory $targetNotices | Out-Null
    if ($RuntimeProfile -eq 'net11') {
        Get-ChildItem (Join-Path $notices 'net11') -File | Copy-Item -Destination $targetNotices
        foreach ($notice in @('Microsoft-WebView2-LICENSE.txt', 'Microsoft-WebView2-NOTICE.txt')) {
            Copy-Item (Join-Path $notices $notice) $targetNotices
        }
    } else {
        Get-ChildItem $notices -File | Copy-Item -Destination $targetNotices
    }
    Copy-Item (Join-Path $search 'README.md') (Join-Path $output 'Search/README.md')
    New-Item -ItemType Directory -Force (Join-Path $output 'Search/docs') | Out-Null
    foreach ($doc in @('PROTOCOL.md', 'VALIDATION.md', 'AI_GOVERNANCE_REVIEW.md')) {
        Copy-Item (Join-Path $search "docs/$doc") (Join-Path $output "Search/docs/$doc")
    }
    "Optimus Browser 0.3.3-alpha · privado, SIN FIRMA · autocontenido · win-x64 · $RuntimeProfile/$runtimeVersion · Search/ local" | Set-Content (Join-Path $output 'BUILD-INFO.txt') -Encoding utf8
    & $Python $packager --verify-publication $output --runtime-profile $RuntimeProfile
    if ($LASTEXITCODE -ne 0) { throw 'Publicación incompleta o insegura; se conserva para revisión.' }
    Get-ChildItem $output -Recurse -File | Where-Object Name -ne 'BUILD-SHA256SUMS.txt' | Sort-Object FullName | ForEach-Object {
        $relative = [IO.Path]::GetRelativePath($output, $_.FullName).Replace('\','/')
        '{0}  {1}' -f (Get-FileHash $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant(), $relative
    } | Set-Content (Join-Path $output 'BUILD-SHA256SUMS.txt') -Encoding ascii
    Write-Host "Publicación privada sin firma preparada en $output. No se han instalado ni ejecutado los apphosts publicados. El ZIP de fuentes completas conserva sus bloqueos documentados."
} finally { Pop-Location }
