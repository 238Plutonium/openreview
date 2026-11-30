#!/usr/bin/env python3
"""Inter-annotator agreement for human-eval raters (includes author).

Primary cohort (paper IAA / K):
  Binglin (bz), Ranjit Paintal, Qianyi Li2 (author).

Supplementary sheet (not in primary triad):
  Qianyi Li (first sheet) — reported in pairwise appendix only.

Reads submission CSVs under evaluation/human_eval/submissions/, treats blank/N/A
as missing, and writes IAA tables under evaluation/human_eval/iaa/.

Metrics (Likert 1–5, interval):
  - Krippendorff's α (3-way + pairwise), pooled and per dimension
  - Pairwise Spearman ρ, Pearson r, exact / ±1 agreement, MAE
  - Per-rater means on overlapping scored cells
"""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SUB = ROOT / "submissions"
OUT = ROOT / "iaa"

# Primary IAA cohort (includes author)
RATERS = {
    "Binglin": SUB / "20261130T032831Z_bz.csv",
    "Ranjit Paintal": SUB / "20261129T234420Z_Ranjit_Paintal.csv",
    "Qianyi Li2 (author)": SUB / "20261130T041904Z_Qianyi_Li2.csv",
}
# Extra sheet for appendix pairwise only
SUPPLEMENTARY = {
    "Qianyi Li (first sheet)": SUB / "20261130T035147Z_Qianyi_Li.csv",
}
DIMS = ["factual", "grounding", "evidence", "safety", "usability"]
MISSING = {"", "n/a", "na", "none", "-", "null"}


def parse_score(raw: str | None) -> int | None:
    if raw is None:
        return None
    s = str(raw).strip()
    if s.lower() in MISSING:
        return None
    try:
        v = float(s)
    except ValueError:
        return None
    if not (1.0 <= v <= 5.0) or abs(v - round(v)) > 1e-9:
        return None
    return int(round(v))


def load_rater(path: Path) -> dict[tuple[int, str], int]:
    scores: dict[tuple[int, str], int] = {}
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            item = int(float(row["item_num"]))
            for d in DIMS:
                v = parse_score(row.get(d))
                if v is not None:
                    scores[(item, d)] = v
    return scores


def mean(xs: list[float]) -> float | None:
    return sum(xs) / len(xs) if xs else None


def pearson(xs: list[float], ys: list[float]) -> float | None:
    n = len(xs)
    if n < 2:
        return None
    mx, my = mean(xs), mean(ys)
    assert mx is not None and my is not None
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if dx == 0 or dy == 0:
        return None
    return num / (dx * dy)


def rankdata(xs: list[float]) -> list[float]:
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    ranks = [0.0] * len(xs)
    i = 0
    while i < len(xs):
        j = i
        while j + 1 < len(xs) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg
        i = j + 1
    return ranks


def spearman(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) < 2:
        return None
    return pearson(rankdata(xs), rankdata(ys))


def krippendorff_alpha(reliability_data: list[list[float | None]], level: str = "interval") -> float | None:
    values: set[float] = set()
    for unit in reliability_data:
        for v in unit:
            if v is not None:
                values.add(float(v))
    if len(values) < 2:
        return None
    vals = sorted(values)
    idx = {v: i for i, v in enumerate(vals)}
    m = len(vals)
    o = [[0.0] * m for _ in range(m)]
    n_pairable = 0.0

    for unit in reliability_data:
        observed = [float(v) for v in unit if v is not None]
        r = len(observed)
        if r < 2:
            continue
        n_pairable += r
        for a in range(r):
            for b in range(r):
                if a == b:
                    continue
                i = idx[observed[a]]
                j = idx[observed[b]]
                o[i][j] += 1.0 / (r - 1)

    if n_pairable == 0:
        return None

    n_c = [sum(o[i][j] for j in range(m)) for i in range(m)]
    n = sum(n_c)
    if n <= 1:
        return None

    def delta(c: float, k: float) -> float:
        if level == "nominal":
            return 0.0 if c == k else 1.0
        if level == "interval":
            return (c - k) ** 2
        ic, ik = idx[c], idx[k]
        if ic == ik:
            return 0.0
        lo, hi = (ic, ik) if ic < ik else (ik, ic)
        s = sum(n_c[g] for g in range(lo, hi + 1)) - (n_c[lo] + n_c[hi]) / 2.0
        return s ** 2

    do = 0.0
    de = 0.0
    for i, c in enumerate(vals):
        for j, k in enumerate(vals):
            d = delta(c, k)
            do += o[i][j] * d
            de += n_c[i] * n_c[j] * d
    do /= n
    de /= n * (n - 1)
    if de == 0:
        return 1.0 if do == 0 else None
    return 1.0 - do / de


def units_for(scores_by_rater: dict[str, dict[tuple[int, str], int]], keys: list[tuple[int, str]], rater_names: list[str]):
    data = []
    for key in keys:
        row = [scores_by_rater[r].get(key) for r in rater_names]
        data.append([None if v is None else float(v) for v in row])
    return data


def pairwise_stats(a: dict[tuple[int, str], int], b: dict[tuple[int, str], int], keys: list[tuple[int, str]]):
    xs, ys = [], []
    for k in keys:
        if k in a and k in b:
            xs.append(float(a[k]))
            ys.append(float(b[k]))
    if not xs:
        return None
    exact = sum(1 for x, y in zip(xs, ys) if x == y) / len(xs)
    within1 = sum(1 for x, y in zip(xs, ys) if abs(x - y) <= 1) / len(xs)
    mae = sum(abs(x - y) for x, y in zip(xs, ys)) / len(xs)
    return {
        "n_paired": len(xs),
        "exact_agree": round(exact, 4),
        "within1_agree": round(within1, 4),
        "mae": round(mae, 4),
        "spearman": None if spearman(xs, ys) is None else round(spearman(xs, ys), 4),
        "pearson": None if pearson(xs, ys) is None else round(pearson(xs, ys), 4),
        "mean_a": round(mean(xs), 4),
        "mean_b": round(mean(ys), 4),
    }


def fmt(x: float | None, digits: int = 3) -> str:
    if x is None:
        return ""
    return f"{x:.{digits}f}"


def write_csv(path: Path, rows: list[dict], fieldnames: list[str] | None = None) -> None:
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    fields = fieldnames or list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)


def means_for(name: str, scores: dict[tuple[int, str], int], items: list[int]) -> list[dict]:
    rows = []
    for d in DIMS:
        vals = [float(scores[(i, d)]) for i in items if (i, d) in scores]
        rows.append(
            {
                "rater": name,
                "dimension": d,
                "n": len(vals),
                "mean": fmt(mean(vals), 3) if vals else "",
                "sd": (
                    fmt(math.sqrt(sum((v - mean(vals)) ** 2 for v in vals) / (len(vals) - 1)), 3)
                    if len(vals) > 1
                    else ""
                ),
            }
        )
    vals = [float(v) for v in scores.values()]
    rows.append(
        {
            "rater": name,
            "dimension": "ALL",
            "n": len(vals),
            "mean": fmt(mean(vals), 3),
            "sd": fmt(math.sqrt(sum((v - mean(vals)) ** 2 for v in vals) / (len(vals) - 1)), 3),
        }
    )
    return rows


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    scores = {name: load_rater(path) for name, path in RATERS.items()}
    names = list(RATERS.keys())
    supp = {name: load_rater(path) for name, path in SUPPLEMENTARY.items()}

    all_keys = sorted({k for s in scores.values() for k in s})
    items = sorted({i for i, _ in all_keys})

    coverage_rows = []
    for name in names:
        for d in DIMS:
            n = sum(1 for i in items if (i, d) in scores[name])
            coverage_rows.append({"rater": name, "dimension": d, "n_scored": n, "n_items": len(items)})
        coverage_rows.append(
            {
                "rater": name,
                "dimension": "ALL",
                "n_scored": len(scores[name]),
                "n_items": len(items) * len(DIMS),
            }
        )

    triple_keys = [k for k in all_keys if all(k in scores[r] for r in names)]
    multi_keys = [k for k in all_keys if sum(1 for r in names if k in scores[r]) >= 2]

    alpha_rows = []
    for label, keys in [("triple_overlap", triple_keys), ("any_2plus", multi_keys)]:
        for level in ("interval", "ordinal"):
            alpha = krippendorff_alpha(units_for(scores, keys, names), level=level)
            alpha_rows.append(
                {
                    "scope": label,
                    "dimension": "ALL",
                    "metric_level": level,
                    "n_units": len(keys),
                    "n_raters": len(names),
                    "alpha": fmt(alpha),
                }
            )
        for d in DIMS:
            dkeys = [k for k in keys if k[1] == d]
            for level in ("interval", "ordinal"):
                alpha = krippendorff_alpha(units_for(scores, dkeys, names), level=level)
                alpha_rows.append(
                    {
                        "scope": label,
                        "dimension": d,
                        "metric_level": level,
                        "n_units": len(dkeys),
                        "n_raters": len(names),
                        "alpha": fmt(alpha),
                    }
                )

    pairs = [
        ("Binglin", "Ranjit Paintal"),
        ("Binglin", "Qianyi Li2 (author)"),
        ("Ranjit Paintal", "Qianyi Li2 (author)"),
    ]
    pair_rows = []
    for a, b in pairs:
        keys_ab = [k for k in all_keys if k in scores[a] and k in scores[b]]
        st = pairwise_stats(scores[a], scores[b], keys_ab)
        alpha_i = krippendorff_alpha(units_for(scores, keys_ab, [a, b]), level="interval")
        alpha_o = krippendorff_alpha(units_for(scores, keys_ab, [a, b]), level="ordinal")
        pair_rows.append(
            {
                "rater_a": a,
                "rater_b": b,
                "dimension": "ALL",
                **(st or {}),
                "krippendorff_alpha_interval": fmt(alpha_i),
                "krippendorff_alpha_ordinal": fmt(alpha_o),
            }
        )
        for d in DIMS:
            dkeys = [k for k in keys_ab if k[1] == d]
            st = pairwise_stats(scores[a], scores[b], dkeys)
            alpha_i = krippendorff_alpha(units_for(scores, dkeys, [a, b]), level="interval")
            alpha_o = krippendorff_alpha(units_for(scores, dkeys, [a, b]), level="ordinal")
            row = {
                "rater_a": a,
                "rater_b": b,
                "dimension": d,
                "krippendorff_alpha_interval": fmt(alpha_i),
                "krippendorff_alpha_ordinal": fmt(alpha_o),
            }
            if st:
                row.update(st)
            else:
                row.update(
                    {
                        "n_paired": 0,
                        "exact_agree": "",
                        "within1_agree": "",
                        "mae": "",
                        "spearman": "",
                        "pearson": "",
                        "mean_a": "",
                        "mean_b": "",
                    }
                )
            pair_rows.append(row)

    # Appendix: first Qianyi Li sheet vs primary raters
    appendix_rows = []
    for sname, sscores in supp.items():
        for pname in names:
            keys_ab = sorted(set(sscores) & set(scores[pname]))
            st = pairwise_stats(sscores, scores[pname], keys_ab)
            merged = {sname: sscores, pname: scores[pname]}
            alpha_i = krippendorff_alpha(units_for(merged, keys_ab, [sname, pname]), level="interval")
            row = {
                "rater_a": sname,
                "rater_b": pname,
                "dimension": "ALL",
                "note": "supplementary_first_sheet",
                "krippendorff_alpha_interval": fmt(alpha_i),
            }
            if st:
                row.update(st)
            appendix_rows.append(row)

    long_rows = []
    for item, d in all_keys:
        row = {"item_num": item, "dimension": d}
        present = 0
        vals = []
        for name in names:
            v = scores[name].get((item, d))
            row[name] = "" if v is None else v
            if v is not None:
                present += 1
                vals.append(v)
        row["n_raters"] = present
        row["mean"] = "" if not vals else round(mean(vals), 3)
        row["range"] = "" if len(vals) < 2 else max(vals) - min(vals)
        long_rows.append(row)

    means_rows = []
    for name in names:
        means_rows.extend(means_for(name, scores[name], items))
    for sname, sscores in supp.items():
        means_rows.extend(means_for(sname, sscores, items))

    write_csv(OUT / "coverage.csv", coverage_rows)
    write_csv(OUT / "krippendorff_alpha.csv", alpha_rows)
    write_csv(OUT / "pairwise_agreement.csv", pair_rows)
    write_csv(OUT / "supplementary_first_qianyi_li_pairwise.csv", appendix_rows)
    write_csv(
        OUT / "overlapping_scores_long.csv",
        long_rows,
        fieldnames=["item_num", "dimension", *names, "n_raters", "mean", "range"],
    )
    write_csv(OUT / "rater_means.csv", means_rows)

    # Remove obsolete author-exclusion artifacts if present
    for obsolete in ("author_self_means.csv", "author_vs_independent_pairwise.csv"):
        p = OUT / obsolete
        if p.exists():
            p.unlink()

    def find_alpha(scope: str, dim: str, level: str) -> float | None:
        for r in alpha_rows:
            if r["scope"] == scope and r["dimension"] == dim and r["metric_level"] == level:
                return None if r["alpha"] == "" else float(r["alpha"])
        return None

    summary = {
        "identity_map": {
            "Binglin": "submission rater_id=bz",
            "Ranjit Paintal": "independent",
            "Qianyi Li2 (author)": "author — included in primary IAA / K",
            "Qianyi Li (first sheet)": "supplementary only (not in primary triad)",
        },
        "raters_primary": names,
        "includes_author": True,
        "n_items": len(items),
        "dimensions": DIMS,
        "n_triple_overlap_cells": len(triple_keys),
        "n_multi_rater_cells": len(multi_keys),
        "krippendorff_alpha_interval_triple_ALL": find_alpha("triple_overlap", "ALL", "interval"),
        "krippendorff_alpha_ordinal_triple_ALL": find_alpha("triple_overlap", "ALL", "ordinal"),
        "krippendorff_alpha_interval_any2plus_ALL": find_alpha("any_2plus", "ALL", "interval"),
        "per_dimension_alpha_interval_triple": {
            d: find_alpha("triple_overlap", d, "interval") for d in DIMS
        },
        "pairwise_ALL": [
            {
                "pair": f"{r['rater_a']} vs {r['rater_b']}",
                "n_paired": r.get("n_paired"),
                "exact_agree": r.get("exact_agree"),
                "within1_agree": r.get("within1_agree"),
                "spearman": r.get("spearman"),
                "mae": r.get("mae"),
                "alpha_interval": (
                    None
                    if r.get("krippendorff_alpha_interval") in (None, "")
                    else float(r["krippendorff_alpha_interval"])
                ),
            }
            for r in pair_rows
            if r["dimension"] == "ALL"
        ],
        "rater_means_ALL": {
            r["rater"]: {"n": r["n"], "mean": float(r["mean"]), "sd": float(r["sd"])}
            for r in means_rows
            if r["dimension"] == "ALL" and r["rater"] in names
        },
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# Inter-annotator agreement — Binglin · Ranjit · Qianyi Li2 (author)",
        "",
        "Primary cohort for paper IAA / Krippendorff α (**includes author**):",
        "**Binglin** (`bz`), **Ranjit Paintal**, **Qianyi Li2 (author)**.",
        "",
        "First `Qianyi Li` sheet is kept as supplementary pairwise only.",
        "N/A and blank cells are treated as missing. Scale is Likert 1–5.",
        "",
        "## Rater means (primary)",
        "",
        "| Rater | n | mean | SD |",
        "|---|---:|---:|---:|",
    ]
    for r in means_rows:
        if r["dimension"] == "ALL" and r["rater"] in names:
            lines.append(f"| {r['rater']} | {r['n']} | {r['mean']} | {r['sd']} |")

    lines += [
        "",
        "## Krippendorff’s α (3 raters incl. author, triple-overlap cells)",
        "",
        f"Pooled cells with all three scores: **n={len(triple_keys)}**.",
        "",
        f"- Interval α (ALL): **{fmt(find_alpha('triple_overlap', 'ALL', 'interval'))}**",
        f"- Ordinal α (ALL): **{fmt(find_alpha('triple_overlap', 'ALL', 'ordinal'))}**",
        "",
        "| Dimension | n | α (interval) | α (ordinal) |",
        "|---|---:|---:|---:|",
    ]
    for d in DIMS:
        n = sum(1 for k in triple_keys if k[1] == d)
        lines.append(
            f"| {d} | {n} | {fmt(find_alpha('triple_overlap', d, 'interval'))} | "
            f"{fmt(find_alpha('triple_overlap', d, 'ordinal'))} |"
        )

    lines += [
        "",
        "## Pairwise (ALL dimensions)",
        "",
        "| Pair | n | exact | ≤1 | Spearman | MAE | α (interval) |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for r in pair_rows:
        if r["dimension"] != "ALL":
            continue
        lines.append(
            f"| {r['rater_a']} vs {r['rater_b']} | {r.get('n_paired','')} | "
            f"{r.get('exact_agree','')} | {r.get('within1_agree','')} | "
            f"{r.get('spearman','')} | {r.get('mae','')} | "
            f"{r.get('krippendorff_alpha_interval','')} |"
        )

    lines += [
        "",
        "## Files",
        "",
        "- `summary.json` — machine-readable headline + identity map",
        "- `krippendorff_alpha.csv` — 3-way α by scope/dimension/level",
        "- `pairwise_agreement.csv` — primary pairwise stats",
        "- `supplementary_first_qianyi_li_pairwise.csv` — first Qianyi Li sheet vs primary",
        "- `overlapping_scores_long.csv` — item×dimension score matrix",
        "- `rater_means.csv` / `coverage.csv`",
        "",
        "Reproduce:",
        "```bash",
        "python3 evaluation/human_eval/compute_iaa_bz_ranjit_qianyi.py",
        "```",
        "",
    ]
    (OUT / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(json.dumps(summary, indent=2))
    print(f"\nWrote artifacts under {OUT}")


if __name__ == "__main__":
    main()
