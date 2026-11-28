"""Experiment E1: does Jev see noise we injected ourselves? (intrinsic mode)

Takes 12 clean prose chunks of Sukarno.md, makes noisy variants with a known share of noise tokens
(4 noise types x 3 shares, plus the clean chunk: 156 states), asks the intrinsic questions about
each, and checks theories T1-T3 (see REPORT.md) against an exact ground truth:
    true signal share = clean tokens / variant tokens

Run from the repo root:   uv run python -m experiments.noise_injection
Writes results/e1_noise.csv (every answer), results/e1_noise.png and results/e1_noise.md (summary).
"""

import random
import re
import tomllib
from itertools import combinations, zip_longest
from pathlib import Path
from statistics import mean

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pysbd
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score

from lucix import jev
from lucix.chunks import count_tokens, load_chunks
from lucix.questions import INTRINSIC

ROOT = Path(__file__).parent.parent
RESULTS = ROOT / "results"
NOISE_TYPES = ["filler", "repetition", "off_topic", "boilerplate"]
SHARES = [0.25, 0.5, 0.75]  # target share of noise tokens in a variant
N_BASE = 12

# Expected direction of each answer as the true signal share rises: + rises, - falls, 0 no claim.
FEATURES = {**{q: -1 for q in INTRINSIC}, "density": 1, "usefulness": 1, "importance": 0,
            "signal_share_v0": 1, "signal_share": 1}


def signal_share_v0(a: dict) -> float:
    """The composite fixed before E1 ran (equal weights), kept so its verdicts reproduce.
    E1 rejected it; `lucix.jev.signal_share` is its replacement."""
    goods = [a["density"], *(1 - a[q] for q in ["noise_share", "has_filler", "has_repetition",
                                                 "has_off_topic", "has_boilerplate"])]
    return mean(goods)


def calibration_points(df: pd.DataFrame) -> tuple[list[float], list[float]]:
    """Mean noise_share answer vs mean true noise share per target level, with 0 and 1 as ends.
    These are the points `lucix.jev` uses (computed on all of E1)."""
    means = (df.assign(true_noise=1 - df.true_signal_share)
             .groupby("target_share")[["noise_share", "true_noise"]].mean())
    assert means.noise_share.is_monotonic_increasing, "calibration needs a monotone answer"
    return [0.0, *means.noise_share, 1.0], [0.0, *means.true_noise, 1.0]
NOUL_FOR = {"filler": "has_filler", "repetition": "has_repetition", "off_topic": "has_off_topic",
            "boilerplate": "has_boilerplate"}

segmenter = pysbd.Segmenter(language="en", clean=False)


def sentences(text: str) -> list[str]:
    return [s.strip() for s in segmenter.segment(" ".join(text.split())) if s.strip()]


def base_chunks(chunks):
    """The rule that picks base chunks, so nobody hand-picks them: prose sections (no list lines)
    of 100-200 tokens, the first N_BASE in document order. The 200 cap keeps a 0.75 noise share
    (3x the base tokens) within the smallest pool, so no pool sentence is ever reused."""
    prose = [c for c in chunks if 100 <= c.tokens <= 200 and not re.search(r"^\s*[-*] ", c.text, re.M)]
    return prose[:N_BASE]


def noise_stream(noise_type: str, base: list[str], pools: dict, rng: random.Random):
    """Noise sentences in random order. Pools never repeat a sentence; 'repetition' repeats on purpose."""
    if noise_type == "repetition":
        while True:  # every base sentence once more, then once more again, ...
            yield from rng.sample(base, len(base))
    elif noise_type == "boilerplate":  # alternate web artifacts and licence text
        pairs = zip_longest(rng.sample(pools["boilerplate"], len(pools["boilerplate"])),
                            rng.sample(pools["licence"], len(pools["licence"])))
        yield from (s for pair in pairs for s in pair if s)
    else:
        yield from rng.sample(pools[noise_type], len(pools[noise_type]))


def make_variant(title, chunk, noise_type, share, pools) -> dict:
    base = sentences(chunk.text)
    base_tokens = count_tokens(" ".join(base))
    rng = random.Random(f"{chunk.id}|{noise_type}|{share}")  # str seeds are stable across runs
    text = list(base)
    if noise_type != "clean":
        stream, noise_tokens = noise_stream(noise_type, base, pools, rng), 0
        while noise_tokens < base_tokens * share / (1 - share):
            sentence = next(stream)  # StopIteration here means a pool is too small
            noise_tokens += count_tokens(" " + sentence)
            text.insert(rng.randint(0, len(text)), sentence)
    final = " ".join(text)
    return {
        "id": chunk.id, "noise": noise_type, "target_share": share if noise_type != "clean" else 0.0,
        "tokens": count_tokens(final), "true_signal_share": base_tokens / count_tokens(final),
        "state": {"document": title, "section": chunk.section, "chunk": final},
    }


def pairwise_accuracy(df: pd.DataFrame, feature: str, sign: int) -> float:
    """Within each (base chunk, noise type), how often a cleaner variant scores higher (ties = 0.5)."""
    hits = []
    for noise in NOISE_TYPES:
        sub = df[df.noise.isin(["clean", noise])]
        for _, group in sub.groupby("id"):
            for a, b in combinations(group.to_dict("records"), 2):
                truth = a["true_signal_share"] - b["true_signal_share"]
                if truth == 0:  # identical variants (one repeated unit can reach two target shares)
                    continue
                pred = sign * (a[feature] - b[feature])
                hits.append(0.5 if pred == 0 else float(truth * pred > 0))
    return mean(hits)


def main() -> None:
    title, chunks = load_chunks(ROOT / "Sukarno.md")
    pools = tomllib.loads((ROOT / "data" / "noise.toml").read_text())
    pools["licence"] = [s for s in sentences((ROOT / "LICENSE").read_text()) if 6 <= len(s.split()) <= 40]

    variants = [make_variant(title, c, "clean", 0.0, pools) for c in base_chunks(chunks)]
    variants += [make_variant(title, c, t, s, pools)
                 for c in base_chunks(chunks) for t in NOISE_TYPES for s in SHARES]
    answers = jev.ask_many([v["state"] for v in variants], INTRINSIC)

    df = pd.DataFrame([{k: v for k, v in var.items() if k != "state"} for var in variants])
    df = df.join(pd.DataFrame(answers))
    df["signal_share_v0"] = [signal_share_v0(a) for a in answers]
    df["signal_share"] = [jev.signal_share(a) for a in answers]
    df.to_csv(RESULTS / "e1_noise.csv", index=False)

    out = [f"# E1 – noise injection ({len(df)} states, {df.id.nunique()} base chunks, model {jev.MODEL})", ""]

    # T1 / T3: rank correlation with the true signal share, overall and per noise type.
    rho = {}
    for feature, sign in FEATURES.items():
        row = {"expected": {1: "+", -1: "-", 0: "?"}[sign],
               "overall": spearmanr(df[feature], df.true_signal_share).statistic}
        for noise in NOISE_TYPES:
            sub = df[df.noise.isin(["clean", noise])]
            row[noise] = spearmanr(sub[feature], sub.true_signal_share).statistic
        row["pairwise"] = pairwise_accuracy(df, feature, sign) if sign else float("nan")
        rho[feature] = row
    rho = pd.DataFrame(rho).T
    out += ["## Spearman ρ with true signal share (pairwise = ordering accuracy within a chunk)", "",
            rho.to_markdown(floatfmt=".2f"), ""]

    # T2: each noise Noul, clean vs its own noise type.
    detect = {}
    for noise, noul in NOUL_FOR.items():
        clean = df[df.noise == "clean"][noul]
        row = {}
        for share in SHARES:
            noisy = df[(df.noise == noise) & (df.target_share == share)][noul]
            row[f"AUC@{share}"] = roc_auc_score([0] * len(clean) + [1] * len(noisy), [*clean, *noisy])
        detect[noul] = row
    detect = pd.DataFrame(detect).T
    specificity = df.groupby("noise")[list(NOUL_FOR.values())].mean().T[["clean", *NOISE_TYPES]]
    out += ["## Noise Nouls: ROC-AUC, clean vs own noise type", "", detect.to_markdown(floatfmt=".2f"), "",
            "## Mean Noul value by noise type (all shares); the diagonal should stand out", "",
            specificity.to_markdown(floatfmt=".2f"), ""]

    # Calibration: mean estimate at each noise level.
    level = df.groupby(["noise", "target_share"])[["true_signal_share", "signal_share", "usefulness",
                                                    "noise_share", "density"]].mean()
    out += ["## Mean answers per noise level", "", level.to_markdown(floatfmt=".2f"), ""]

    # Calibration of noise_share, and its error on base chunks it was not fitted on (2-fold).
    xs, ys = calibration_points(df)
    ids = df.id.unique()
    held_out = []
    for train, test in [(ids[::2], ids[1::2]), (ids[1::2], ids[::2])]:
        fx, fy = calibration_points(df[df.id.isin(train)])
        t = df[df.id.isin(test)]
        held_out += list(abs(1 - np.interp(t.noise_share, fx, fy) - t.true_signal_share))
    mae = {"signal_share_v0": (df.signal_share_v0 - df.true_signal_share).abs().mean(),
           "1 - noise_share (raw)": (1 - df.noise_share - df.true_signal_share).abs().mean(),
           "signal_share (calibrated, held-out)": mean(held_out)}
    out += ["## Calibration of noise_share (the points lucix.jev uses)", "",
            pd.DataFrame({"noise_share answer": xs, "true noise share": ys}).to_markdown(floatfmt=".3f"), "",
            "Mean absolute error of the estimated signal share:", "",
            pd.Series(mae, name="MAE").to_markdown(floatfmt=".3f"), ""]

    def verdict(ok: bool) -> str:
        return "HELD" if ok else "FAILED"

    out += ["## Verdicts", ""]
    for name, note in [("signal_share_v0", "pre-registered composite"),
                       ("signal_share", "replacement, chosen after seeing E1")]:
        s, u = rho.loc[name], rho.loc["usefulness"]
        worst = min(s[["overall", *NOISE_TYPES]])
        out += [f"- T1 {name} ({note}) ρ ≥ 0.7 overall and per type: overall {s.overall:.2f}, "
                f"worst {worst:.2f} → {verdict(worst >= 0.7)}",
                f"- T3 {name} beats holistic usefulness: ρ {s.overall:.2f} vs {u.overall:.2f} → "
                f"{verdict(s.overall > u.overall)}"]
    out += [f"- T2 every noise Noul AUC@0.25 ≥ 0.8: worst {detect['AUC@0.25'].min():.2f} → "
            f"{verdict(detect['AUC@0.25'].min() >= 0.8)}"]
    report = "\n".join(out)
    print(report)
    (RESULTS / "e1_noise.md").write_text(report + "\n")

    # Plot: mean composite and holistic answer against the true signal share, per noise type.
    fig, axes = plt.subplots(1, 3, figsize=(14, 4), sharey=True)
    for ax, feature in zip(axes, ["signal_share_v0", "usefulness", "signal_share"]):
        for noise in NOISE_TYPES:
            sub = df[df.noise.isin(["clean", noise])].groupby("target_share")
            ax.plot(sub.true_signal_share.mean(), sub[feature].mean(), marker="o", label=noise)
        ax.plot([0, 1], [0, 1], "k--", lw=0.8, label="perfect estimate")
        ax.set(title=feature, xlabel="true signal share", xlim=(0.2, 1.02), ylim=(0, 1.02))
    axes[0].set_ylabel("Jev answer (0..1)")
    axes[1].legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(RESULTS / "e1_noise.png", dpi=120)


if __name__ == "__main__":
    main()
