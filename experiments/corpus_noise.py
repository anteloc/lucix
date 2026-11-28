"""Experiment E3: does the Sukarno-calibrated noise measure hold on other kinds of documents?

E1 chose `noise_share` and fitted its calibration on Sukarno.md only. Here the same injection runs on other
documents with `lucix.jev.signal_share` FROZEN: nothing is refitted, so every number is out of sample.

- pilot:  the 10 other documents of data/corpus.toml (one per genre). Theories fixed before that run:
  T6  Spearman ρ with the true signal share ≥ 0.7 pooled and in every document; pairwise ordering ≥ 0.9.
  T7  mean absolute error of `signal_share` ≤ 0.12 pooled (E1 held-out: 0.084).
  T8  each noise Noul separates clean from its own noise type at 25% with ROC-AUC ≥ 0.8.
- sample: 72 documents drawn from the internet, 8 per genre (data/sample.json). Theories fixed before
  this run, the same thresholds applied to the sample:
  T6s pooled ρ ≥ 0.7; every genre's mean per-document ρ ≥ 0.7; pooled pairwise ordering ≥ 0.9.
  T7s pooled mean absolute error ≤ 0.12.
  T8s each noise Noul AUC@0.25 ≥ 0.8 pooled.
  Per-genre values are means over documents with 95% bootstrap intervals over documents.

Base chunks, by rule: in each document, the chunks of ≥ 100 tokens, 4 evenly spaced through it, each cut
to at most 200 tokens at a line boundary. Noise is inserted between lines; a code fence stays whole.
Licence texts get no licence "boilerplate" (other licences' sentences would be on-topic there).
Real documents may already hold some noise, so the "clean" truth (1.0) is an upper bound.

Run from the repo root:   uv run python -m experiments.corpus_noise
Writes results/e3_corpus_noise.csv, results/e3_corpus_noise.md and results/e3_corpus_noise.png.
"""

import random
import tomllib
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score

from experiments import corpus
from experiments.noise_injection import NOISE_TYPES, NOUL_FOR, SHARES, noise_stream, pairwise_accuracy, sentences
from experiments.stats import fmt
from lucix import jev
from lucix.chunks import count_tokens, load_chunks
from lucix.questions import INTRINSIC

ROOT = Path(__file__).parent.parent
RESULTS = ROOT / "results"
PER_DOC = 4
MAX_BASE_TOKENS = 200  # keeps a 0.75 noise share within the smallest pool (as in E1)
LICENCE_GENRES = {"legal text", "license"}


def units(text: str) -> list[str]:
    """Lines of a chunk, with each fenced code block kept as one unit."""
    out, fence = [], None
    for line in text.splitlines():
        if fence is not None:
            fence.append(line)
            if line.lstrip().startswith("```"):
                out.append("\n".join(fence))
                fence = None
        elif line.lstrip().startswith("```"):
            fence = [line]
        elif line.strip():
            out.append(line)
    if fence:
        out.append("\n".join(fence))
    return out


def base_units(text: str) -> list[str]:
    """The chunk's opening units, up to MAX_BASE_TOKENS."""
    kept = []
    for unit in units(text):
        if count_tokens("\n".join(kept + [unit])) > MAX_BASE_TOKENS:
            break
        kept.append(unit)
    return kept


def make_variant(doc, title, chunk, base, noise_type, share, pools) -> dict:
    base_tokens = count_tokens("\n".join(base))
    rng = random.Random(f"{doc['id']}|{chunk.id}|{noise_type}|{share}")
    text = list(base)
    if noise_type != "clean":
        stream, noise_tokens = noise_stream(noise_type, base, pools, rng), 0
        while noise_tokens < base_tokens * share / (1 - share):
            sentence = next(stream)
            noise_tokens += count_tokens("\n" + sentence)
            text.insert(rng.randint(0, len(text)), sentence)
    final = "\n".join(text)
    return {
        "doc": doc["id"], "genre": doc["genre"], "id": f"{doc['id']}/{chunk.id}", "noise": noise_type,
        "target_share": share if noise_type != "clean" else 0.0, "tokens": count_tokens(final),
        "true_signal_share": base_tokens / count_tokens(final),
        "state": {"document": title, "section": chunk.section, "chunk": final},
    }


def variants_for(doc: dict, pools: dict, licence: list[str]) -> list[dict]:
    title, chunks = load_chunks(ROOT / doc["path"], doc["title"])
    eligible = [(c, b) for c in chunks if c.tokens >= 100 and count_tokens("\n".join(b := base_units(c.text))) >= 80]
    picks = [eligible[round(i)] for i in np.linspace(0, len(eligible) - 1, PER_DOC)] if len(eligible) > PER_DOC else eligible
    is_licence = doc["genre"] in LICENCE_GENRES
    doc_pools = {**pools, "licence": [] if is_licence else licence}
    types = [t for t in NOISE_TYPES if not (is_licence and t == "boilerplate")]
    out = []
    for chunk, base in picks:
        out.append(make_variant(doc, title, chunk, base, "clean", 0.0, doc_pools))
        out += [make_variant(doc, title, chunk, base, t, s, doc_pools) for t in types for s in SHARES]
    return out


def rho(sub: pd.DataFrame, feature: str = "signal_share") -> float:
    return spearmanr(sub[feature], sub.true_signal_share).statistic


def noul_auc(df: pd.DataFrame) -> pd.DataFrame:
    clean = df[df.noise == "clean"]
    return pd.DataFrame({noul: {f"AUC@{s}": roc_auc_score(
        [0] * len(clean) + [1] * ((df.noise == t) & (df.target_share == s)).sum(),
        [*clean[noul], *df[(df.noise == t) & (df.target_share == s)][noul]])
        for s in SHARES} for t, noul in NOUL_FOR.items()}).T


def verdict(ok: bool) -> str:
    return "HELD" if ok else "FAILED"


def main() -> None:
    pools = tomllib.loads((ROOT / "data" / "noise.toml").read_text())
    licence = [s for s in sentences((ROOT / "LICENSE").read_text()) if 6 <= len(s.split()) <= 40]
    sets = {"pilot": [d for d in corpus.docs() if d["id"] != "sukarno"],  # Sukarno is E1's calibration document
            "sample": corpus.sample()["docs"]}
    variants = [v | {"set": name} for name, docs in sets.items() for doc in docs for v in variants_for(doc, pools, licence)]

    answers = jev.ask_many([v["state"] for v in variants], INTRINSIC)
    df = pd.DataFrame([{k: v for k, v in var.items() if k != "state"} for var in variants]).join(pd.DataFrame(answers))
    df["signal_share"] = [jev.signal_share(a) for a in answers]
    df["abs_error"] = (df.signal_share - df.true_signal_share).abs()
    df.to_csv(RESULTS / "e3_corpus_noise.csv", index=False)
    pilot, sample = df[df.set == "pilot"], df[df.set == "sample"]

    out = [f"# E3 – injected noise on new documents, calibration frozen from E1 (model {jev.MODEL})", ""]

    # Pilot: one document per genre (the run whose verdicts were reported first).
    per_doc = pd.DataFrame({doc: {
        "genre": g.genre.iloc[0], "ρ signal_share": rho(g), "ρ usefulness": rho(g, "usefulness"),
        "pairwise": pairwise_accuracy(g, "signal_share", 1), "MAE": g.abs_error.mean(),
        "clean signal_share": g[g.noise == "clean"].signal_share.mean(),
    } for doc, g in pilot.groupby("doc", sort=False)}).T
    out += [f"## Pilot: {pilot.doc.nunique()} documents, one per genre ({len(pilot)} states)", "",
            per_doc.to_markdown(floatfmt=".2f"), "",
            f"Pooled: ρ {rho(pilot):.2f}, pairwise {pairwise_accuracy(pilot, 'signal_share', 1):.2f}, MAE {pilot.abs_error.mean():.3f}", ""]

    # Sample: 8 documents per genre, per-genre means over documents with 95% intervals.
    doc_stats = pd.DataFrame([{
        "genre": g.genre.iloc[0], "doc": doc, "rho": rho(g), "rho_use": rho(g, "usefulness"),
        "pairwise": pairwise_accuracy(g, "signal_share", 1), "mae": g.abs_error.mean(),
        "clean": g[g.noise == "clean"].signal_share.mean(),
    } for doc, g in sample.groupby("doc", sort=False)])
    per_genre = pd.DataFrame({genre: {
        "documents": len(g), "ρ signal_share": fmt(g.rho), "ρ usefulness": fmt(g.rho_use),
        "pairwise": fmt(g.pairwise), "MAE": fmt(g.mae), "clean read as": fmt(g.clean),
    } for genre, g in doc_stats.groupby("genre", sort=False)}).T
    per_genre.loc["ALL"] = {"documents": len(doc_stats), "ρ signal_share": fmt(doc_stats.rho),
                            "ρ usefulness": fmt(doc_stats.rho_use), "pairwise": fmt(doc_stats.pairwise),
                            "MAE": fmt(doc_stats.mae), "clean read as": fmt(doc_stats.clean)}
    out += [f"## Sample: {sample.doc.nunique()} documents in {sample.genre.nunique()} genres ({len(sample)} states)", "",
            "Mean over documents [95% bootstrap interval over documents]:", "",
            per_genre.to_markdown(), "",
            f"Pooled over all sampled states: ρ {rho(sample):.2f}, pairwise {pairwise_accuracy(sample, 'signal_share', 1):.2f}, "
            f"MAE {sample.abs_error.mean():.3f}", ""]
    per_type = pd.DataFrame({t: {"ρ": rho(sample[sample.noise.isin(["clean", t])]), "MAE": sample[sample.noise == t].abs_error.mean()}
                             for t in NOISE_TYPES}).T
    level = sample.groupby(["noise", "target_share"])[["true_signal_share", "signal_share", "noise_share"]].mean()
    detect = noul_auc(sample)
    out += ["### Sample, per noise type", "", per_type.to_markdown(floatfmt=".2f"), "",
            "### Sample, noise Nouls: ROC-AUC, clean vs own noise type", "", detect.to_markdown(floatfmt=".2f"), "",
            "### Sample, mean answers per noise level", "", level.to_markdown(floatfmt=".2f"), ""]

    pilot_detect = noul_auc(pilot)
    worst_doc = per_doc["ρ signal_share"].astype(float)
    sample_rho, sample_pair, sample_mae = rho(sample), pairwise_accuracy(sample, "signal_share", 1), sample.abs_error.mean()
    genre_rho = doc_stats.groupby("genre").rho.mean()
    out += [
        "## Verdicts", "",
        f"- T6 (pilot) ρ ≥ 0.7 pooled and per document, pairwise ≥ 0.9: pooled {rho(pilot):.2f}, worst {worst_doc.idxmin()} "
        f"{worst_doc.min():.2f}, pairwise {pairwise_accuracy(pilot, 'signal_share', 1):.2f} → "
        f"{verdict(rho(pilot) >= 0.7 and worst_doc.min() >= 0.7 and pairwise_accuracy(pilot, 'signal_share', 1) >= 0.9)}",
        f"- T7 (pilot) MAE ≤ 0.12: {pilot.abs_error.mean():.3f} → {verdict(pilot.abs_error.mean() <= 0.12)}",
        f"- T8 (pilot) every noise Noul AUC@0.25 ≥ 0.8: worst {pilot_detect['AUC@0.25'].min():.2f} → "
        f"{verdict(pilot_detect['AUC@0.25'].min() >= 0.8)}",
        f"- T6s (sample) pooled ρ ≥ 0.7, every genre's mean ρ ≥ 0.7, pairwise ≥ 0.9: pooled {sample_rho:.2f}, worst genre "
        f"{genre_rho.idxmin()} {genre_rho.min():.2f}, pairwise {sample_pair:.2f} → "
        f"{verdict(sample_rho >= 0.7 and genre_rho.min() >= 0.7 and sample_pair >= 0.9)}",
        f"- T7s (sample) MAE ≤ 0.12: {sample_mae:.3f} → {verdict(sample_mae <= 0.12)}",
        f"- T8s (sample) every noise Noul AUC@0.25 ≥ 0.8: worst {detect['AUC@0.25'].min():.2f} → "
        f"{verdict(detect['AUC@0.25'].min() >= 0.8)}",
    ]
    report = "\n".join(out)
    print(report)
    (RESULTS / "e3_corpus_noise.md").write_text(report + "\n")

    # Plot: mean signal_share against the true share, one line per sampled genre.
    fig, ax = plt.subplots(figsize=(7, 5))
    for genre, g in sample.groupby("genre", sort=False):
        means = g.groupby("target_share")[["true_signal_share", "signal_share"]].mean()
        ax.plot(means.true_signal_share, means.signal_share, marker="o", ms=3, lw=1, label=genre)
    ax.plot([0, 1], [0, 1], "k--", lw=0.8, label="perfect estimate")
    ax.set(xlabel="true signal share", ylabel="signal_share (calibration from Sukarno)", xlim=(0.2, 1.02), ylim=(0, 1.02),
           title=f"Injected noise, {sample.doc.nunique()} sampled documents, calibration frozen")
    ax.legend(fontsize=7, loc="lower right")
    fig.tight_layout()
    fig.savefig(RESULTS / "e3_corpus_noise.png", dpi=120)


if __name__ == "__main__":
    main()
