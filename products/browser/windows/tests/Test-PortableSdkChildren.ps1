#requires -Version 7.0
# Run from the directory containing the profile's global.json. Supply two different SDKs.
[CmdletBinding()]
param([Parameter(Mandatory)][string]$Dotnet, [Parameter(Mandatory)][string]$OtherDotnet,
      [string[]]$Properties = @())
$ErrorActionPreference = 'Stop'
$selected = (Get-Command -Name $Dotnet -CommandType Application).Source
$other = (Get-Command -Name $OtherDotnet -CommandType Application).Source
if ($selected -eq $other) { throw 'Se necesitan dos instalaciones de SDK distintas.' }
$hostName = Split-Path -Leaf $selected
$separator = [IO.Path]::PathSeparator
$cleanPath = ($env:PATH.Split($separator) | Where-Object {
    $_ -and !(Test-Path -LiteralPath (Join-Path $_ $hostName) -PathType Leaf)
}) -join $separator
$arch = [Runtime.InteropServices.RuntimeInformation]::ProcessArchitecture.ToString().ToUpperInvariant()
$original = @{}
foreach ($key in @('PATH', 'DOTNET_ROOT', "DOTNET_ROOT_$arch", 'DOTNET_HOST_PATH')) {
    $original[$key] = [Environment]::GetEnvironmentVariable($key)
}
$runner = Join-Path $PSScriptRoot '../scripts/Invoke-OptimusTestSuites.ps1'
try {
    foreach ($key in $original.Keys) { Remove-Item -LiteralPath "Env:$key" -ErrorAction SilentlyContinue }
    $env:PATH = $cleanPath
    Write-Host 'Sin SDK predeterminado en PATH'
    & $runner -Dotnet $selected -Properties $Properties

    $env:DOTNET_HOST_PATH = $other
    $env:DOTNET_ROOT = Split-Path -Parent $other
    [Environment]::SetEnvironmentVariable("DOTNET_ROOT_$arch", $env:DOTNET_ROOT)
    $env:PATH = $env:DOTNET_ROOT + $separator + $cleanPath
    Write-Host 'Con un SDK predeterminado diferente'
    & $runner -Dotnet $selected -Properties $Properties
} finally {
    foreach ($key in $original.Keys) {
        if ($null -eq $original[$key]) { Remove-Item -LiteralPath "Env:$key" -ErrorAction SilentlyContinue }
        else { [Environment]::SetEnvironmentVariable($key, $original[$key]) }
    }
}
