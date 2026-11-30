# Inter-annotator agreement — bz · Ranjit Paintal · Qianyi Li

Cohort: three complete (or near-complete) M=25 human-eval submissions.
N/A and blank cells are treated as missing. Scale is Likert 1–5.

## Rater means (all scored cells)

| Rater | n | mean | SD |
|---|---:|---:|---:|
| bz | 121 | 3.306 | 0.973 |
| Ranjit Paintal | 96 | 3.698 | 0.742 |
| Qianyi Li | 125 | 4.040 | 0.689 |

## Krippendorff’s α (3 raters, triple-overlap cells)

Pooled cells with all three scores: **n=93**.

- Interval α (ALL): **-0.091**
- Ordinal α (ALL): **-0.104**

| Dimension | n | α (interval) | α (ordinal) |
|---|---:|---:|---:|
| factual | 25 | -0.269 | -0.251 |
| grounding | 3 | -0.067 | -0.025 |
| evidence | 22 | -0.207 | -0.188 |
| safety | 21 | -0.056 | -0.061 |
| usability | 22 | -0.214 | -0.217 |

## Pairwise (ALL dimensions)

| Pair | n | exact | ≤1 | Spearman | MAE | α (interval) |
|---|---:|---:|---:|---:|---:|---:|
| bz vs Ranjit Paintal | 93 | 0.3548 | 0.8172 | 0.23 | 0.8602 | 0.132 |
| bz vs Qianyi Li | 121 | 0.2231 | 0.6777 | -0.1476 | 1.1818 | -0.279 |
| Ranjit Paintal vs Qianyi Li | 96 | 0.3958 | 0.7917 | -0.148 | 0.8333 | -0.198 |

## Files

- `summary.json` — machine-readable headline
- `krippendorff_alpha.csv` — 3-way α by scope/dimension/level
- `pairwise_agreement.csv` — pairwise stats by dimension
- `overlapping_scores_long.csv` — item×dimension score matrix
- `rater_means.csv` / `coverage.csv`

Reproduce:
```bash
python3 evaluation/human_eval/compute_iaa_bz_ranjit_qianyi.py
```

