# .NET 11.0.0 — verified packaging inputs

Review date: 2026-12-02. Scope: explicit `net11` packaging profile for #2229.
The retained .NET 10 notices and historical manifests are unchanged. These
downloads were inspected as data; no Windows executable was run.

## Official distribution archives

Release metadata: https://builds.dotnet.microsoft.com/dotnet/release-metadata/11.0/releases.json

The downloaded ZIP bytes matched the SHA-512 entries for runtime11.0.0 before
member extraction. Checksums bind these bytes to the inspected Microsoft
metadata; no separate Windows Authenticode validation is claimed.

| Archive | Bytes | Observed SHA-512 |
| --- | ---: | --- |
| [dotnet-runtime-11.0.0-win-x64.zip](https://builds.dotnet.microsoft.com/dotnet/Runtime/11.0.0/dotnet-runtime-11.0.0-win-x64.zip) | 39856058 | `48d200527a30d2b21e361d1e91c9b71df736e7da76383d7f7b4e4102a1bc78d1e4690c6540f308598ed036ca30e92de90ac80628f4ca498c55e826d86b1fe313` |
| [windowsdesktop-runtime-11.0.0-win-x64.zip](https://builds.dotnet.microsoft.com/dotnet/WindowsDesktop/11.0.0/windowsdesktop-runtime-11.0.0-win-x64.zip) | 39220538 | `84506b211368c4fdc180551d1265961ff0e74d6ecbe1af2475f831c1f4fb9a04a3914f5d8e91d966ebafac4fe7bfd45b22a1e80e7fb7fbe1becc374a14734016` |
| [aspnetcore-runtime-11.0.0-win-x64.zip](https://builds.dotnet.microsoft.com/dotnet/aspnetcore/Runtime/11.0.0/aspnetcore-runtime-11.0.0-win-x64.zip) | 51916031 | `de96763d681ca72f0bec6747d896bfbe7ff9b7203cc5adb55b07847d1f88135ad2fa7e3353a5c6b67240545a991be23781d5280f4ea5545bd261c969e9d011b0` |

## Official payload hashes

Only these exact publication-relative filenames qualify for the filename
exception under the explicit `net11` profile. The .NET10 hashes remain separate.
Content scanning, source/private-file rejection and path checks still apply.

| Publication path | ZIP member | Observed SHA-256 |
| --- | --- | --- |
| `Search/Microsoft.AspNetCore.Authentication.BearerToken.dll` | `shared/Microsoft.AspNetCore.App/11.0.0/Microsoft.AspNetCore.Authentication.BearerToken.dll` | `73e26d6e47a415ae87c087e2d2aaa188535bb215d972b3d619d7b285082c88a0` |
| `Search/Microsoft.Extensions.Configuration.UserSecrets.dll` | `shared/Microsoft.AspNetCore.App/11.0.0/Microsoft.Extensions.Configuration.UserSecrets.dll` | `58a03642197353d21f5c120790c7a0d9b5bf5c7f9dd4e0d4d58f83b6095d8aef` |

The DLLs came from the verified ASP.NET runtime ZIP above. A real self-contained
publication must match these exact bytes; a runtimeconfig version alone does
not prove that match. NuGet package signature validation and full runtime
inventory attestation are separate from this narrow exception.

## Notice bytes

The new `.gitattributes` preserves the exact official TXT bytes, including CRLF.
The license and notice files are copied without rewording or normalization.

| Local file | Source | Observed SHA-256 |
| --- | --- | --- |
| `NETCore.LICENSE.txt` | `dotnet-runtime-11.0.0-win-x64.zip` / `LICENSE.txt` | `7f6839a61ce892b79c6549e2dc5a81fdbd240a0b260f8881216b45b7fda8b45d` |
| `NETCore.THIRD-PARTY-NOTICES.txt` | `dotnet-runtime-11.0.0-win-x64.zip` / `ThirdPartyNotices.txt` | `5e8ef9298926626681f96ec65baa4a7a5cb79d3651aef9357e2f118fd4d6b301` |
| `ASPNetCore.LICENSE.txt` | [dotnet/aspnetcore v11.0.0](https://github.com/dotnet/aspnetcore/blob/1def4cdc07dc10fc267136060e3ef5c1a96d4a99/LICENSE.txt) | `cfc21f5e8bd655ae997eec916138b707b1d290b83272c02a95c9f821b8c87310` |
| `ASPNetCore.THIRD-PARTY-NOTICES.txt` | [dotnet/aspnetcore v11.0.0](https://github.com/dotnet/aspnetcore/blob/1def4cdc07dc10fc267136060e3ef5c1a96d4a99/THIRD-PARTY-NOTICES.txt) | `fe970484b338399def0b81b24d8a6005122d5c9f559a257c2ad22cbb83644cab` |
| `WindowsDesktop.LICENSE.txt` | [dotnet/windowsdesktop v11.0.0](https://github.com/dotnet/windowsdesktop/blob/8350252f689bc85aec91a47e3d7eff9333ef6569/LICENSE) | `ae48df11a335dc1a615f4f938b69cba73bcf4485c4f97af49b38efb0f216353b` |

ASP.NET source tag `v11.0.0` resolved to `1def4cdc07dc10fc267136060e3ef5c1a96d4a99`.
WindowsDesktop source tag `v11.0.0` resolved to `8350252f689bc85aec91a47e3d7eff9333ef6569`.
The three source notice files were fetched again by those immutable commits
and compared byte-for-byte to the tag downloads. WindowsDesktop runtime ZIP
contains no license member; its license is sourced explicitly from that repository above.

The unrelated WebView2 dependency and its existing notices remain unchanged.
The .NET11 profile requires all five notice hashes above at the conventional
`third-party/` publication paths. The net10 profile retains the original notice
inputs; `net10` now rejects patch mixtures and requires10.0.14 throughout.
SDK10.0.404/runtime10.0.15 remains a separate maintenance candidate.

## Acceptance boundary

These are reviewed packaging inputs, not an accepted Windows product. Native
Windows service, GUI, physical Windows10/11, accessibility, signatures and
distribution remain separate. Preserve the existing source gateway rejection;
packaging the complete current Search source remains blocked until its source
selection is resolved through a separate reviewed change.
