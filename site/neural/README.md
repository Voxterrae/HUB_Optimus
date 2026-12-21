# Neural Fabric — Web prototype v0.1

This package adds an isolated static landing page and interactive synthetic-data demo under `site/neural/`.

## Files

- `index.html` — landing page, architecture, evidence explorer and lab UI.
- `styles.css` — responsive visual system using system fonts; no external font request.
- `app.js` — in-memory demo behavior.
- `../../docs/neural/NEURAL_WEB_V0.1.md` — scope, boundaries, validation and integration notes.

## Local preview

From the repository root:

```bash
python3 -m http.server 8000 --directory site
```

Open `http://localhost:8000/neural/`.

No package installation is required.

## Safety and scope

- No network calls, API endpoints, credentials, analytics, backend or external persistence.
- Demo records are synthetic fixtures and stay in page memory.
- Duplicate event IDs are rejected in the demo.
- Invalid payloads are rejected.
- Timeout remains `unknown`; it never becomes `offline`.
- The UI does not issue commands or mutate HUB, Reley, Notify, Operator or Device Bridge.
- No source system is represented as connected or production-ready.

## GitHub Pages

The intended route, if this repository's Pages configuration is explicitly approved and configured to publish `site/`, is:

`https://huboptimus.dev/neural/`

The Pages workflow and custom-domain routing have not been verified in this repository. A successful PR or local preview does not itself mean that the page is deployed.
