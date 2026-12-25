# NF-WEB-02 — Browser, accessibility and evidence contract validation

**Status:** validation in progress  
**Parent implementation:** Neural Web v0.1.1, review PR #34  
**Validation PR:** #35  
**Scope:** static browser experience and synthetic evidence fixtures only

## 1. Objective

Establish reproducible browser-engine, keyboard, responsive and automated accessibility checks before treating the Neural landing/demo as a stable review artifact. This milestone does not connect a producer, introduce runtime infrastructure or close NF-00.

## 2. Browser matrix

GitHub Actions runs the same Playwright scenario independently in:

- Chromium
- Firefox
- WebKit

Each engine must load the static page, exercise the supported keyboard controls, verify filter/detail consistency, validate timeout semantics, check responsive overflow and complete the axe-core scan. Engine-specific results are preserved as JSON artifacts.

The viewport sweep covers 1440, 900, 620, 390 and 320 CSS pixels. This is a targeted regression set, not a claim that every device/browser combination has been tested.

## 3. Accessibility validation

The automated scan includes WCAG 2.0 A/AA, WCAG 2.1 A/AA and WCAG 2.2 AA axe tags. Any reported violation fails that engine's job.

Automated scanning is necessary but insufficient. Manual acceptance remains open for:
- NVDA with Firefox and/or Chrome.
- VoiceOver with Safari/WebKit where an Apple environment is available.
- Complete keyboard-only operation and visible focus review.
- Zoom/reflow at 200% and 400%.
- Contrast verification for interactive states, focus indicators and text over gradients.
- Reduced-motion behavior and reading order.

No WCAG conformance claim may be made solely from an axe pass.

## 4. Evidence state contract — v0.1 fixture semantics

The prototype uses the following distinct state values:

| State | Meaning | Prohibited interpretation |
|---|---|---|
| `observed` | A source-backed observation is represented in the fixture. | Does not imply truth beyond the stated source, timestamp and scope. |
| `inferred` | A derived relationship or conclusion is represented. | Must not be presented as a direct source observation. |
| `unknown` | Available evidence is insufficient to determine the condition. | Must not be coerced to online, offline, healthy or failed. |
| `stale` | The observation exceeds a future, explicitly defined freshness policy. | Must not be silently treated as current. |

The browser demo currently represents these states with synthetic records. It does not yet define production freshness thresholds, trust scoring, conflict resolution or cross-source identity rules.

### Minimum future evidence envelope

Before connecting real producers, the contract must define and version at least:

- `evidence_id`: stable identifier within the producer's namespace.
- `producer_id`: authenticated, owner-approved source identity.
- `schema_version`: immutable schema version for the payload.
- `observed_at`: source observation time, with timezone/UTC semantics.
- `received_at`: ingestion receipt time, distinct from observation time.
- `classification`: one of the explicit states above.
- `subject_ref`: scoped reference to the subject; no inferred global identity.
- `source_ref`: resolvable source record/version reference where authorized.
- `content_digest`: integrity digest with declared canonicalization rules.
- `provenance`: adapter and transformation lineage.
- `uncertainty`: explicit reason or missing evidence when classification is unknown/inferred.
- `retention` and `access_policy`: owner-defined handling and authorization metadata.

This is a requirements checklist, not an implemented schema or approved integration contract. Field optionality, identifier format, digest algorithm, signing, retention and access rules require source-owner review.

## 5. Ownership and safety invariants

- Source systems remain authoritative for their own records and operational state.
- Neural consumes only approved read interfaces and references; it does not create a duplicate event bus, ledger, source database or command plane.
- Recommendations are non-executable and require human review.
- A timeout or missing observation remains `unknown`; it is not evidence that a device is offline.
- Derived projections must retain source references and transformation lineage.
- No credentials, real source payloads, private records or production endpoints are included in this demo.

## 6. Acceptance gates

| Gate | Evidence required | Current status |
|---|---|---|
| Existing static smoke suite | Existing GitHub Actions run for v0.1.1 | Passed for recorded SHA in PR #34 |
| Chromium | Playwright run and artifact | PASS — run 12, audit artifact preserved |
| Firefox | Playwright run and artifact | PASS — run 12, audit artifact preserved |
| WebKit | Playwright run and artifact | PASS — run 12, audit artifact preserved |
| Automated WCAG scan | Zero axe violations in each engine | PASS — zero violations in Chromium, Firefox and WebKit |
| Manual assistive technology | Human test record and environment | Not run |
| 200%/400% reflow | Manual record | Not run |
| Contract approval | Review by source/domain owners | Not requested / pending |
| Canonical repository integration | Owner review and authorized access | Not authorized |

A failed automated check is recorded as a defect to correct, not waived by a successful result in another engine. Browser compatibility remains unverified until all three jobs pass against the same reviewed revision.

## 7. Out of scope

No production connector, backend, persistent store, event broker, vector database, LLM provider, MCP service, email delivery, Notify worker, Reley queue, Operator store, device control, deployment or Azure resource is introduced by NF-WEB-02.

NF-00 remains independently blocked until its required reproducibility artifacts and access conditions are satisfied.


## 8. First real-browser cycle — 2026-12-17

Run 12 (`50025524973`) completed successfully for all three engines on the reviewed source revision:

| Engine | Page / keyboard / filters / timeout | Responsive 320–1440 px | axe-core A/AA |
|---|---|---|---|
| Chromium | PASS | PASS | 0 violations |
| Firefox | PASS | PASS | 0 violations |
| WebKit | PASS | PASS | 0 violations |

The first cycles exposed real defects and were not waived:
- A 390 px decorative hero orbit caused 12 px of document overflow at a 320 px viewport. The mobile breakpoint now constrains the orbit dimensions; the test continues to reject document-level horizontal overflow.
- axe-core identified insufficient contrast for the inferred-state label and log timestamps, plus an accessible-name mismatch on the brand link. Text contrast was raised and the redundant `aria-label` removed so the visible brand text supplies the link name.

The successful matrix is evidence for the tested revision and defined scenarios only. It does not replace manual assistive-technology testing, zoom/reflow review, product-owner approval or contract approval. The manual gates in section 6 remain open.
