# ECHO human-eval durable ingest

Public `POST /api/human-eval` commits CSVs into
`238Plutonium/openreview` under **`evaluation/human_eval/submissions/` only**
via the GitHub Contents API (no local `gh` CLI / ngrok).

## Auth / limits

- Shared secret header `X-Echo-Submit-Secret` (must match Cursor secret
  `HUMAN_EVAL_SUBMIT_SECRET` and `docs/human-eval/submit-endpoint.json`)
- Allowlisted CORS origins only (`238plutonium.github.io` + local preview)
- Per-IP rate limit (8 / minute)

## Secrets (Cursor App Secrets — never paste into chat)

| Name | Purpose |
|---|---|
| `OPENREVIEW_INGEST_TOKEN` | Fine-grained PAT with Contents write on openreview |
| `HUMAN_EVAL_SUBMIT_SECRET` | Same value as `submitSecret` in `docs/human-eval/submit-endpoint.json` |

Optional: `OPENREVIEW_REPO`, `OPENREVIEW_BRANCH`.

## Local

```bash
cd human-eval-ingest
npm install
HUMAN_EVAL_SUBMIT_SECRET=dev OPENREVIEW_INGEST_TOKEN=… npm run dev
```
