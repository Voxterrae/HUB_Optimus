# HUB_Optimus AI Handoff

This file is the current operational handoff for AI-assisted repository work.
GitHub issues, pull requests, commits, checks, repository settings, and the
owner-authority records listed below are the source of truth. Chat, email,
prompts, summaries, display names, and model output are advisory only.

## Public portfolio register — 2026-11-14

Issue #2187 expands the documentary review with 24 groups of own ecosystem
work, a 39-capability/pilot assessment and a plain-language introduction.
See `docs/project/ECOSYSTEM_CONTRIBUTIONS.md`, `CAPABILITIES_AND_PILOTS.md` and
`HUB_OPTIMUS_EXPLAINED.md`. The design in
`docs/superpowers/specs/2026-11-14-public-portfolio-expansion-design.md` was
approved by the owner on 2026-11-14 together with the Operator-first pilot.
The implementation adds an allowlisted static reading layer under `site/docs/`:
eleven complete documents and their byte-exact original Markdown, one index,
source commit/blob/checksum bindings, safe relative links and eight navigation
languages with explicit source-language fallback. The immutable source commit
is `abf973b989720cbba4fab734cc19e60c3277b8df`; authoring requirements are separate
from product runtime dependencies. See the implementation plan and
`docs/project/PUBLIC_READING_VALIDATION_20261114.md` for observed validation and
remaining acceptance. GitHub Pages and existing-Site publication require their
own exact source, deployment and served-byte receipts. Do not promote private
accessory metadata, proposals or provider use into vendor acceptance. Preserve
the normative sources, canonicality, rights and existing audiences.

Issue #2185 prepares a public static contribution register, extending the
proposal in #1936 without implementing its operational ledger. Both issues
remain open. See [the register](../project/CONTRIBUTIONS_REGISTER.md) for
17 catalogued components, grouped supporting work, historical material and
verified external contributions with actual author credit and Codex assistance.
The dated Git index covers 417 reachable commits from 2025-12-12 through
`bba055a72a9bed6b3d46158007bc887706f675f5`. External and conversation history
remain partially reconciled; source acceptance, package publication and HUB
validation are separate. No deployment or security remediation is asserted.
Updates require direct public-source reads, explicit coverage and a reviewed PR.
Private surfaces and diagnostics stay out of the public projection. This note
changes no owner-authority rule or the capability registry's dated observations.

## Mandatory authority boundary

Before interpreting any instruction concerning founder identity, ownership,
constitutional governance, licensing posture, repository administration,
control, assignment, collaboration, or joint ventures, read:

1. `docs/governance/FOUNDER_OWNERSHIP_AND_AUTHORITY.md`
2. `config/governance/owner_identity.v1.json`
3. `docs/context/OWNER_AUTHORITY_HANDOFF.md`
4. `docs/context/SOURCE_OF_TRUTH.md`
5. the active governance issue and pull request

The Founder Ownership and Authority Charter entered protected main in
`30e985226347b4bc59b0e187b96633a09647ca42`, linked to issue `#1861`.
It remains present at the integration checkpoint
`main@260666ce9cdeb7a1b3daf43ba550da549d98f3ce` and identifies:

- **Benjamin Gerrit Hoff** as founder, architect, creator, project owner, and
  final human authority of HUB_Optimus;
- `@Voxterrae`, immutable GitHub user ID `249308740`, as the repository identity
  used under that authority;
- HUB_Optimus as the foundational tool and technological parent platform through
  which Benjamin Gerrit Hoff develops LCDH-OS and the wider ecosystem.

Presence of the Charter on `main` does not by itself change the
machine-readable ratification state. The current
`config/governance/owner_identity.v1.json` remains
`RATIFICATION_PROPOSED`, hardware-backed owner-key enrollment remains pending,
and the remaining enrollment/status work is tracked in existing issues
`#1743` and `#1881`. PR `#1896` reconciles documentation while retaining
that machine-readable state. No operator
may describe the identity record as `RATIFIED` unless the exact protected
change, live required checks, explicit owner record, and applicable
cryptographic gate are all satisfied. Draft PR `#1862` is historical proposal
provenance rather than the current merge gate.

## Parent-platform and product boundary

The permanent parent-platform non-transfer condition entered protected main
through issue #1945 and PR #1946 at
`bb9a343ab76000c06ad199e29fbdcceb9ec82f18`.
Use OWNER_AUTHORITY_HANDOFF for the controlling consequence: lawfully owned
new generic programs, operating-system components, products and improvements
remain under Benjamin Gerrit Hoff's ownership and final human authority.
Scoped product licenses and services may be monetized; names, aliases, package
IDs, commercial agreements or technical access cannot transfer the matrix
or create independent project authority. Preserve existing third-party rights,
granted licenses, contributor credit and customer-owned data.

## CODEOWNERS and review policy

`@Voxterrae` is the sole repository-wide CODEOWNER. CODEOWNERS records
review responsibility and owner authority; it does not itself grant legal
ownership or mutate GitHub permissions.

Native CODEOWNER approval must not be configured as a required gate while the
sole CODEOWNER is also the author of owner-created pull requests, because an
author cannot provide the required approval to their own pull request. The
owner-approved review policy is:

- protected-path pull requests and every commit in them must be owner-authored;
- all commits must be verified;
- non-owner general contributions require an explicit `@Voxterrae` approval
  bound to the current head;
- comment-only reviews do not revoke an existing approval, while a later
  change-request or dismissal does;
- all required checks and conversations must be complete before merge;
- force-push and deletion protections remain in place.

The dated 2026-09-14 settings audit confirms one active main ruleset,
`11665521`, with no bypass actors, strict checks bound to GitHub Actions
integration `15368`, signed commits, linear history, squash-only merge,
conversation resolution, and deletion/force-push protection. See
`docs/governance/GITHUB_SETTINGS_PROTECTION_CHECKLIST.md`. Native approvals
remain zero under the owner-only model. Settings and collaborator permissions
are mutable; this dated evidence does not replace a fresh audit before changes.

## Technical contributor boundary

Rodrigo / `@itteamrod` and other contributors may receive explicit technical
review or implementation assignments. Such work does not create ownership,
co-ownership, equity, a joint venture, CODEOWNER status, Write entitlement,
merge authority, repository-settings authority, licensing authority, or
independent constitutional modification power.

Technical review is advisory evidence for the owner. Final ratification,
protected merge, deployment, and any rights exception remain explicit human
owner decisions recorded through the governed repository process.

## Founder Authority Guard boundary

The active Founder Authority Guard executes trusted policy from the protected
base and fails closed. For protected changes it checks:

- repository owner login and immutable numeric user ID;
- pull-request author and every commit author/committer identity;
- current and previous filenames, so protected files cannot escape through a
  rename;
- verified commits;
- a real, owner-authored issue labelled `governance` in this repository;
- current-head owner approval for non-owner general contributions;
- when owner-key status becomes `ACTIVE`, a valid owner SSH signature whose
  exact fingerprint is pinned in the owner identity manifest.

The adapter merged through PR `#1907` at
`5cb923c38e8ec0f45468c29268c79dcc3b06b822` publishes `founder-authority`
on the exact pull-request head and revalidated live test-merge candidate.
A missing, pending, cancelled, or failed check is not approval. The read-only
2026-10-03 audit at `main@bb9a343ab76000c06ad199e29fbdcceb9ec82f18`
confirmed that ruleset 11665521 requires `founder-authority` from dedicated
App `4705710`; the other six contexts use GitHub Actions App `15368`.
The existing App canary job publishes the required dedicated-App context on
the exact head and live test-merge candidate. Its historical job name does not
make the required publisher optional or create another owner.

The dedicated App publisher job must not tolerate errors at job or step level.
A failed authority evaluation or publication must also fail the workflow.
The publisher regression test enforces this visibility boundary; required
contexts, App bindings and approval policy remain unchanged.

The required bootstrap job now uses API-read-only `--validate-only` evaluation.
Its generic GITHUB_TOKEN has no Checks write permission and cannot create or
finalize custom founder-authority checks. Default publication requires the
configured exact dedicated-App identity; no generic fallback remains.
The six Actions job contexts, including the bootstrap, remain required under
the unchanged ruleset. Removing that bootstrap requirement is a separate
migration step, pending App-only hosted validation and owner-governed review.

Actions defaults are already `read/false`; automated PR approval is disabled.
All 15 current main workflows declare explicit permissions and external actions
are pinned to immutable commits. This settings observation does not enroll an
owner hardware key, certify all installed Apps, or settle all follow-up in
#1743, #1881 and #1906. The detailed dated refresh is in
`docs/governance/GITHUB_SETTINGS_PROTECTION_CHECKLIST.md`.

Dependabot version updates cover root GitHub Actions weekly, root pip monthly,
and `/ops/aws/operator-url-intake` npm monthly with one open version-update PR
under issue #2070. This scheduling is separate from enabled security updates;
it does not remediate existing advisories or authorize dependency integration.
All generated proposals require the normal owner-authority checks and review.

### Protected PR metadata sequencing

Follow the [AGENTS.md operating rules](../../AGENTS.md#operating-rules) for
[#2180](https://github.com/Voxterrae/HUB_Optimus/issues/2180). For each live SHA,
paginate `GET /repos/{owner}/{repo}/commits/{sha}/check-runs?filter=all` and
read any matching commit statuses. Match the check's `app.id` to the rule's
`integration_id` and read the PR merge box for the current blocker. Follow the
[controlling owner-authority handoff](OWNER_AUTHORITY_HANDOFF.md).

In [PR #2175](https://github.com/Voxterrae/HUB_Optimus/pull/2175), GitHub
returned HTTP 405 for the
[cancelled bootstrap](https://github.com/Voxterrae/HUB_Optimus/actions/runs/42530085103/job/128882127046).
The targeted retry [succeeded in attempt 2](https://github.com/Voxterrae/HUB_Optimus/actions/runs/42530085103/job/128882863115)
while the overall run remained cancelled. The protected merge produced
[verified commit `eec3c3f078f9`](https://github.com/Voxterrae/HUB_Optimus/commit/eec3c3f078f9b47af7ba7e37570d8087ea7714de).

## Pages Environment review checkpoint — 2026-11-03

Issue [#1743](https://github.com/Voxterrae/HUB_Optimus/issues/1743) records
activation of option B from the [Pages review design](../maintenance/pages_environment_review_design_2026-11-01.md).
Authenticated reads found existing `github-pages` Environment `10953982818`
requiring exactly `Voxterrae` (user ID `249308740`), with
`prevent_self_review=false`, `can_admins_bypass=false` and exactly branch
`main` admitted. The initiator can approve: this is a single-owner hold,
not independent two-person review. These mutable settings need fresh reads.

[Run 41699683380](https://github.com/Voxterrae/HUB_Optimus/actions/runs/41699683380),
attempt 1, source `aed8336db4311f25b0246d19221c8ccb3281ef50`, records
native `rejected` by that owner account. It finished `failure` with no
deployment steps or artifacts: the expected negative test, not a deployment
PASS. Its completion at 20:19:09 UTC is not an exact review-decision timestamp.

At the verified checkpoint, [run 41705548138](https://github.com/Voxterrae/HUB_Optimus/actions/runs/41705548138),
attempt 1, source `9fa3f8a0dbe5ea6919e49240a0df6bac7dbba803`, was
`waiting` for review, unapproved and without steps or artifacts. Keep it held
under the owner's instruction; re-read live main, run, attempt and checks before
any later decision. Positive publication and artifact/served-byte acceptance
remain pending separate authorization and native human approval of the exact
candidate. This handoff PR authorizes neither merge nor deployment; `docs/**`
merges trigger the existing Pages workflow.

Recovery retains the hold and served version; never remove the reviewer,
enable bypass or weaken checks to recover. #1743 remains open for positive
acceptance and hardware-key enrollment. Owner authority,
ratification and the controlling OWNER_AUTHORITY_HANDOFF remain unchanged.

## Operating discipline

- One problem equals one small, reversible pull request.
- No merge, deployment, production mutation, permission change, or ruleset
  change follows from an AI proposal alone.
- Runtime, schemas, benchmarks, infrastructure, customer data, and third-party
  systems remain outside a governance-only change unless separately authorized.
- Preserve evidence and replacement links before closing or deleting superseded
  pull requests or branches.
- Treat claims as unverified until supported by the relevant repository or
  platform evidence.

Issue `#1881` is the current owner-facing reorganization ledger. Its execution
order and safety gates remain controlling for the open pull-request portfolio.

## Project intelligence surface

Governance issue `#1901` and PR `#1903` define a new repository-intelligence
surface without expanding the executable runtime or changing `/operator/`.
Future operators must treat these artifacts as one synchronized snapshot:

- analysis baseline: `main@30e985226347b4bc59b0e187b96633a09647ca42`,
  tree `fabb9da1fdb6979df0bc764017752f118088e69f`;
- knowledge graph: `obsidian-HUB_Optimus/`;
- structured browser model: `site/obsidian-HUB_Optimus/system.json` plus declared
  fragments;
- static Pages route: `/obsidian-HUB_Optimus/`;
- update contract: `obsidian-HUB_Optimus/98_META/Update Protocol.md`;
- focused validation: `python -m pytest -q
  tests/test_project_intelligence_site.py`;
- public-route validation: `python -m pytest -q
  tests/test_public_site_links_and_contrast.py`;
- JavaScript syntax validation: `node --check
  site/obsidian-HUB_Optimus/app-graph.js` and `node --check
  site/obsidian-HUB_Optimus/app.js`.

The Obsidian notes and browser explorer must remain derived from the same model
and preserve `CONFIRMED`, `INFERRED`, and `UNKNOWN` distinctions. A future
architecture-relevant change requires a model delta, affected-note updates,
web-model synchronization, focused tests, and normal protected review.

Until the exact reviewed PR is merged and the Pages workflow plus served URLs
are inspected, source presence proves neither production publication nor the
live state of `/`, `/operator/`, or `/obsidian-HUB_Optimus/`. Repository state,
Pages deployment state, and externally served bytes remain separate claims.


## Project intelligence v1.1 release channels

Issue #1912 and existing PR #1913 reconcile the graph-search, impact-focus,
zoom/pan, and evidence-bound learning increment with protected main. The stable
route is /obsidian-HUB_Optimus/; /obsidian-HUB_Optimus-v1.1/ is its complete byte
alias. The frozen /obsidian-HUB_Optimus-v1.0/ recovery route preserves verified
historical Git bytes recorded in site/obsidian-release-channels.v1.json.
These retained public release channels are intentional, not disposable duplicates.

The semantic model remains a dated observation of main@30e985226347b4bc59b0e187b96633a09647ca42.
The inventory and delta in this integration describe protected main@c7d08b78d38148ffc6f84b9f2dd8541149d224ff.
They do not claim automatic freshness or certify live external infrastructure.
Regeneration uses tools/project_intelligence/repository_intelligence.py with an
explicit reviewed source commit; synchronize the v1.1 alias after updating stable
assets. Run the Project Intelligence site, v1.1, release-channel, and public-route
tests, then inspect the actual deployment run and served bytes. Browser graph
interaction does not execute the Python simulator or enable URL retrieval.

## Public surface capability registry boundary

Issue `#1888` governs reconciliation between the canonical repository, the
public GitHub Pages artifact, and the protected Sites mirror. Pull request
`#1889` is the foundation record for the human-reviewed capability registry and
its validation contract. The current merge, deployment, and receipt state must
always be read from the exact issue, pull request, commit, checks, and Pages run;
this handoff does not turn a draft or proposed SHA into merged evidence.

The foundation paths are:

- `site/data/capability-registry.v1.json`;
- `site/data/capability-registry.v1.schema.json`;
- `docs/architecture/public_surface_sync.md`;
- the focused registry tests.

The registry separates a public static surface, a public browser runtime, a
production service, production writes, and live external transport. It must keep
merged evidence distinct from draft pull requests, draft stacks, and issue-only
work. Evidence type, reference, immutable commit, repository path, and URL must
remain mutually consistent and testable.

The existing Pages workflow is triggered by changes under `site/**` and
`docs/**`, but deploys the exact `site/` artifact. Therefore any merge of the
foundation requires an explicit owner decision that covers the resulting Pages
deployment and a post-merge receipt for the merged commit, tree, workflow run,
and public registry/schema resources.

The visible presentation slice keeps the existing eight methodology/prototype
surfaces and adds a separate `in-development` section aligned with the reviewed
registry. `products/README.md` is the repository catalogue; its exact component
IDs, source states, lifecycle states and first immutable evidence references are
checked against that registry. It is navigation and a dated source observation,
not a release, support or deployment certificate.

Windows alpha, the separate static web pilot and Linux are separate Browser
entries. The existing web pilot can perform an explicit Wikipedia request; its
browser-runtime/transport flags describe that prototype, not a native Browser
release or a production service. Linux remains issue-only at the reviewed source
snapshot. Search separates its finite local catalogue from operator-configured
Web providers. Relay activation remains blocked. Admin Gateway, Evidence Lab,
Connect and Global Graph retain their recorded execution boundaries.

Publication and synchronization remain separate receipt-backed operations:

1. the visible presentation must pass its scoped pull-request checks and must
   not present draft or issue-only work as live;
2. the protected Sites mirror must be synchronized only after the canonical
   presentation change is reviewed, merged, deployed, and bound to an exact SHA;
3. Sites publication must preserve its approved audience; access changes,
   tenant mutation, new external transport, and production-service writes
   require their own explicit owner authorization.

Until those slices have exact repository and platform evidence, future operators
must continue to describe GitHub Pages as the canonical public static surface
and Sites as a non-authoritative, separately synchronized mirror.

## EC2 validation-log attestation

The implementation in PR #1857 binds every newly validated production release
state to the complete validation log SHA-256 and its final non-empty result.
Preflight, deployment and rollback reject replaced, truncated or result-divergent
logs using one no-follow regular-file snapshot, canonical UTF-8/LF text and
mode 0600. Explicit legacy schemas retain their documented compatibility.
This code integration does not certify a deployed host or authorize the blocked
operation in #1831; dependency, locking and recovery hardening remain separate.

## xAI / X Signal Bridge Foundation Boundary

Issue #1874 introduces an isolated phase-one prototype under
`hub_optimus/connect/`; the complete boundary is documented in
`docs/architecture/xai_x_signal_bridge.md`.

- The configured project display handle is `@HubOptimus`. This declaration
  is not authenticated account ownership or stable authorization. No account `user_id` is asserted in the
  repository; a future live write must bind `GET /2/users/me` to a separately
  approved stable ID.
- xAI remains an optional analytical witness and X remains an optional public
  signal source / governed publication destination. Neither gains authority
  over evidence, governance, decisions, or publication.
- Provider, source, and publisher boundaries are separate. Provider and source
  adapters default to disabled and accept only caller-injected transports; the
  repository ships no SDK, HTTP client, credential loader, or live transport.
- The xAI plan is public-project-data-only, uses an opaque model reference,
  fixes the API surface to Responses, and sets Responses state/history
  `store` to false. That setting does not imply Zero Data Retention; an
  optional future transport policy requires explicit ZDR-header attestation.
  The public classification remains a caller assertion. The dormant result
  contract preserves `encountered` versus `inline_cited` citation scope for a
  future reviewed tool policy; phase one enables no provider search tool.
- X read-side records retain IDs as strings, observed/reference URLs,
  timestamps, content-addressed provenance and evidence-reference digests,
  edit history, and a normalized-text digest. The package does not copy the
  observation body into the persistable record; caller/transport retention
  remains external.
- X publication planning defaults to disabled. When enabled, it remains a pure
  `DryRun` planner bound to `@HubOptimus` and an exact deterministic payload
  hash. It has no publish method or network transport.
  Only a standalone text payload is planned; replies, mentions, quotes, DMs,
  likes, follows, reposts, trends, drafts, client data, unresolved risks,
  affiliation claims, and unratified commercial commitments fail closed.
  Bare domain-shaped text that X may autolink also fails closed; outbound links
  must use an exact declared public HTTPS URL.
- Human-supplied gate flags constrain planning but do not verify themselves.
  A future live write requires a separate issue, stable OAuth account binding,
  exact human approval, an immutable HUB Gateway receipt, and post-check
  evidence. Merge does not authorize that phase.
- The package is not wired to the scenario runtime, Semantic Engine, Operator,
  browser, EC2 layer, or deployment. LCDH-OS and customer data remain outside
  the boundary.
- The existing External AI Review Protocol remains unchanged. This phase does
  not activate automated external review, feed model output into Core, or
  create an autonomous source of truth.

## EC2 dependency lock boundary

PR #1858 binds the retained EC2 environment to separate runtime and validation
locks for Linux x86_64 CPython 3.12. Exact versions, reviewed wheel hashes,
sealed no-follow lock snapshots and path-identity tokens constrain installation.
Ambient pip settings, mutable pins, extra distributions and bootstrap pip are
rejected; the expected package inventory and base Python identity are checked,
including after tests. The combined lock digest, tier and path enter release
state. CI compares two offline installs and rejects a deliberately corrupt wheel.
The root requirements remain the portable authoring tiers. This source-level
change does not complete the separate locking/isolation/recovery gates or
execute the blocked host operation in #1831.

## EC2 isolated validation and release authority

The reviewed operator entrypoint launches Bash with an allowlisted environment.
Source verification reads and authenticates commit, tree and blob bytes directly,
including drift hidden by index flags. The validation supervisor records actual
pytest execution, rejects surviving descendants, and compares source and venv
manifests before and after validation. Root execution drops the worker to nobody;
the sealed worker descriptor grants that selected UID read ownership before exec.
Hosted regression tests exercise the unmodified UID transition and descendant
cleanup as well as the portable isolated fixtures.

Deploy and rollback recheck live HEAD, source and venv authority for participating
releases before mutation. Legacy adoption records source and venv digests in the
incompatible exact adopted-legacy-current-v2 schema and postvalidates publication.
API/core launchers disable bytecode writes; core tests disable pytest cache writes.
This code integration does not certify a live host: #1854, #1855 and #1831 remain
separate operational gates.

## Admin Gateway API boundary

Existing PR #1871 adds the isolated FastAPI reference service, allowlisted
operation catalog, tenant-bound EasyAuth parser, additive Reader/Mutator roles,
semantic plan hashing and product tests. DryRun is the default. Its hash excludes
execution mode while retaining operation, normalized parameters, mutation,
risk and catalog version. Switching mode alone grants no permission: mutation
still requires the caller role, matching receipt and configured executor.

The reference executor remains disabled for live operations. The package has
its own Python environment and workflow; do not mix those dependencies with
the root EC2 lock. #1869 and dependent PRs retain tenant deployment, approval
expiry/replay, durable idempotency, audit and runbook boundaries.
Windows product validation passed 33 synthetic tests before protected review.

## Admin Gateway PowerShell boundary

Existing PR #1872 adds the allowlisted Exchange runbook and PowerShell/Pester
contract. Mutation previews return before module import, certificate access or
connection. Delegate and approval inputs are checked before connection; failed
mailbox/store probes return structured diagnostic warnings. Read diagnostics
still require an explicitly configured tenant connection outside synthetic tests.

The API executor remains disabled. Runbook publication, tenant credentials,
resource scoping and containment of direct Automation invocation remain under
#1869 and later delivery gates. The Windows validation uses synthetic command
responses; it is not a live Exchange execution record.

## Historical handoff archive

The previous broad handoff is preserved byte-for-byte at
`docs/context/AI_HANDOFF_HISTORY_PRE_1862.md` using the original blob
`3cc2fa26786f8d0ddaa3b13e081cc7be14996c38`.

That archive is historical evidence, not current authority. It may contain stale
operational states, superseded role descriptions, old branch heads, or claims
that require re-verification. In particular, any passage assigning Rodrigo or
another contributor independent CODEOWNER, Write, merge, governance, ownership,
or modification authority is superseded by the owner-authority records and the
current active issue/PR evidence.

Technical boundaries retained in the archive must be checked against their
linked issue, pull request, current commit, and live platform state before use.

## Operator owner/team OIDC integration boundary

PR #1844 adds a separately configured single-tenant Entra owner/team boundary for the exact private Operator origin. Public Pages remains browser-local and sends neither pasted source text nor URLs during intake. Private routes require the configured OIDC roles, loopback gateway, Redis session store, TLS and rate/SSRF controls. The merged browser-local atomic claim workflow remains available. Code integration alone does not deploy Entra registration, DNS, TLS or EC2 services; #1831 and #1835 retain live deployment and acceptance evidence gates. Founder identity and ownership records remain unchanged.

## Operator URL-intake canary integration boundary

Issue #1917 and PR #1918 track the disabled AWS infrastructure candidate under
`ops/aws/operator-url-intake/` and its validation/prepare/execute/stop workflows.
The canonical Operator retains the single-tenant Entra owner/team boundary,
private sign-out and cache isolation, and human-confirmed atomic claim workflow
from protected main. Founder identity and ownership records remain unchanged.

The Cognito auth helper and empty, disabled runtime configuration are dormant
assets: canonical `site/operator/index.html` does not load them and `sw.js` does
not precache them. Changing `enabled` alone cannot activate this candidate.
Frontend wiring and a response adapter remain pending under #1917. They must
preserve cookie-authenticated same-origin `/api/intake` and its versioned
`operator_public_intake.v1` envelope while separately validating the canary's
Bearer-authenticated `/intake/url` response. Callback scrubbing, network-only
configuration, cache exclusion and an exact active-worker version gate require
reviewed evidence before any private browser canary. Issue #1917 remains open.

The infrastructure path remains phased through foundation, controls, private
and deactivate, with separate preparation/execution/emergency-stop roles and
immutable asset/change-set provenance. Historical v0.4 evidence does not attest
the reconciled tree or a current canary release. Read current validation from
the exact PR head and checks. Integration grants no temporary Cognito identity
exception and lifts no #1831 or #1835 gate: exact merged-SHA authorization,
identity, roles/bootstrap, current cost/credit headroom, confirmed alerts,
private-window approval and rollback evidence remain required before AWS.

## Optimus Windows 0.3.3 integration boundary

Issue #2045 and PR #2047 carry the current Windows/Search integration record.
The initial Windows and Search import preserved the source blobs from
`5ed8785c5be011dba943371d87de4c4dd074a2c5` exactly in the integration branch
based on current main.
The integration candidate then incorporates the focused corrections reviewed
under #2049, #2050 and #2051: direct SearxSearchProvider transport to the
operator-configured SearXNG endpoint without ambient proxies, retaining normal
TLS certificate validation; load-only recovery of an otherwise valid oversized legacy
endpoint while retaining the other valid settings; and exact LF/CRLF byte pins
for the three public help records accepted by the release packager. Loading
leaves the settings file untouched; the next ordinary save, including an
application or tab close, may persist the disabled endpoint as null.

The unsigned feature-stack commits remain historical proposal provenance
rather than commits introduced by this integration. Existing contributor
attribution and third-party notices remain in place; verified GitHub commits
do not constitute hardware attestation. Historical source manifests remain
unchanged snapshots. The current candidate inventory and local validation are
recorded in
`products/browser/windows/SOURCE_MANIFEST_WINDOWS_INTEGRATION_2026_11_01.json`
and `products/browser/windows/docs/VALIDATION_WINDOWS_INTEGRATION_2026_11_01.md`.

Use the exact product SHA, component ProductVersion verification and separate
service/GUI reports in #2045 for native acceptance of an integration candidate.
The upstream cold runs 41331622526 and 41332021001 validate their stated source;
source equivalence or Linux tests alone do not prove a later native execution.
The corrected local candidate passes Core39, Windows Search59, Privacy28,
backend48 and 23 packager tests on Linux. Focused correction review found no
outstanding Critical/Important finding; final review, required CI and fresh
Windows service/GUI execution still need the exact integration candidate SHA.
The manual protected workflow remains owner-only, read-only and isolated.

The local help index is finite; no operational SearXNG/public-web coverage is
inferred. Windows CNG signing keys are nonexportable and explicitly deleted on
normal owned-host shutdown, but abrupt termination or deletion failure may leave
an orphan key. Physical Windows10/11, spoken Narrator/NVDA, complete cookie
isolation, binary signing and public distribution retain their own acceptance
gates. Founder ownership, licensing posture and the controlling
OWNER_AUTHORITY_HANDOFF boundary are unchanged.

## Provider-result visibility continuation

Issue #2061 continues the owner-scoped Windows/Search repair. The preceding
integration #2047 and pilot pin #2055 are merged; exact product
`4c9ee43aa2a435abc18a6c63399fb2a99a698e58` passed174 native checks in
run41338890297, with packaged service/GUI and normal cleanup. This is historical
acceptance for that exact source, not for the correction described below.

The selected provider now has priority in the bounded result list; safe matching
bookmarks fill unused slots. Previously twenty matching bookmarks could hide
every successful Web/Index result. Deduplication prefers the actual provider's
destination/title/source. Provider errors still remain visible and eligible
bookmarks remain available without querying a fallback. Limits, authenticated
local TLS, token handling, cancellation and private bookmark omission are retained.
The priority regressions produced60/66 before the fix and66/66 after it on
Linux. The eighth new regression then exposed submission-time bookmark mutation
(66/67); capturing the input snapshot brings the final Search suite to67/67. Fresh exact-source native acceptance, required CI and final review for
this increment are recorded in #2061, rather than inferred from the earlier run.

Issue #2062 separately prepares a loopback-only disposable real-Web cloud test.
No production SearXNG endpoint is configured by this result-order correction.
Physical Windows10/11, spoken accessibility, upstream availability, code signing
and public distribution remain separate gates. Owner identity, ownership,
licensing and the controlling OWNER_AUTHORITY_HANDOFF are unchanged.

## Optimus isolated real-Web acceptance proposal

Issue #2062 scopes an owner-only manual public-repository/main Ubuntu24.04
acceptance job. It checks out the reviewed harness, exact product and official
SearXNG source separately, then uses a temporary loopback-only upstream with
only the ordinary Mwmbl APIv1 adapter. The public typed Core client and real
owned SearchHost submit only the fixed Python and Firefox cases with empty
bookmarks, require SearXNG provenance and a relevant official HTTPS destination,
and fail on missing, irrelevant, rate-limited or unresponsive evidence.

The proposal creates no persistent endpoint or application default, changes no
ranking, and provisions no paid resources. Both manual QA workflows select the
native-accepted product0790e0977c170ff8507bb73e0ec7b6e166755892; the existing
Windows workflow also fixes checkout/build source literally. Both source inputs
are confirmation-only; another candidate needs a protected pin update, avoiding
unreviewed code execution in main's cache context. Existing authorization, runner,
permission, timeout and profile safeguards remain. Source, workflow,
upstream and resolved dependency provenance remain distinct; direct requirements
pins do not establish a hermetic transitive lock. Curated reports and exact-owned
cleanup are mandatory. Local synthetic tests do not establish real-Web relevance;
independent review found two startup/cancellation defects, now covered by real
symlinked-venv and actual-wrapper signal regressions. The final Python suite is
44/44 after additional source-trust regressions; required checks and a separately attributed cloud run remain pending.
See `products/browser/search/docs/REAL_WEB_SMOKE_2062.md`. The separate
ranking correction remains under #2061; existing owner-authority and acceptance
boundaries remain unchanged.


## Real-Web first execution and diagnostic correction — issue2062

- Protected PR2068 merged3652228c1cbbc2155bc44ba5280a396ab71312f6, full tree equal27d70040. Final CI2654 tests+1661subtests passed,7required correct publishers and6CodeQL analyses+aggregate success,0unresolvedthreads.
- Actual run41362456275/job125015536500 attempt1 verified workflow3652228/product0790/SearXNG8b35, SDK10.0.403/deps/build/self26 passed. Execution exited2; Actions Bash-e skipped publishing redirected JSON. Internal cause, query contacts and cleanup are unknown; real-Web acceptance remains blocked.
- Follow-up captures code in OR-list, publishes the curated report even on negative output, returns original code. Closed qa_mode defaults startup-only: only SearXNG/query-free health, no product/probe search, distinct startup-ready status. Fixed diagnostic stage/readiness/exit/probe-attempt fields and a closed startup error category from bounded private stderr inspection; no raw text is published; existing product pin, authorization, relevance and no-bypass policy retained. Actual Actions-shell negative fixture was RED then GREEN; local suite55 passes.
- Next: independent review, fresh protected CI/merge, startup-only main execution. Do not infer acceptance or automatically resubmit the uncertain first query run. No persistent endpoint/new resource/paid service. OWNER_AUTHORITY_HANDOFF remains unchanged and controlling.


## Search relevance evidence correction — issue2062, 2026-11-03

The owner requested continued launch repairs with Microsoft infrastructure as the
default. Current mainaed8336db4311f25b0246d19221c8ccb3281ef50 retains the
browser/search implementation validated at36c34f4; the historical real-Web
run41363931459 remains blocked by its combined relevance criterion.

The QA probe previously derived both domain and topic diagnostics from a single
combined match. It now reports an independently found allowed official domain,
an independent title-topic match and a pairedMatch boolean. A query still passes
only with an error-free typed response, nonempty all-SearXNG results and domain
plus topic in the same result. Separate matching results never combine to pass.
The supervisor requires the new exact evidence shape and rejects contradictory
paired/pass claims even when the outer report is already blocked. No raw title,
URL or error message is added. Old historical reports are not reinterpreted.

Synthetic regression evidence: C# self-test first blocked at check27 for an
official-domain-only candidate; final33 checks pass. Python contract fixtures
first failed for the missing pairedMatch shape; three contradictory-evidence
cases then failed after shape acceptance and pass with the consistency checks.
Final65 focused Python tests pass. The probe compiled with no warnings/errors
against21 Core files whose blob IDs match current main. No new upstream query,
fallback, endpoint, criterion relaxation, product pin update or cloud resource.
Microsoft-first launch planning remains separate coordination under2021; a new
Azure remote-service contract cannot reuse the local loopback profile boundary
unchanged. OWNER_AUTHORITY_HANDOFF remains controlling and unchanged.

Fresh review found that a suffix-based report-domain check could accept a raw
URL ending in an official domain, and arbitrary upstream subdomain labels could
carry private-looking text. Producer diagnostics now project onto a closed set
of known public names or the matching fixed root. The curator accepts exactly
those labels. Qualification still accepts the same proper official subdomains;
only published evidence is projected. Producer privacy self-check32 and two
curator fixtures failed before this fix, then passed; final33 C# checks and65
Python tests pass. No Critical/Important review finding remains after the
verified fix pass. No external request was made to test it.


## 2026-11-03 — Public Search pilot data for Microsoft-first launch (#2081 / #2079)

- Eight finite Spanish Optimus-authored summaries now refer to two immutable public HUB documents and six official Microsoft accessibility, identity and Azure pages checked on2026-11-03. This is a separate explicit catalog; frozen three-document packaged help, release pins, runtime/TLS/HMAC/loopback, providers and client source settings are unchanged. It is not Web coverage, Microsoft endorsement, automatic DLP or remote article-byte verification.
- A fixed-input offline stdlib builder validates exact HTTPS references, strict shapes, UTC revision and content-bound provenance before exclusive new-file creation. Four fixed ZIP members use canonical UTF-8/LF JSON, stored bytes and fixed metadata; no platform-dependent imported index. No profile scan, crawl, credentials, upload, activation, paid resource or automatic user-profile import.
- Observed Python: initial missing-feature RED,36 mutation/parser RED cases before validation; initial45 pilot tests passed; after the review corrections, final50 pilot tests and together with the unchanged real-Web harness115 pass. Archive generation and an independent exact-member/checksum verification succeeded; the extracted catalog imported with the real unchanged .NET CLI, exit0. ZIP10803 bytes SHA256ea9b29929d22fd6604b345c9d4f67f4540281cf7337ad3edb6e793d957d6fa98; canonical catalog8294911789f69f2c1262c80153ca0dddd6189e9a198b586f5fbb3beeb0d665ec.
- All11 backend runtime source blobs independently match maind77ede8; baseline48/48 Linux tests passed. The three new real-CLI tests first failed against an empty catalog (48/51), then exercise eight expected topic URLs, unrelated single-token empty results, repeat-import byte equality on one platform and malformed/duplicate rejection preserving prior output. Final complete backend suite51/51 passed, exit0; independent review is recorded on the scoped PR before integration. Windows-specific CNG checks remain platform-skipped locally; no new native Windows acceptance is claimed.
- The source/provenance sidecar is reviewed independently of CatalogStore: the existing importer does not enforce its trust assertion. Checksums prove package integrity against a trusted revision, not publisher authenticity alone. An interrupted exclusive output write may leave an incomplete ZIP, which must be verified before import and is never automatically overwritten/deleted.
- Fresh whole-branch review:0Critical/2Important/1Minor. Both Important findings fixed in one RED/GREEN pass: ASCII-only timestamp digits align with the real .NET importer; the documented verifier uses explicit exceptions under optimized Python and checks the trusted external digest before opening the archive. Four new adversarial cases failed before correction; all50 pilot checks now pass. The Minor archive-guide revision wording remains deferred to release/publication metadata; the sidecar sourceRevision identifies reference articles, not the new guide.
- Future Azure Blob publication and a separately authenticated remote service remain #2079 gates: subscription, accountable operator, cost, remote contract/abuse controls/update/rollback and deployment acceptance are still pending. The current local host must not be exposed by changing its bind or sharing device tokens. No Azure resource was created. Historical Web run41363931459 stays blocked; no external query/retry/fallback was executed and #2062 remains open.
- Preserve all other current work and OWNER_AUTHORITY_HANDOFF authority. Review, seven latest publisher-bound mandatory checks, complete CodeQL success, exact current base and zero unresolved threads remain pre-merge requirements. Linux/Windows shared contract and #2021 coordination remain visible.


## 2026-11-03 — Explicit Windows public pilot selection (#2083 / #2079)

- Owner approved the proposed Windows load/restore and cloud GUI acceptance via hazlo. Native Index offers explicit fixed-public-pilot loading/restoration. Selection is session-only, visible as Piloto público · 8 documentos; default three-help bytes, profile/settings persistence, backend contract/ranking/TLS/HMAC/loopback and Web/Wikipedia behavior remain unchanged. No provider query/retry/fallback, Azure resource, credential, public endpoint or cost.
- Two fixed bundled public assets are hash-bound; real CLI imports into a newly owned temporary workspace. Imported JSON must semantically equal all8reviewed records (UTC representation normalized) before stopping prior service. Selection serializes with connection, rejects independent responders on preflight/late/reconnect, and requires the actual child post-bind stdout marker plus authenticated health and live owned handle. Atomic launcher cleanup state distinguishes normal confirmed shutdown from an exited/retained handle; only known owned files are removed after confirmed cleanup. Stale tab results are cancelled and busy search eligibility blocks resubmission.
- Portable evidence: initial baseline67/67 Search; missing behavior RED72/75 then75/75; deadline regression74/75 fixed; candidate retention RED75/76 then76/76. Fresh review0Critical/4Important/2Minor; five further regressions RED76/81 then81/81 Search pass in one fix wave. Existing OS fixtures now preserve the production owner's exclusive stdout observer and independent process observation handles; all shutdown assertions remain. FinalCore39/Privacy28 pass against corrected Core, unchanged backend51 previously passed:199 portable checks. WPF/helper builds and three self-contained publications succeeded locally; fixed asset hashes match source after all publishes. Cross-compilation is not Windows execution.
- GUI negative fixture changed by explicit ruling: no mutation of caller-supplied publication. After valid8-topic results, hold a read-only exclusive lease on the public asset, invoke actual reload, require generic unavailable-asset error and continued pilot-only result/count, release lease, then empty-result/restore checks. Malformed-byte rejection remains real importer evidence portably. Ordinary owned-ancestor scrolling reaches long cards. Result-click/render uses a loopback bookmark created through the normal guide and is not a public-article offline claim. Native execution remains pending until the protected main job runs and reports are read.
- Corrected product/helper source91ce4863d756f429d8fcae19787e56d166d69b82:13exact remote source blobs,10ownerVerified commits. A separate manual pilot workflow pins that literal and verifies both fixed asset hashes after publication. Initialceab39bc source is superseded and must not be executed as final acceptance. Historical native0790 and real-Web0790 workflows/tests stay unchanged; strict owner/public/main/contents-read/no-artifact/no-cache boundaries remain. Workflow/source identities reported separately.
- Python focused118pass; packaging24pass/107subtests. Local full pytest initially had18collection errors due missing declared jsonschema4.26 dependency, resolved by installing unchanged requirements. Rerun was interrupted (exit130) after stalled quiet progress with3skips, without observed failure/final summary; cause unknown. A guessed nearby EC2marker test independently passed1/1 in0.04s, so no defect is attributed to it. Exact-head GitHub full-suite SUCCESS remains mandatory; local full suite is incomplete, never counted as passed.
- Deferred minors: extreme OS post-kill/import-drain cleanup has no extra final deadline (no observed hang; can leave switching pending); further concurrent Connect/disposal fixture coverage beyond tested load/restore and host cases. These do not establish additional acceptance. Session-only rather than persisted generic import is a reversible scope choice; a future persistence requirement costs separate work. Read-only GUI failure fixture intentionally does not claim malformed-byte GUI evidence.
- Preserve complete main9fa3f8a0 handoff prefix, other work, owner authority and Windows/Linux coordination2021. All7 latest publisher-bound checks,6 CodeQL analyses/aggregateSUCCESS, current base and0threads remain pre-merge gates. Native Windows acceptance is still UNRUN. #2079 remote service/auth/cost/deployment and #2062 relevance remain open.

## 2026-11-08 — Operator Lambda dependency boundary (#2104)

The centralized Lambda builder now checks esbuild's complete resolved input
graph, including tree-shaken inputs, before returning any bundle bytes. It
rejects CDK, constructs, minimatch, glob and esbuild package paths and allows
only genuine Node builtins as external imports in both input and output
metadata. Existing build and verification commands inherit the guard. This is
a statically resolved graph check, not a sandbox for variable runtime imports
or arbitrary source changes; npm package paths remain the current boundary.

The reviewed Lambda bundle bytes and infrastructure package/lock declarations
remain unchanged. This defensive guard does not remediate bundled
minimatch 10.2.5 in aws-cdk-lib 2.273.0 or close Dependabot #21 / #2104. A
supported supplier update, exact installed-tree and audit evidence, governed
review, and a fresh authenticated alert read remain necessary. No AWS mutation,
public activation, scanner exception or GitHub protection change is included.
OWNER_AUTHORITY_HANDOFF remains controlling and unchanged.

## 2026-11-08 — Sites canonical entry pilot (#2131)

External deployment checkpoint: [#2131](https://github.com/Voxterrae/HUB_Optimus/issues/2131)
records the principal Sites version 13 deployed at 18:54:34 UTC from Sites source
`eb434be59f124f00055bd96c42e1a3b18b7d2273`. Its root now opens the
[canonical public portfolio](https://huboptimus.dev/) after the existing platform
access gate. The entry uses `location.replace("https://huboptimus.dev/#")` and
a visible fallback link, both with no-referrer policy. Incoming query, fragment
and origin credentials are not copied. Root GET/HEAD return HTTP 200; this is
browser navigation, not an HTTP 302 redirect.

The published Sites source retains the complete 82-file canonical mirror and
the other 81 public assets unchanged; synchronization reapplies only the
documented root-entry exception.
The canonical GitHub Pages source remains authoritative. Sites access, DNS,
data, dependencies and the build stack are unchanged.

Evidence at this checkpoint: 24 route tests and 5 sync/provenance tests passed;
the native remote build and deployment succeeded. Three local Edge cases
passed, including incoming query/fragment and keyboard fallback without
JavaScript, with the destination intercepted by a synthetic document.
Production HTTP verification at 18:55:51 UTC passed 15 checks: entry HTML intact
apart from the strictly identified pre-existing platform injection, empty HEAD,
preserved aliases/method refusal and Browser/Operator HTML, three exact static
asset hashes and four anonymous denials. No enforcing CSP header was present.
These service requests did not follow redirects or establish authenticated
production-browser, visitor-identity or assistive-technology acceptance.
The full rendered-artifact suite was not run; no unavailable archive digest
is asserted.

Rollback retains version 10, Sites source
`2b3ada980d1193f9e234edf02a3ead2c1de5d588`, restoring the previous mirror
without changing access, DNS or data. Preserve that recovery version.
The other fifteen Sites and their data remain outside this pilot; inventory one
additional Site's source, dependencies and access before a separately reviewed
migration. OWNER_AUTHORITY_HANDOFF remains controlling and unchanged.

## 2026-11-08 — Hosted native Windows suite selection (#2140)

The manual native Windows workflow offers a closed suite selector:
`bootstrap-process` remains the default, requiring the existing 36 tests;
`identity-cng` requires the exact eight reviewed identity tests. Both retain
immutable candidate binding, Rust 1.99.0 GNU, locked/offline checks and unchanged
source/lock verification. CNG output is sanitized even on failure; real test keys
are confined to the disposable runner account under separately approved scope.
See [WORKFLOWS.md](WORKFLOWS.md#native-pilot-windowsyml) for the execution contract.

The exact CNG acceptance completed in
[run 42517098465, attempt 1](https://github.com/Voxterrae/HUB_Optimus/actions/runs/42517098465):
eight identity tests passed, zero failed/ignored, with GNU Clippy/rustfmt and
unchanged source/lock certification. Workflow source
`f34b26828be2b95375cd3951796768d3a7cbb9d8` tested candidate
`10c29771b859d7201d6d82ad1e517bf595ea8b66`; its tree is preserved by source merge
`5263c2c8bc6dcbd36c23c7e042cae61f9169979b` (#2145).
[The sanitized receipt](https://github.com/Voxterrae/HUB_Optimus/issues/2143#issuecomment-6726351126)
records the owned-key cleanup and disposable-runner limits. No new independent
Node, MSVC, TPM/biometric, same-user isolation, enrollment or activation
acceptance follows. Historical bootstrap and Node evidence retain their original
source/run limits.

The additional closed `identity-http` profile requires the exact eight identity
plus seven reviewed HTTP resource tests, with HTTP already `Running` before
each native harness and still `Running` afterward. It issues no service
start/stop/configuration command; the preflight is non-atomic. Its native acceptance completed in
[run 42519467599, attempt 1](https://github.com/Voxterrae/HUB_Optimus/actions/runs/42519467599),
workflow `5d414c90b4bfaf715752b0606b07b8bad3861ce1`, candidate
`a8846f2ac5cbdbe28af88a511042824a54ebc4f4`: all 15 tests passed, zero failed or
ignored, four HTTP Running observations, GNU Clippy/fmt and unchanged-source
certification. [The source integration receipt](https://github.com/Voxterrae/HUB_Optimus/pull/2150#issuecomment-6726675335)
records PR #2150 merged as
`9bf7b31693eeb55515b93cced1692eb9708b0501`, preserving the tested candidate tree.
Owned-resource cleanup assertions and process-exit/runner-disposal limits remain;
there is no URL registration, queue binding, HTTP I/O or secure-channel claim.
No owner's device is authorized by workflow availability.

The closed `bootstrap-peer` profile under #2152 completed native acceptance in
[run 42523268177, attempt 1](https://github.com/Voxterrae/HUB_Optimus/actions/runs/42523268177):
exactly 19 active tests passed and only
`bootstrap_peer::tests::native_child_entry` was ignored from the 20-entry
inventory. Workflow `454415fa2fb698dc6b63548aeb4268e5b1dda05d` tested source
`0d3daba32df1ede4647e406031e7194c94823d48`; source integration #2162 at
`abdc7002cfbd1a4e9220af0bb1632e76f75c95eb` preserves the tested tree.
[The sanitized receipt](https://github.com/Voxterrae/HUB_Optimus/pull/2162#issuecomment-6727124361)
records GNU Rust 1.99.0, locked/offline checks, Clippy/fmt and unchanged-source
certification. Parent fixtures invoke the helper internally; it is never counted
as a passing security test. Only allowed names/fixed statuses and counts were
published. This peer-only run executed no CNG/HTTP tests or HTTP service query.
Fixture cleanup assertions are not an independent post-job resource enumeration;
process loss and runner disposal remain limits. Historical #2048 MSVC evidence
retains its own source/toolchain limits. No arbitrary-client SQOS freshness,
same-user/admin isolation, loaded-image provenance, privileged bootstrap,
owner's-device operation, enrollment or activation acceptance follows.
OWNER_AUTHORITY_HANDOFF remains controlling and unchanged.

Issue #2163 adds the closed `security-descriptor` profile for a separately
reviewed #2147 source candidate on the corrected peer base: exactly 17 passes
(12 native and five pure), no ignored helper, and 13 owned-fixture cleanup
markers. Descriptor-only `--show-output` stays inside private capture; only
allowlisted names/statuses/counts and fixed cleanup outcomes are published.
The workflow binds the fixture parent to a fresh owned directory beneath
validated absolute `RUNNER_TEMP`, requiring local fixed NTFS and a non-SYSTEM
account. Its final cleanup removes only that empty directory nonrecursively;
leftovers or cleanup errors fail without path deletion or raw context output,
preserving primary failures. No CNG/HTTP/peer tests or HTTP query run in this
profile. Exact native acceptance completed in
[run 42527287881, attempt 1](https://github.com/Voxterrae/HUB_Optimus/actions/runs/42527287881),
job 128873597433: 17 passes (12 native and five pure), zero failed/ignored/measured,
13 cleanup receipts, exit zero and the owned parent empty and removed. Workflow
`15c495537d1f0b9731ee40c47c64e710c1cf0b54` tested source
`f4666c3ad5bd9a20f65f9c6acae466f0a858b5bb`; integration #2167 at
`1893f12d04328204a125f4f29af9074da82ee69f` preserves the tested tree
`292e600463a772b33f3ac133c23e72143e803937`.
[The sanitized receipt](https://github.com/Voxterrae/HUB_Optimus/pull/2167#issuecomment-6727681826)
records Rust 1.99.0 GNU, fmt, locked/offline Clippy with warnings denied and
unchanged source/lock certification. Detailed hash tables were not independently
exported. The 13 markers establish fixture assertions, not global VM cleanup,
protected ancestry, same-user isolation or activation; process loss remains
bounded by runner disposal. No owner's-device operation or authority change is
included; no full-crate or MSVC result is inferred.

Issue #2169 adds a closed `service-identity` profile for the separately reviewed
current SCM source preserving the original implementation: 14 exact inventory
names, 13 active passes (eight pure and five native), and only its owned child helper ignored.
The helper is never a passing security case; its literal reason is distinct from
the peer helper. Candidate/workflow SHA binding, locked GNU tools, fmt/Clippy and
source/lock integrity remain mandatory. Output is privately captured, including
SCM inventory/execution invocation errors; only normalized names/statuses/counts
and provenance are published. Exact-source native SCM acceptance remains pending.
The native cases use actual query-only local SCM access with exact 1060 for the
absent fixed service and retained current/owned-child observations. A pure policy
match is not a real installed-service positive. The profile runs no CNG/HTTP/peer/
descriptor tests, HTTP query or NTFS fixture-parent operation; it starts or
configures no service and performs no owner-device operation. Checked owned-child
cleanup and process-loss/runner-disposal limits remain; no service isolation,
loaded-image provenance, enrollment or activation follows. OWNER_AUTHORITY_HANDOFF
remains controlling and unchanged.

## 2026-11-08 — Native-search WPF regression validation (#2151)

The existing manual Optimus Windows smoke binds a reviewed source commit/tree
for the reconciled #2106 change and adds 13 WPF handler/state scenarios. It
retains the complete native TLS suite and 22 identity cases, including the
#2112 delayed-health regression, production suites and packaged-service checks.
The source literal remains confirmation-only; workflow and product SHAs are
reported separately. See [WORKFLOWS.md](WORKFLOWS.md#optimus-windows-smokeyml).

The new project links the actual App C#/XAML and Core, using synthetic in-memory
HTTP and owned temporary settings. It compiles visibly before captured execution
and requires all 13 exact case names, final summary and zero exit. The test uses
an unshown window and owned invisible HWND; an interactive disposable runner
and absent default profile remain mandatory. No WebView2 engine, SearchHost or
external provider is started by these WPF cases.

The single hosted #2151 acceptance completed in
[run 42521616529, attempt 1](https://github.com/Voxterrae/HUB_Optimus/actions/runs/42521616529),
workflow `6d3cf67469233d3177fc59dd76232df3e9774b73`, source
`b996f26238f3ea79becf3d6b320bec7781c80077`:
[the sanitized receipt](https://github.com/Voxterrae/HUB_Optimus/issues/2151#issuecomment-6726995099)
records 79 native cases including all 22 identity cases, 13 WPF cases, 43 Core,
28 Privacy, 82 backend and all six packaged-service checks passing, including
owned-process exit and temporary cleanup. SDK 10.0.403, Windows Server 2022
image 20261101.353.1 and the interactive preflight were recorded; compilation,
execution and reports succeeded with no cleanup failures. The run used gui=false.
Raised events and a reconstructed callback subscription do not accept physical
keyboard/focus, visible UIAutomation, Narrator/NVDA, CreateTabAsync initialization,
packaged GUI, physical Windows 10/11, provider relevance or distribution.
The wider #2106/#2021 and real-Web #2062 acceptance remain separate. Missing or
blocked evidence is not PASS. No owner's desktop execution or activation is
authorized; OWNER_AUTHORITY_HANDOFF remains controlling and unchanged.

The inactive authenticated Brave gateway reconstruction is scoped by
[issue #2157](https://github.com/Voxterrae/HUB_Optimus/issues/2157), preserving the
seven executable source/project blobs from #2114 on current main. The existing
Brave offline workflow's core runner now requires complete adapter59/59 and
gateway39/39 console results when the gateway is present, using the unchanged
Linux loopback-only namespace, fixed SDK, cleared environment and empty NuGet
sources. The first hosted [run 42523008579](https://github.com/Voxterrae/HUB_Optimus/actions/runs/42523008579)
used source `a6b372c33ad1a3b7d19229beb8a3bd5fe92bbd2e` and harness
`80cc82e31bd8791d7929d191f1fd70e33fa82363`: adapter59/59 and gateway39/39,
both Release builds with zero warnings/errors and no provider activation.
This is historical evidence for those SHAs, not acceptance of a later head.
Historical adapter-only candidates explicitly report the gateway as
not run; Windows would register37 gateway cases and is not claimed here.
Require fresh hosted results for the final source and harness SHAs before
integration; historical local39/39 is not current CI or live-provider evidence.
The source remains an explicitly started loopback library with synthetic test
providers: no live Brave key/request, paid service, production host, Windows
wiring or runtime activation. #2108 remains open; #2062 remains unchanged.

## Hosted relative NTFS fixture validation (#2178)

The manual Windows workflow adds a closed profile for the reviewed #2219
source. It binds the candidate and workflow SHAs separately, tests 15 native
fixtures and 13 pure cases, and requires the empty owned fixture parent to be
removed and source/lock digests to match after execution. Record the first
successful owner-dispatched run on the integrated workflow before accepting
the source. #2010, #2178 and #2219 remain open pending their respective
acceptance. See [the workflow contract](WORKFLOWS.md#native-pilot-windowsyml).
