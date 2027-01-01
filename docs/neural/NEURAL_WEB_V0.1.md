# Neural Fabric — Web v0.1 implementation note

**Status:** isolated static prototype; published to a review branch only; not merged or deployed.
**Target path:** `site/neural/`
**Intended URL, subject to Pages configuration:** `https://huboptimus.dev/neural/`

## Purpose

Provide a visible, reviewable first increment for Neural Fabric: positioning, a source-ownership map, an evidence-reference explorer and a deterministic synthetic-data lab.

## Visual identity

The page follows the existing Operator design language: near-black/navy surfaces, the shared amber signal color (#d6a44f), subtle technical grid and radial glow, translucent amber borders, rounded panels, system/Inter typography and visible keyboard focus. Neural keeps its own information architecture and components; this is a shared visual system, not a copy of Operator's application.

## Architecture represented

1. Source adapters are opt-in and require a published contract, owner, authenticated principal and read permission.
2. Evidence references retain identifiers, versions, timestamps and hashes. The prototype does not copy source records into a persistent ledger.
3. Correlation is limited to explicit fixture relationships.
4. Derived read models expose `observed`, `inferred`, `unknown` and `stale` as distinct states.
5. Recommendations are non-executable and require human review.

## Non-goals

No event broker, new database, vector store, MCP server, LLM provider, production connector, command path, device control, email, Notify worker, Reley queue or Operator store integration is implemented.

## Validation checklist

- [x] Static HTML/CSS/JS only; no build tooling.
- [x] Responsive layout and keyboard-operable evidence rows.
- [x] Search and status filtering.
- [x] Synthetic event emission.
- [x] Duplicate event demonstration.
- [x] Invalid payload rejection demonstration.
- [x] Timeout remains unknown, not offline.
- [x] Read-model projection recalculation from in-memory references.
- [x] Reset to deterministic fixtures.
- [x] No fetch/XHR/WebSocket/EventSource or browser persistence APIs.
- [x] No external font or asset imports.
- [x] Automated JavaScript syntax check and dependency-free interaction smoke test in GitHub Actions.
- [ ] Browser matrix (Chromium, Firefox, WebKit) on target deployment.
- [ ] Accessibility audit with screen reader and keyboard-only operation.
- [ ] Review by repository owner and product owners.
- [ ] PR checks and GitHub Pages deployment.

## Audit correction — v0.1.1

The review of the initial implementation identified three consistency defects in the client-side projection:

1. The initial fixture set contained an `unknown` record while the corresponding metric initialized to zero.
2. The event stream merged the evidence index with session events, allowing duplicate presentation and non-deterministic truncation when the record set grew.
3. Search and status filtering could leave the detail panel bound to a record no longer visible in the table.

The current review branch corrects these behaviors:

- Unknown count is derived from the current evidence projection rather than maintained as an independent counter.
- Session events are maintained as a separate bounded presentation stream; evidence records are not re-injected into it during rendering.
- The selected evidence reference is reconciled against the filtered result set; an empty result clears the detail projection.
- Duplicate and invalid-payload counters remain separate from the evidence record count.
- Reset restores the deterministic fixture set and its initial event-stream representation.

These are client-side demo semantics only. They do not establish production-grade event deduplication, schema validation, durable replay, or distributed consistency.

## Verification status

The corrected `app.js`, dependency-free smoke harness and least-privilege GitHub Actions workflow are committed to the review branch. Run #3 (`50023265408`) completed successfully for commit `3ced2267702c21c78a55ae7568c38be62e820ef7`: JavaScript syntax validation and static/interaction projection checks both passed. The first run exposed a reset/filter defect; the defect was corrected and the subsequent run passed. This CI result does not constitute a real-browser, cross-engine, screen-reader, or deployment acceptance result. Those checks remain open.

## Repository integration

Keep all new assets within `site/neural/`; this increment does not modify existing site roots, shared styles, workflows, runtime or contracts.

Pages workflow and custom-domain routing have not been verified in this repository. Do not infer deployment from the existence of this branch or PR. If a later owner-approved integration enables Pages, verify the generated route and deployment status independently.

## Known limitations and governance

- This is a review contribution in `Voxterrae/optimus-webops`, not the canonical HUB_Optimus implementation.
- The canonical destination remains `Voxterrae/HUB_Optimus`, under `site/neural/`, subject to repository write access and owner review.
- No merge, deployment, production connection, acceptance or NF-00 closure is implied.
- The project owner and relevant domain owners must review architecture, ownership and publication before integration.
