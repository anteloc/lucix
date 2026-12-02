"""Calibrate Jev's `needed` answer, so the tool (skills/lucix/scripts/lucix/distill.py) can estimate what a filtered context lost.

Jev's `needed` ranks chunks well but is over-confident: a chunk answered 0.8 holds the labelled evidence only
16-36% of the time. An isotonic regression (scikit-learn) maps `needed` to p_needed, the share of chunks
with that answer that the labels mark as needed. It is fitted on every labelled (task, chunk) pair saved by
E2 (results/e2_tasks.csv: 11 documents, Claude-written gold) and E5 (results/e5_qa.csv: SQuAD 2.0 and QASPER,
human gold), absent tasks included: the tool can't know in advance that a task is answerable.

Before fitting on all three, each dataset is held out in turn (fit on the other two, test on it), to show
how far the tool's estimates can be trusted on documents the calibration has never seen:
- needed text kept    estimate Σ kept tokens × p_needed / Σ tokens × p_needed, against the labelled share
- density             estimate Σ tokens × p_needed / Σ tokens, before and after filtering
- coverage            top `needed` per task, for answerable tasks against absent ones
The tool counts needed text only in documents whose top `needed` ≥ lucix.distill.RELEVANT (0.7), so the
held-out estimates skip tasks below it, and the table says how many.

The same held-out calibrations then test keep rules on every answerable task, by labelled needed text kept,
tasks that kept all of it, and context removed:
- thresholds (lucix.distill.keep, the code the tool runs), and how many tasks become complete when the agent
  reads back the 1 or 3 most-needed chunks left out (the list the tool shows, read back with expand); and
  what is left removed if it reads them back, best first, only while something is missing (an upper bound:
  it assumes the agent always notices);
- a target (tested, not adopted): keep the most-needed chunks until an estimated share of the needed text is
  kept. It cut no better than a threshold at the same removal, and overstated what it kept on papers.

Run from the repo root:   uv run python -m experiments.calibrate_needed     (no Jev calls)
Writes skills/lucix/scripts/lucix/needed_calibration.json (the points lucix/jev.py interpolates) and results/calibration.md.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.isotonic import IsotonicRegression
from sklearn.metrics import roc_auc_score

from lucix import jev
from lucix.distill import KEEP, RELEVANT, estimates, keep

ROOT = Path(__file__).parent.parent
RESULTS = ROOT / "results"
THRESHOLDS = [0.1, 0.3, 0.5, 0.7]
KEEP_RULES = [0.1, 0.3, 0.5, 0.7]
TARGETS = [0.8, 0.9, 0.95, 0.99]
READ_BACK = [1, 3]
COVERAGE_BANDS = [0.3, 0.7, 0.9]


def labelled() -> pd.DataFrame:
    """One row per labelled (task, chunk): doc, task, tokens, gold, needed, dataset."""
    e5 = pd.read_csv(RESULTS / "e5_qa.csv", keep_default_na=False)
    e2 = pd.read_csv(RESULTS / "e2_tasks.csv", keep_default_na=False).assign(dataset="11 documents")
    df = pd.concat([e5.replace({"dataset": {"squad": "SQuAD 2.0", "qasper": "QASPER"}}), e2], ignore_index=True)
    return df[["dataset", "doc", "task", "tokens", "gold", "needed"]]


def fit(df: pd.DataFrame) -> IsotonicRegression:
    return IsotonicRegression(y_min=0, y_max=1, out_of_bounds="clip").fit(df.needed, df.gold)


def held_out(test: pd.DataFrame, p_needed: np.ndarray) -> dict:
    """Estimated against labelled values on one held-out dataset, answerable tasks only, means over tasks."""
    test = test.assign(p=p_needed)
    rows, skipped = [], 0
    for _, g in test.groupby(["doc", "task"]):
        gold = g[g.gold].tokens.sum()
        if not gold:
            continue
        if g.needed.max() < RELEVANT:  # the tool's estimates leave such documents out
            skipped += 1
            continue
        w = g.tokens * g.p
        row = {"density before": (gold / g.tokens.sum(), w.sum() / g.tokens.sum())}
        for th in THRESHOLDS:
            k = g.needed >= th
            # Undefined when every chunk calibrates to 0 (the tool then reports n/a and "unlikely" coverage).
            row[f"kept {th}"] = (g[k & g.gold].tokens.sum() / gold, w[k].sum() / w.sum() if w.sum() else np.nan)
            if th == 0.3:
                row["density after 0.3"] = (g[k & g.gold].tokens.sum() / g[k].tokens.sum(), w[k].sum() / g[k].tokens.sum()) \
                    if k.any() else (np.nan, np.nan)
        rows.append(row)
    out = {}
    for key in rows[0]:
        true, est = np.array([r[key] for r in rows]).T
        ok = ~np.isnan(true) & ~np.isnan(est)
        out[key] = f"{true[ok].mean():.2f} / {est[ok].mean():.2f} / {np.abs(est[ok] - true[ok]).mean():.2f}"
    undefined = sum(np.isnan(r["kept 0.3"][1]) for r in rows)
    out["tasks estimated (skipped: top needed < 0.7)"] = f"{len(rows) - undefined} ({skipped + undefined})"
    return out


def keep_target(g: pd.DataFrame, target: float) -> pd.Series:
    """Tested alternative to a threshold, for one document: the most-needed chunks until an estimated `target`
    share of its needed text is kept (needed ≥ 0.3 when the top needed < 0.7, where nothing is estimated)."""
    if g.needed.max() < RELEVANT:
        return keep(g, KEEP)
    order = g.sort_values("needed", ascending=False, kind="stable").index
    needed = (g.tokens * g.p_needed)[order]
    share_before = needed.cumsum().shift(fill_value=0) / needed.sum()
    return pd.Series(g.index.isin(order[share_before < target - 1e-9]), index=g.index)


def rules(test: pd.DataFrame, p_needed: np.ndarray) -> list[dict]:
    """One row per (answerable task, keep rule) of one held-out dataset; each task is one document."""
    test = test.assign(p_needed=p_needed, document=0)
    rows = []
    for _, g in test.groupby(["doc", "task"]):
        if not g.gold.any():
            continue
        candidates = {f"needed ≥ {th:g}": keep(g, th) for th in KEEP_RULES}
        candidates |= {f"target {t:.0%} (not adopted)": keep_target(g, t) for t in TARGETS}
        for name, k in candidates.items():
            best_left_out = g[~k].sort_values("needed", ascending=False, kind="stable").index
            read = k.copy()
            for i in best_left_out[:max(READ_BACK)]:  # on demand: only while a labelled chunk is missing
                if g[read].gold.sum() == g.gold.sum():
                    break
                read[i] = True
            rows.append({"rule": name, "needed kept": g[k & g.gold].tokens.sum() / g[g.gold].tokens.sum(),
                         "estimated": estimates(g, k)["needed_kept"],  # NaN when the top needed < 0.7
                         "removed": 1 - g[k].tokens.sum() / g.tokens.sum(),
                         "complete": float(g[k].gold.sum() == g.gold.sum()),
                         **{f"complete, reading back {n}": float(g[k | g.index.isin(best_left_out[:n])].gold.sum()
                                                                 == g.gold.sum()) for n in READ_BACK},
                         "removed, reading back on demand": 1 - g[read].tokens.sum() / g.tokens.sum()})
    return rows


def coverage(df: pd.DataFrame) -> pd.DataFrame:
    """Share of answerable and of absent tasks whose top `needed` falls below each band edge."""
    tasks = df.groupby(["dataset", "doc", "task"]).agg(answerable=("gold", "any"), top=("needed", "max")).reset_index()
    rows = {}
    for dataset, t in tasks.groupby("dataset"):
        absent, present = t[~t.answerable], t[t.answerable]
        rows[dataset] = {"absent tasks": len(absent), "answerable tasks": len(present),
                         **{f"top < {b}: absent / answerable": f"{(absent.top < b).mean():.0%} / {(present.top < b).mean():.0%}"
                            for b in COVERAGE_BANDS},
                         "ROC-AUC (top needed)": f"{roc_auc_score(t.answerable, t.top):.2f}"}
    return pd.DataFrame(rows).T


def main() -> None:
    df = labelled()
    datasets = list(df.dataset.unique())

    validation, brier, tried = {}, {}, []
    for test in datasets:
        model = fit(df[df.dataset != test])
        d = df[df.dataset == test]
        validation[test] = held_out(d, model.predict(d.needed))
        tried += [{"dataset": test, **row} for row in rules(d, model.predict(d.needed))]
        brier[test] = {"Brier raw": f"{np.mean((d.needed - d.gold) ** 2):.3f}",
                       "Brier calibrated": f"{np.mean((model.predict(d.needed) - d.gold) ** 2):.3f}"}

    model = fit(df)
    points = {"needed": [round(float(x), 4) for x in model.X_thresholds_],
              "p_needed": [round(float(y), 4) for y in model.y_thresholds_]}
    assert np.allclose(np.interp(df.needed, points["needed"], points["p_needed"]), model.predict(df.needed), atol=1e-3)
    (ROOT / "skills" / "lucix" / "scripts" / "lucix" / "needed_calibration.json").write_text(json.dumps({
        "model": jev.MODEL,
        "fitted_on": {d: int((df.dataset == d).sum()) for d in datasets},
        "made_by": "experiments/calibrate_needed.py (isotonic regression; interpolate linearly between points)",
        **points}, indent=1) + "\n")

    keep_rules = pd.DataFrame(tried).groupby(["dataset", "rule"], sort=False).mean()
    for column in keep_rules.columns:
        keep_rules[column] = keep_rules[column].map("{:.2f}".format if column in ("needed kept", "estimated")
                                                    else "{:.0%}".format)

    bins = pd.cut(df.needed, [0, 0.1, 0.3, 0.5, 0.7, 0.9, 0.95, 1.0001], right=False)
    reliability = df.groupby(bins, observed=True).agg(chunks=("gold", "size"), mean_needed=("needed", "mean"),
                                                      labelled_needed=("gold", "mean"))
    reliability["p_needed (calibrated)"] = model.predict(reliability.mean_needed)

    out = ["# Calibration of `needed` (model jev-1.14.0)", "",
           f"Fitted on {len(df):,} labelled (task, chunk) pairs: " + ", ".join(f"{d} {n:,}" for d, n in
                                                                              ((d, (df.dataset == d).sum()) for d in datasets)) + ".",
           f"{len(points['needed'])} points in skills/lucix/scripts/lucix/needed_calibration.json.", "",
           "## Reliability: how often a chunk with this answer is labelled needed", "",
           reliability.to_markdown(floatfmt=".3f"), "",
           "## Held out: each dataset estimated by a calibration fitted on the other two", "",
           "Cells: labelled / estimated / mean absolute error per task (answerable tasks whose estimate is defined). "
           "`kept t` = share of needed tokens kept at needed ≥ t; density = needed tokens / tokens.", "",
           pd.DataFrame(validation).to_markdown(), "",
           pd.DataFrame(brier).to_markdown(), "",
           "## Keep rules on held-out datasets", "",
           "Means over answerable tasks. `needed kept`: labelled needed tokens kept; `estimated`: the tool's "
           "estimate of it (tasks whose top needed ≥ 0.7); `removed`: share of the document's tokens left out; "
           "`complete`: tasks that kept every labelled chunk, then after also reading back the 1 or 3 "
           "most-needed chunks left out; `removed, reading back on demand`: what stays removed when the agent "
           "reads those 3 back, best first, only while something is missing (an upper bound: it assumes the "
           "agent always notices). Targets (not adopted) fall back to needed ≥ 0.3 where the top needed < 0.7.", "",
           keep_rules.reset_index().to_markdown(index=False), "",
           "## Coverage: does the top `needed` tell answerable tasks from absent ones? (descriptive, no fitting)", "",
           coverage(df).to_markdown(), ""]
    report = "\n".join(out)
    print(report)
    (RESULTS / "calibration.md").write_text(report + "\n")


if __name__ == "__main__":
    main()
