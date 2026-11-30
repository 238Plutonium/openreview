# Inter-annotator agreement — Binglin · Ranjit · Qianyi Li2 (author)

Primary cohort for paper IAA / Krippendorff α (**includes author**):
**Binglin** (`bz`), **Ranjit Paintal**, **Qianyi Li2 (author)**.

First `Qianyi Li` sheet is kept as supplementary pairwise only.
N/A and blank cells are treated as missing. Scale is Likert 1–5.

## Rater means (primary)

| Rater | n | mean | SD |
|---|---:|---:|---:|
| Binglin | 121 | 3.306 | 0.973 |
| Ranjit Paintal | 96 | 3.698 | 0.742 |
| Qianyi Li2 (author) | 124 | 3.565 | 0.809 |

## Krippendorff’s α (3 raters incl. author, triple-overlap cells)

Pooled cells with all three scores: **n=93**.

- Interval α (ALL): **0.424**
- Ordinal α (ALL): **0.425**

| Dimension | n | α (interval) | α (ordinal) |
|---|---:|---:|---:|
| factual | 25 | -0.011 | -0.022 |
| grounding | 3 | 0.429 | 0.515 |
| evidence | 22 | 0.009 | 0.001 |
| safety | 21 | 0.508 | 0.529 |
| usability | 22 | 0.517 | 0.508 |

## Pairwise (ALL dimensions)

| Pair | n | exact | ≤1 | Spearman | MAE | α (interval) |
|---|---:|---:|---:|---:|---:|---:|
| Binglin vs Ranjit Paintal | 93 | 0.3548 | 0.8172 | 0.23 | 0.8602 | 0.132 |
| Binglin vs Qianyi Li2 (author) | 121 | 0.5785 | 0.9504 | 0.6659 | 0.4793 | 0.626 |
| Ranjit Paintal vs Qianyi Li2 (author) | 96 | 0.6354 | 0.9583 | 0.5316 | 0.4062 | 0.549 |

## Files

- `summary.json` — machine-readable headline + identity map
- `krippendorff_alpha.csv` — 3-way α by scope/dimension/level
- `pairwise_agreement.csv` — primary pairwise stats
- `supplementary_first_qianyi_li_pairwise.csv` — first Qianyi Li sheet vs primary
- `overlapping_scores_long.csv` — item×dimension score matrix
- `rater_means.csv` / `coverage.csv`

Reproduce:
```bash
python3 evaluation/human_eval/compute_iaa_bz_ranjit_qianyi.py
```

