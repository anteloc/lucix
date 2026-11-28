"""Experiment E2: does Jev find the chunks an agent needs for a task? (task-conditioned mode)

For every document in data/corpus.toml, asks the three task questions (`lucix.questions.task_questions`)
for every task in data/tasks/<doc id>.toml, all in one request per chunk. Checks, against the gold
sections, the theories fixed before the corpus run (see REPORT.md):

- T4a′ `needed` separates gold from non-gold chunks: pooled ROC-AUC ≥ 0.9, and ≥ 0.8 in every document.
- T4b′ the default keep rule (needed ≥ 0.3) keeps ≥ 90% of gold chunks on average, with a distilled
       context at most 2x the gold tokens (median over tasks).
- T4c  for ≥ 80% of the absent tasks (gold = []), nothing is kept.

Run from the repo root:   uv run python -m experiments.task_relevance
Writes results/e2_tasks.csv (one row per task x chunk), results/e2_distillation.png, results/e2_tasks.md,
and results/corpus_chunks.md (every chunk's id and opening, for reviewing the gold sets).
"""

import tomllib
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import average_precision_score, roc_auc_score

from experiments import corpus
from lucix import jev
from lucix.chunks import load_chunks
from lucix.questions import task_questions

ROOT = Path(__file__).parent.parent
RESULTS = ROOT / "results"
QUESTIONS = ["needed", "on_subject", "relevant_share"]
THRESHOLDS = [0.3, 0.5, 0.7]
KEEP = 0.3  # the default keep rule of `lucix denoise`


def distill(df: pd.DataFrame, question: str, threshold: float) -> pd.DataFrame:
    """Per task: keep chunks whose answer ≥ threshold; how many tokens and gold chunks survive."""
    rows = []
    for (doc, task), g in df.groupby(["doc", "task"], sort=False):
        kept = g[g[question] >= threshold]
        gold_tokens = g[g.gold].tokens.sum()
        rows.append({
            "doc": doc, "task": task, "gold": int(g.gold.sum()),
            "tokens_kept": kept.tokens.sum() / g.tokens.sum(),
            "recall": kept.gold.sum() / g.gold.sum() if g.gold.any() else np.nan,
            "precision": kept.gold.mean() if len(kept) else np.nan,
            "kept_vs_gold": kept.tokens.sum() / gold_tokens if gold_tokens else np.nan,
            "missed": ", ".join(g[g.gold & (g[question] < threshold)].chunk),
        })
    return pd.DataFrame(rows).set_index(["doc", "task"])


def auc(g: pd.DataFrame, q: str) -> float:
    return roc_auc_score(g.gold, g[q]) if g.gold.nunique() == 2 else np.nan


def gold_tasks(doc: dict) -> list[dict]:
    """The hand-written gold set of a corpus document (data/tasks/<id>.toml)."""
    return tomllib.loads((ROOT / "data" / "tasks" / f"{doc['id']}.toml").read_text())["tasks"]


def ask_document(doc: dict, tasks: list[dict]) -> tuple[list, pd.DataFrame]:
    """Ask every task's questions about every chunk (one request per chunk); one row per task x chunk."""
    title, chunks = load_chunks(ROOT / doc["path"], doc["title"])
    ids = {c.id for c in chunks}
    for t in tasks:
        assert set(t["gold"]) <= ids, f"{doc['id']}/{t['id']}: unknown sections {set(t['gold']) - ids}"
    # One request per chunk, carrying every task's questions (speculative fan-out).
    questions = {k: q for t in tasks for k, q in task_questions(t["id"], t["text"]).items()}
    answers = jev.ask_many([c.state(title) for c in chunks], questions)
    rows = pd.DataFrame([
        {"doc": doc["id"], "task": t["id"], "chunk": c.id, "tokens": c.tokens, "gold": c.id in t["gold"],
         **{q: a[f"{t['id']}.{q}"] for q in QUESTIONS}}
        for c, a in zip(chunks, answers) for t in tasks
    ])
    return chunks, rows


def main() -> None:
    previews, frames = ["# Corpus chunks (id, tokens, opening words)", ""], []
    for doc in corpus.docs():
        chunks, rows = ask_document(doc, gold_tasks(doc))
        frames.append(rows)
        previews += [f"## {doc['id']}: {doc['title']}", ""]
        previews += [f"- `{c.id}` ({c.tokens}): {' '.join(c.text.split())[:110]}" for c in chunks] + [""]
    (RESULTS / "corpus_chunks.md").write_text("\n".join(previews))

    df = pd.concat(frames, ignore_index=True)
    df.to_csv(RESULTS / "e2_tasks.csv", index=False)
    has_gold = df.groupby(["doc", "task"]).gold.transform("any")
    present, absent = df[has_gold], df[~has_gold]
    docs = list(dict.fromkeys(df.doc))

    out = [f"# E2 – task relevance ({present.groupby(['doc', 'task']).ngroups} tasks with gold sections, "
           f"{absent.groupby(['doc', 'task']).ngroups} absent tasks, {len(docs)} documents, model {jev.MODEL})", ""]

    # Separation of gold vs non-gold, pooled over all tasks.
    sep = pd.DataFrame({q: {
        "ROC-AUC (pooled)": roc_auc_score(present.gold, present[q]),
        "ROC-AUC (mean per task)": present.groupby(["doc", "task"]).apply(auc, q, include_groups=False).mean(),
        "average precision": average_precision_score(present.gold, present[q]),
    } for q in QUESTIONS}).T
    out += ["## Gold vs non-gold separation, all documents", "", sep.to_markdown(floatfmt=".3f"), ""]

    # Distillation, averaged over tasks.
    def summary(q: str, th: float) -> dict:
        d = distill(present, q, th)
        return {**d[["tokens_kept", "recall", "precision"]].mean(), "median kept_vs_gold": d.kept_vs_gold.median()}

    curve = pd.DataFrame({(q, th): summary(q, th) for q in QUESTIONS for th in THRESHOLDS}).T
    curve.index.names = ["question", "threshold"]
    out += ["## Distillation: keep chunks with answer ≥ threshold (mean over tasks)", "",
            curve.to_markdown(floatfmt=".3f"), ""]

    # Per document.
    kept = distill(df, "needed", KEEP)
    per_doc = pd.DataFrame({doc: {
        "chunks": df[df.doc == doc].chunk.nunique(),
        "tokens": df[df.doc == doc].drop_duplicates("chunk").tokens.sum(),
        "ROC-AUC needed": auc(present[present.doc == doc], "needed"),
        "AP relevant_share": average_precision_score(present[present.doc == doc].gold,
                                                     present[present.doc == doc].relevant_share),
        f"recall@{KEEP}": kept.loc[doc].recall.mean(),
        f"tokens kept@{KEEP}": kept.loc[doc][kept.loc[doc].gold > 0].tokens_kept.mean(),
        "kept_vs_gold (median)": kept.loc[doc].kept_vs_gold.median(),
        "absent max needed": absent[absent.doc == doc].needed.max(),
    } for doc in docs}).T
    out += [f"## Per document (keep rule needed ≥ {KEEP})", "", per_doc.to_markdown(floatfmt=".2f"), ""]
    out += [f"## Per task, needed ≥ {KEEP}", "", kept.to_markdown(floatfmt=".2f"), ""]

    # Informational: task-level SNR, estimated (relevant_share) vs true (gold tokens / non-gold tokens).
    snr_rows = {key: {"true": g[g.gold].tokens.sum() / g[~g.gold].tokens.sum(),
                      "estimated": jev.snr(list(g.tokens), list(g.relevant_share))}
                for key, g in present.groupby(["doc", "task"])}
    snr_table = pd.DataFrame(snr_rows).T
    out += [f"Informational: task SNR from relevant_share vs true, Spearman ρ across tasks = "
            f"{spearmanr(snr_table.estimated, snr_table.true).statistic:.2f}", ""]

    # Verdicts.
    pooled_auc = sep.loc["needed", "ROC-AUC (pooled)"]
    worst_doc = per_doc["ROC-AUC needed"].idxmin()
    at_keep = curve.loc[("needed", KEEP)]
    absent_clean = (absent.groupby(["doc", "task"]).needed.max() < KEEP).mean()

    def verdict(ok: bool) -> str:
        return "HELD" if ok else "FAILED"

    out += [
        "## Verdicts", "",
        f"- T4a′ needed ROC-AUC ≥ 0.9 pooled and ≥ 0.8 per document: pooled {pooled_auc:.3f}, worst "
        f"{worst_doc} {per_doc.loc[worst_doc, 'ROC-AUC needed']:.3f} → "
        f"{verdict(pooled_auc >= 0.9 and per_doc['ROC-AUC needed'].min() >= 0.8)}",
        f"- T4b′ needed ≥ {KEEP}: mean recall ≥ 0.9 and median kept/gold tokens ≤ 2: recall {at_keep.recall:.2f}, "
        f"kept/gold {at_keep['median kept_vs_gold']:.2f} → "
        f"{verdict(at_keep.recall >= 0.9 and at_keep['median kept_vs_gold'] <= 2)}",
        f"- T4c nothing kept for ≥ 80% of absent tasks: {absent_clean:.0%} → {verdict(absent_clean >= 0.8)}",
    ]
    report = "\n".join(out)
    print(report)
    (RESULTS / "e2_tasks.md").write_text(report + "\n")

    # Plot: tokens kept vs gold recall as the threshold sweeps, one line per question (all tasks).
    fig, ax = plt.subplots(figsize=(6, 4.5))
    for q in QUESTIONS:
        points = [distill(present, q, th)[["tokens_kept", "recall"]].mean() for th in np.linspace(0.02, 0.98, 49)]
        ax.plot([p.tokens_kept for p in points], [p.recall for p in points], label=q)
        dot = distill(present, q, KEEP)[["tokens_kept", "recall"]].mean()
        ax.plot(dot.tokens_kept, dot.recall, "ko", ms=4)
    ax.plot([0, 1], [0, 1], "k--", lw=0.8, label="random chunks")
    ax.set(xlabel="share of document tokens kept", ylabel="share of gold chunks kept",
           title=f"Distilling {len(docs)} documents per task (dots: threshold {KEEP})", xlim=(0, 1), ylim=(0, 1.02))
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(RESULTS / "e2_distillation.png", dpi=120)


if __name__ == "__main__":
    main()
