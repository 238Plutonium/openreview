# ECHO human-eval durable ingest

Replaces the fragile ngrok + local `gh` CLI path.

`POST /api/human-eval` with JSON `{ rater, scored, csv }` commits the CSV into
`238Plutonium/openreview` on branch `cursor/llama33-ovh-bakeoff-22b0` using the
**GitHub Contents API** (no `gh` binary required).

## Secret

Set **`OPENREVIEW_INGEST_TOKEN`** in Cursor App Secrets (Dashboard → Secrets).
Use a fine-grained PAT with **Contents: Read and write** on `238Plutonium/openreview`.
Never paste the token into chat or commit it.

Optional:

- `OPENREVIEW_REPO` (default `238Plutonium/openreview`)
- `OPENREVIEW_BRANCH` (default `cursor/llama33-ovh-bakeoff-22b0`)

## Local

```bash
cd human-eval-ingest
npm install
npm run dev
# POST http://127.0.0.1:3210/api/human-eval
```
