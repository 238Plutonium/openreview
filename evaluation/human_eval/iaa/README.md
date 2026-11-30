# Inter-annotator agreement — Binglin · Ranjit Paintal · Qianyi Li

Independent cohort (PROTOCOL: author scores do not count toward K):
**Binglin** (`bz`), **Ranjit Paintal**, **Qianyi Li** (first sheet).

**Qianyi Li2** = author self-score — reported below for transparency; **excluded** from primary α.
N/A and blank cells are treated as missing. Scale is Likert 1–5.

## Rater means (independent)

| Rater | n | mean | SD |
|---|---:|---:|---:|
| Binglin | 121 | 3.306 | 0.973 |
| Ranjit Paintal | 96 | 3.698 | 0.742 |
| Qianyi Li | 125 | 4.040 | 0.689 |

## Author self-score (excluded from primary α)

| Rater | n | mean | SD |
|---|---:|---:|---:|
| Qianyi Li2 (author) | 124 | 3.565 | 0.809 |

### Author vs independent (not used for paper K)

| Pair | n | exact | ≤1 | Spearman | MAE | α (interval) |
|---|---:|---:|---:|---:|---:|---:|
| Qianyi Li2 (author) vs Binglin | 121 | 0.5785 | 0.9504 | 0.6659 | 0.4793 | 0.626 |
| Qianyi Li2 (author) vs Ranjit Paintal | 96 | 0.6354 | 0.9583 | 0.5316 | 0.4062 | 0.549 |
| Qianyi Li2 (author) vs Qianyi Li | 124 | 0.2661 | 0.7984 | -0.051 | 0.9516 | -0.154 |

## Krippendorff’s α (3 independent raters, triple-overlap cells)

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

## Pairwise (independent, ALL dimensions)

| Pair | n | exact | ≤1 | Spearman | MAE | α (interval) |
|---|---:|---:|---:|---:|---:|---:|
| Binglin vs Ranjit Paintal | 93 | 0.3548 | 0.8172 | 0.23 | 0.8602 | 0.132 |
| Binglin vs Qianyi Li | 121 | 0.2231 | 0.6777 | -0.1476 | 1.1818 | -0.279 |
| Ranjit Paintal vs Qianyi Li | 96 | 0.3958 | 0.7917 | -0.148 | 0.8333 | -0.198 |

## Files

- `summary.json` — machine-readable headline + identity map
- `krippendorff_alpha.csv` — 3-way α by scope/dimension/level
- `pairwise_agreement.csv` — independent pairwise stats
- `author_self_means.csv` / `author_vs_independent_pairwise.csv`
- `overlapping_scores_long.csv` — item×dimension score matrix
- `rater_means.csv` / `coverage.csv`

Reproduce:
```bash
python3 evaluation/human_eval/compute_iaa_bz_ranjit_qianyi.py
```

