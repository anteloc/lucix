"""Is Jev worth it? Jev's `needed` against the standard ways to pick chunks for a task, for the same context.

The tool's results (REPORT.md) compare filtering against keeping everything. The useful question is whether
Jev beats what an agent could use instead. Five ways to rank a document's chunks for a task:
- truncation   reading order: what an agent gets when the document is cut to fit, with no tool at all
- BM25         keyword search (rank-bm25, Okapi BM25, IDF within the document, lower-cased words)
- embeddings   dense retrieval: cosine similarity of the task and the chunk (sentence-transformers,
               BAAI/bge-base-en-v1.5, with its query instruction)
- reranker     a cross-encoder reading task and chunk together (sentence-transformers, BAAI/bge-reranker-base):
               the usual second stage of a search pipeline, and the strongest of the free methods here
- Jev          `needed` (the answers saved by E2 and E5)
Every method sees what Jev sees: the document title, the section path and the chunk text. The embedding
model and the reranker read at most 512 tokens per chunk; longer chunks are cut, as they would be in use.

Each method keeps chunks in rank order (reading order on ties) and skips any that no longer fit, like the
tool's --max-tokens. Budgets: 10%, 25% and 50% of each document's tokens, and Jev's own operating point
(the tokens Jev keeps at needed ≥ 0.3, given to every method). Metrics, per answerable task:
- needed text kept   labelled needed tokens kept / labelled needed tokens (mean over documents [95% CI])
- complete           share of tasks that kept every labelled chunk
- ROC-AUC            per task, gold chunks against the others (mean over documents [95% CI])

The local models' scores are computed once into results/baseline_scores.csv, and the time each method took
into results/baseline_seconds.json (delete both to recompute; the timings saved are those of the first run,
rounded to the second).
Run from the repo root:   LUCIX_REPLAY=1 uv run --group baselines python -m experiments.baseline
Writes results/baseline.md. No Jev calls.
"""

import json
import re
import sys
import time
from pathlib import Path

import pandas as pd
from rank_bm25 import BM25Okapi
from sklearn.metrics import roc_auc_score

from experiments import corpus, qa_datasets
from experiments.stats import fmt
from experiments.task_relevance import KEEP, gold_tasks
from lucix.chunks import load_chunks

ROOT = Path(__file__).parent.parent
RESULTS = ROOT / "results"
SCORES = RESULTS / "baseline_scores.csv"
SECONDS = RESULTS / "baseline_seconds.json"
SHARES = [0.10, 0.25, 0.50]
METHODS = ["truncation", "BM25", "embeddings", "reranker", "Jev"]
EMBEDDER = "BAAI/bge-base-en-v1.5"
QUERY_INSTRUCTION = "Represent this sentence for searching relevant passages: "  # from the bge v1.5 model card
RERANKER = "BAAI/bge-reranker-base"
DEVICE = None  # sentence-transformers' choice: CUDA, Apple GPU (MPS) or CPU. About 10 reranker pairs/s on an
               # Apple M-series GPU; far slower while the machine is swapping.
JEV_BUDGET = f"Jev's own (needed ≥ {KEEP})"


def words(text: str) -> list[str]:
    return re.findall(r"\w+", text.lower())


def datasets() -> dict[str, tuple[str, list[tuple[dict, list[dict]]]]]:
    """{name: (dataset column in e5_qa.csv or "e2", [(doc, tasks)])}: the same documents and tasks as E2 and E5."""
    return {
        "SQuAD 2.0 (human labels)": ("squad", qa_datasets.load("squad")),
        "QASPER papers (human labels)": ("qasper", qa_datasets.load("qasper")),
        "11 documents (Claude labels)": ("e2", [(d, gold_tasks(d)) for d in corpus.docs()]),
    }


def local_scores(sets: dict) -> tuple[pd.DataFrame, dict[str, float]]:
    """One row per (dataset, doc, answerable task, chunk) with each local method's score; and seconds per method.
    Tasks with nothing to find (gold = []) are skipped: the comparison only scores answerable tasks."""
    from sentence_transformers import CrossEncoder, SentenceTransformer  # only this script needs torch

    embedder = SentenceTransformer(EMBEDDER, device=DEVICE)
    reranker = CrossEncoder(RERANKER, max_length=512, device=DEVICE)
    seconds = {"BM25": 0.0, "embeddings": 0.0, "reranker": 0.0}
    rows = []
    for dataset, docs in sets.values():
        for n, (doc, tasks) in enumerate(docs, 1):
            print(f"{dataset}: document {n} of {len(docs)}", file=sys.stderr, flush=True)
            tasks = [t for t in tasks if t["gold"]]
            title, chunks = load_chunks(ROOT / doc["path"], doc["title"])
            passages = [f"{title}\n{c.section}\n\n{c.text}" for c in chunks]
            queries = [t["text"] for t in tasks]

            start = time.perf_counter()
            bm25 = BM25Okapi([words(p) for p in passages])
            keyword = [bm25.get_scores(words(q)) for q in queries]
            seconds["BM25"] += time.perf_counter() - start

            start = time.perf_counter()
            chunk_vectors = embedder.encode(passages, normalize_embeddings=True, batch_size=16)
            task_vectors = embedder.encode([QUERY_INSTRUCTION + q for q in queries], normalize_embeddings=True)
            similarity = task_vectors @ chunk_vectors.T
            seconds["embeddings"] += time.perf_counter() - start

            start = time.perf_counter()
            reranked = reranker.predict([(q, p) for q in queries for p in passages], batch_size=16)
            reranked = reranked.reshape(len(queries), len(passages))
            seconds["reranker"] += time.perf_counter() - start

            for i, t in enumerate(tasks):
                for j, c in enumerate(chunks):
                    rows.append({"dataset": dataset, "doc": doc["id"], "task": t["id"], "chunk": c.id, "position": j,
                                 "BM25": keyword[i][j], "embeddings": float(similarity[i, j]),
                                 "reranker": float(reranked[i, j])})
    return pd.DataFrame(rows), seconds


def select(g: pd.DataFrame, rank: str, budget: float) -> pd.Series:
    """Chunks in rank order (highest first, reading order on ties), skipping any that no longer fit."""
    kept, used = pd.Series(False, index=g.index), 0
    for i in g.sort_values([rank, "position"], ascending=[False, True]).index:
        if used + g.tokens[i] <= budget:
            kept[i], used = True, used + g.tokens[i]
    return kept


def compare(df: pd.DataFrame) -> pd.DataFrame:
    """One row per (task, budget, method): needed text kept and complete; plus ROC-AUC rows."""
    df = df.assign(truncation=-df.position, Jev=df.needed)
    rows = []
    for (doc, task), g in df.groupby(["doc", "task"], sort=False):
        gold = g[g.gold].tokens.sum()
        if not gold:
            continue
        budgets = {f"{s:.0%} of tokens": s * g.tokens.sum() for s in SHARES}
        budgets[JEV_BUDGET] = g[g.needed >= KEEP].tokens.sum()
        for name, budget in budgets.items():
            for method in METHODS:
                kept = select(g, method, budget)
                rows.append({"doc": doc, "task": task, "budget": name, "method": method,
                             "kept": g[kept & g.gold].tokens.sum() / gold,
                             "complete": float(g[kept].gold.sum() == g.gold.sum())})
        if g.gold.nunique() == 2:
            rows += [{"doc": doc, "task": task, "budget": "ROC-AUC", "method": m, "kept": roc_auc_score(g.gold, g[m])}
                     for m in METHODS]
    return pd.DataFrame(rows)


def table(results: pd.DataFrame) -> pd.DataFrame:
    out = {}
    for budget, b in results.groupby("budget", sort=False):
        for method in METHODS:
            m = b[b.method == method]
            cell = fmt(m.groupby("doc").kept.mean(), 3 if budget == "ROC-AUC" else 2)
            out.setdefault(budget, {})[method] = cell if budget == "ROC-AUC" else f"{cell}; complete {m.complete.mean():.0%}"
    return pd.DataFrame(out).T


def main() -> None:
    sets = datasets()
    if SCORES.exists():
        scores = pd.read_csv(SCORES, keep_default_na=False)  # task ids like "nan" stay strings
        seconds = json.loads(SECONDS.read_text()) if SECONDS.exists() else None
    else:
        scores, seconds = local_scores(sets)
        scores.to_csv(SCORES, index=False)
        SECONDS.write_text(json.dumps({m: round(s) for m, s in seconds.items()}) + "\n")

    e5 = pd.read_csv(RESULTS / "e5_qa.csv", keep_default_na=False)
    e2 = pd.read_csv(RESULTS / "e2_tasks.csv", keep_default_na=False).assign(dataset="e2")
    answers = pd.concat([e5, e2], ignore_index=True)

    summary, sections = {}, []
    answers = answers[answers.groupby(["dataset", "doc", "task"]).gold.transform("any")]  # answerable tasks only
    for name, (dataset, _) in sets.items():
        a = answers[answers.dataset == dataset]
        df = a.merge(scores[scores.dataset == dataset].drop(columns="dataset"), on=["doc", "task", "chunk"],
                     validate="one_to_one")
        assert len(df) == len(a), f"{name}: {len(a) - len(df)} rows did not match their chunks"
        results = compare(df)
        tasks = results[["doc", "task"]].drop_duplicates().shape[0]
        for budget in [JEV_BUDGET, "25% of tokens"]:
            b = results[results.budget == budget]
            summary[(budget, f"{name}, {tasks} tasks")] = {m: f"{b[b.method == m].complete.mean():.0%}" for m in METHODS}
        sections += [f"## {name}: {tasks} answerable tasks", "", table(results).to_markdown(), ""]

    out = ["# Is Jev worth it? Jev against truncation, keyword search, embeddings and a reranker", "",
           "## Summary: share of tasks that kept every labelled chunk, for the same token budget", "",
           pd.DataFrame(summary).T.to_markdown(), "",
           "Cells below: needed text kept, mean over documents [95% CI]; complete = tasks that kept every labelled "
           "chunk. Last row: ROC-AUC per task of each ranking.", "", *sections]
    if seconds:
        out += [f"Local scoring time for {len(scores):,} (task, chunk) pairs on this machine: "
                + ", ".join(f"{m} {s:,.0f} s" for m, s in seconds.items()) + ".", ""]
    report = "\n".join(out)
    print(report)
    (RESULTS / "baseline.md").write_text(report + "\n")


if __name__ == "__main__":
    main()
