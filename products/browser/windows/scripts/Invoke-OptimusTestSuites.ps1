#requires -Version 7.0
[CmdletBinding()]
param([Parameter(Mandatory)][string]$Dotnet, [string[]]$Properties = @())
$ErrorActionPreference = 'Stop'
$windows = Split-Path -Parent $PSScriptRoot
$search = [IO.Path]::GetFullPath((Join-Path $windows '../search'))
$hostPath = (Get-Command -Name $Dotnet -CommandType Application -ErrorAction Stop).Source
$childPath = (Split-Path -Parent $hostPath) + [IO.Path]::PathSeparator + $env:PATH
# Test helpers may launch the muxer by name or via DOTNET_HOST_PATH.
$environment = @('--environment', "PATH=$childPath", '--environment', "DOTNET_HOST_PATH=$hostPath")
$projects = @(
    (Join-Path $windows 'tests/Optimus.Core.Tests')
    (Join-Path $windows 'tests/Optimus.Search.Tests')
    (Join-Path $windows 'tests/Optimus.Privacy.Tests')
    (Join-Path $search 'tests/Optimus.Search.Tests')
)
foreach ($project in $projects) {
    & $hostPath run --project $project -c Release @Properties @environment
    if ($LASTEXITCODE -ne 0) { throw "Pruebas fallidas: $project" }
}
