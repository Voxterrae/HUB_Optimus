# Optional .NET 11 compatibility candidate

Related to [#2229](https://github.com/Voxterrae/HUB_Optimus/issues/2229).
Review date: 2026-12-02. This is a preparation for governed review; it does not
promote .NET 11 to the product default or certify a Windows release.

## Runtime selection

| Profile | SDK | Runtime for self-contained Windows output | Selection |
| --- | --- | --- | --- |
| `net10` (default) | `10.0.403` | `10.0.14` | Existing Search and Windows `global.json`; `OptimusUseNet11=false` |
| `net11` (explicit) | `11.0.100` | `11.0.0` | Search `ci/net11/global.json`; `OptimusUseNet11=true` |

Both selectors disable SDK roll-forward. SDK selection and target framework
selection are separate: changing the MSBuild property alone does not select
the required SDK. All sixteen existing projects keep their .NET 10 target and
override it only for the explicit property. Windows-specific projects retain
the `-windows` target suffix. This preserves the default shared-project
contracts consumed independently by PRs #2153 and #2230; neither PR's files or
branch are part of this candidate.

From the repository root, run the seven portable console suites with an
absolute path to an installed, verified SDK muxer:

```sh
python3 products/browser/ci/run-compatibility.py --dotnet /absolute/path/to/dotnet --profile net10
python3 products/browser/ci/run-compatibility.py --dotnet /absolute/path/to/dotnet --profile net11
```

Run the profiles sequentially in one checkout because they share intermediate
project directories. The runner selects the proper working directory, checks
the effective SDK and target for every suite, uses a fresh package cache and
an empty package-source configuration, validates the restored assets, and
requires all 345 expected checks. A local invocation does not assert network
isolation. Its JSON receipt explicitly records that limitation and Windows
acceptance as `NOT_RUN`.

## Proposed CI

`BrowserDotnetCompatibility.workflow.yml` is byte-identical to the proposed
`.github/workflows/browser-dotnet-compatibility.yml`. The existing Brave,
remote, Windows, public-pilot and real-web workflows retain their reviewed
source/toolchain pins. No required check or repository protection is changed.

The new workflow runs on scoped pull requests with read-only repository
permissions. It records the candidate source, validation harness and workflow
event commits separately. Fixed Linux SDK archives are SHA-512 verified
before use. The portable jobs then require a fresh loopback-only network
namespace, drop privilege, clear the environment and run both profiles with
no fallback if isolation fails. There is no deployment, registry push,
artifact upload, cache, secret input or manual dispatch in this workflow.

The independent Linux container job uses the new `Dockerfile.net11` and
immutable Linux AMD64 child-manifest digests recorded in
[`DEPENDENCIES.json`](../search/ci/net11/DEPENDENCIES.json). Its build commands
run with `--network none` after base-image acquisition; the existing container
acceptance harness retains its read-only filesystem, unprivileged user,
loopback host binding, resource limits and cleanup. This container job is not
the portable job's loopback-only namespace and is not Windows acceptance.

The .NET 11 container images use Ubuntu 26.04 (`resolute`), which is a separate
base-OS change to validate. The original .NET 10 Dockerfile remains unchanged.
The new Dockerfile requires explicit SDK and runtime image arguments; it has
no invented or mutable default digest. Manifest/config hashes were checked
against downloaded metadata bytes. Local metadata inspection and successful
SDK restore/publish commands do not establish Docker execution.

## Windows packaging

From `products/browser/windows` on a suitable Windows/PowerShell 7 host:

```powershell
./scripts/Build-Optimus.ps1 -RuntimeProfile net11
./scripts/Verify-Optimus.ps1 -RuntimeProfile net11
```

The scripts default to `net10`. They select exact SDKs, pass the target
property through builds, tests and help import, and pin the self-contained
runtime version. Outputs are separate: `artifacts/win-x64` and
`artifacts/win-x64-net11`. Build refuses an existing output and leaves failed
output available for inspection instead of deleting prior evidence.

The packager also requires the explicit profile:

```sh
python3 tools/release/package_optimus.py --verify-publication /absolute/path/to/win-x64-net11 --runtime-profile net11
```

Each of the three apphosts must declare the exact expected pair of included
frameworks and runtime version. SearchHost accepts the portable profile TFM;
Windows components accept only the documented compatible forms. Duplicate,
extra, mixed-version and framework-dependent configurations fail. The
default .NET 10 profile now requires runtime `10.0.14` consistently across all
components; SDK `10.0.404`/runtime `10.0.15` is a separate maintenance proposal.

The two narrowly permitted framework DLLs have separate, measured hash maps
for each profile. The .NET 11 profile additionally verifies the exact five
official notice files. See
[`PROVENANCE.md`](../windows/docs/third-party/net11/PROVENANCE.md) and the
[packaging instructions](../windows/tools/release/README.md). WebView2
`1.0.4314.35`, its notices, source guards and secret scanning remain in place.
No arbitrary hash override or union of the two runtime exception maps exists.

The full-source ZIP remains blocked by the existing gateway-source refusal
at `providers/brave/gateway/PROTOCOL.md`. The guard is deliberately preserved.
Resolve the source-selection scope through a separate reviewed change before
claiming a complete distribution ZIP. A verified binary publication tree is
not that ZIP, and a review patch archive is not a distributable product.

## Evidence and acceptance boundary

The [historical 345-check receipt](https://github.com/Voxterrae/HUB_Optimus/issues/2229#issuecomment-7353026221)
and the fresh candidate receipts are different evidence. Record the actual
candidate patch/commit, SDK, platform, commands and result for each new run.
Do not reuse historical patch hashes or reinterpret cross-builds as native
Windows tests.

Before a later promotion, retain separate receipts for hosted CI and its
isolation, Linux container build/runtime, PowerShell Build/Verify, Windows
service and GUI, Theme.Tests, and the project's required physical Windows and
accessibility checks. RealWebSmoke compilation is not a live-web smoke run.
The default .NET 10 path remains available until an explicitly approved
promotion. Protected workflow publication, signed commit identity, Draft PR
creation and any later integration require the owner's express approval;
this document grants none of those actions.
