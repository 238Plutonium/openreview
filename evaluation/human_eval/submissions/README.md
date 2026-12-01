# Human-eval score submissions

CSV files for rater scores (M=25).

## How raters submit

1. Open the public sheet: https://238plutonium.github.io/openreview/human-eval/
2. Click **Submit scores** → FormSubmit emails the team (`qxl5189@psu.edu`) with the CSV payload.
3. **Download CSV copy** always works locally (also auto-downloads if submit fails).

## Landing CSVs in this folder (Actions)

Open a GitHub issue titled **`ECHO-AI human eval scores …`** whose body includes a fenced `csv` block.
Workflow: `.github/workflows/human-eval-ingest.yml` commits the CSV here.

## Identity notes

| `rater_id` | Role |
|---|---|
| `bz` | Binglin — **primary IAA** |
| `Ranjit Paintal` | **Primary IAA** |
| `Qianyi Li2` | Author — **included in primary IAA / K** |
| `Qianyi Li` | First sheet — supplementary only (not in primary triad) |
| `Kevin`, `aynoymous` | Earlier flat 5/5 sheets (not used in primary IAA) |
| `anonymous123` | Incomplete (1/25) |
