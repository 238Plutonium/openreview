# Human-eval score submissions

CSV files written here when a rater clicks **Submit scores** on the public survey.

## Ingest path (durable)

Public sheet → durable `POST …/api/human-eval` (Cursor-hosted ingest or website server) →
**GitHub Contents API** commit into this folder (no local `gh` CLI, no ngrok required).

Runtime endpoint URL is configured in `docs/human-eval/submit-endpoint.json` (read by the sheet).

Fallback: **Download CSV copy** (client-side; always works) and send to the team or open a
GitHub issue titled `ECHO-AI human eval scores…` (Actions ingest workflow).

## Identity notes

| `rater_id` | Role |
|---|---|
| `bz` | Binglin — **primary IAA** |
| `Ranjit Paintal` | **Primary IAA** |
| `Qianyi Li2` | Author — **included in primary IAA / K** |
| `Qianyi Li` | First sheet — supplementary only (not in primary triad) |
| `Kevin`, `aynoymous` | Earlier flat 5/5 sheets (not used in primary IAA) |
| `anonymous123` | Incomplete (1/25) |
