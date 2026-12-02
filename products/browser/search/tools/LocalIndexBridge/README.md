# LocalIndexBridge — laboratory integration candidate

Related to #2021 and #2228. This standalone laboratory adapter reuses the
existing SearchServer, finite public pilot catalogue and Optimus.Core native
client; it does not change the product host, protocol or Qt Browser 0.5.

## Reproduce from a reviewed checkout

From this directory, select the exact SDK in the parent Search global.json.

```sh
dotnet build LocalIndexBridge.csproj -c Release -m:1
python3 -m unittest -v bridge_checks
printf '%s' 'Optimus Search' | dotnet bin/Release/net10.0/LocalIndexBridge.dll
```

The query is read once from standard input (1–500 UTF-16 units, no control
characters); stdout is a single JSON response. A fresh private temporary
profile supplies the token. The existing native launcher verifies service
identity and the existing client authenticates TLS before sending the
query. Search uses only the packaged eight-document public index; no web
provider, external navigation, browser API, credential output or fallback
is introduced.

The adapter owns only the host it starts on the contracted loopback port
17831. An occupied port fails closed; no independent service is reused or
stopped. Normal shutdown disposes the host and removes its temporary
profile before returning. Forced process termination, power loss and a
compromised same-user process are not covered by this claim.

The process suite is explicit rather than part of repository-wide Python
pytest discovery: it requires the compiled .NET adapter. The isolated
Search CI job restores from its empty local NuGet source, builds Release
with the pinned SDK and runs all six checks. Missing build output fails
the dedicated suite; there is no conditional skip.

Tests exercise real authenticated results, an empty result, invalid input,
a foreign listening socket and sequential lifecycle. The laboratory is
not a product release or production acceptance. No Windows GUI, general
web provider, cloud resources, permissions or commercial license are
enabled. Source, exact SHA, SDK, execution evidence and human acceptance
must be tracked separately in GitHub.
