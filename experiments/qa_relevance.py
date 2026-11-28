"""Experiment E5: task relevance against human gold labels (QASPER papers, SQuAD 2.0 Wikipedia articles).

E2 used gold sections written by Claude. Here the tasks are the datasets' questions and the gold chunks are
those holding the evidence their human annotators marked (see experiments/qa_datasets.py for the rules).
Same questions, same keep rule. Theories, fixed before the run (see REPORT.md):

- T11  `needed` separates gold from non-gold chunks: ROC-AUC ≥ 0.9, in each dataset.
- T12  keep rule needed ≥ 0.3: mean recall ≥ 0.9 and median kept/gold tokens ≤ 2, in each dataset.
- T13  QASPER unanswerable questions (the paper lacks the answer): nothing kept for ≥ 50% of them. The bar
       is lower than E2's 80% because these questions were written from the abstract: near-misses by design.
       SQuAD's unanswerable questions are adversarial and unanswerable only from one paragraph, not
       necessarily from the whole article: reported, no threshold.

Intervals are 95% bootstrap over documents (experiments/stats.py).

Run from the repo root:   uv run python -m experiments.qa_relevance
Writes results/e5_qa.csv (one row per task x chunk) and results/e5_qa.md.
"""

from pathlib import Path

import pandas as pd
from sklearn.metrics import roc_auc_score

from experiments import qa_datasets
from experiments.stats import fmt
from experiments.task_relevance import KEEP, QUESTIONS, THRESHOLDS, auc, ask_document, distill

ROOT = Path(__file__).parent.parent
RESULTS = ROOT / "results"
DATASETS = ["qasper", "squad"]


def annotator_agreement(tasks: list[dict]) -> tuple[float, float, int]:
    """Post hoc: take one annotator's evidence chunks as a prediction of another's (every ordered pair, on
    questions with 2+ annotators): mean recall and precision, and the number of questions."""
    recalls, precisions, n = [], [], 0
    for task in tasks:
        sets = [set(a) for a in task.get("annotators", [])]
        if len(sets) < 2:
            continue
        n += 1
        for i, a in enumerate(sets):
            for j, b in enumerate(sets):
                if i != j:
                    recalls.append(len(a & b) / len(b))
                    precisions.append(len(a & b) / len(a))
    return sum(recalls) / len(recalls), sum(precisions) / len(precisions), n


def main() -> None:
    frames, all_tasks = [], {}
    for dataset in DATASETS:
        loaded = qa_datasets.load(dataset)
        all_tasks[dataset] = [t for _, tasks in loaded for t in tasks]
        for doc, tasks in loaded:
            _, rows = ask_document(doc, tasks)
            frames.append(rows.assign(dataset=dataset))
    df = pd.concat(frames, ignore_index=True)
    df.to_csv(RESULTS / "e5_qa.csv", index=False)

    out = ["# E5 – task relevance against human gold labels (model jev-1.14.0)", ""]
    verdicts = []
    for dataset in DATASETS:
        d = df[df.dataset == dataset]
        has_gold = d.groupby(["doc", "task"]).gold.transform("any")
        present, absent = d[has_gold], d[~has_gold]
        docs = present.doc.unique()
        kept = distill(present, "needed", KEEP)

        summary = pd.DataFrame({q: {
            "ROC-AUC pooled": f"{roc_auc_score(present.gold, present[q]):.3f}",
            "ROC-AUC per document": fmt([auc(present[present.doc == doc], q) for doc in docs], 3),
        } for q in QUESTIONS}).T
        curve = pd.DataFrame({(q, th): {**distill(present, q, th)[["tokens_kept", "recall", "precision"]].mean(),
                                        "median kept_vs_gold": distill(present, q, th).kept_vs_gold.median()}
                              for q in QUESTIONS for th in THRESHOLDS}).T
        absent_kept = distill(absent, "needed", KEEP).tokens_kept
        nothing_kept = (absent.groupby(["doc", "task"]).needed.max() < KEEP)
        out += [f"## {dataset}: {len(docs)} documents, {present.groupby(['doc', 'task']).ngroups} answerable and "
                f"{absent.groupby(['doc', 'task']).ngroups} unanswerable tasks, {d.drop_duplicates(['doc', 'chunk']).shape[0]} chunks", "",
                summary.to_markdown(), "",
                curve.to_markdown(floatfmt=".3f"), "",
                f"Keep rule needed ≥ {KEEP}, per document mean [95% CI]: recall {fmt(kept.groupby('doc').recall.mean())}, "
                f"tokens kept {fmt(kept.groupby('doc').tokens_kept.mean())}, kept/gold {fmt(kept.groupby('doc').kept_vs_gold.median())}", "",
                f"Unanswerable tasks: nothing kept for {nothing_kept.mean():.0%}; mean tokens kept {absent_kept.mean():.1%} "
                f"(answerable tasks: {kept.tokens_kept.mean():.1%})", ""]
        if dataset == "qasper":
            recall_h, precision_h, n = annotator_agreement(all_tasks[dataset])
            out += [f"Post hoc, human agreement on evidence chunks ({n} questions with 2+ annotators): one annotator's "
                    f"chunks recover {recall_h:.2f} of another's, with precision {precision_h:.2f}. "
                    f"Jev at needed ≥ {KEEP} against the union of annotators: recall {kept.recall.mean():.2f}, "
                    f"precision {kept.precision.mean():.2f}.", ""]

        pooled_auc = roc_auc_score(present.gold, present.needed)
        recall, ratio = kept.recall.mean(), kept.kept_vs_gold.median()
        verdicts += [
            f"- T11 {dataset}: needed ROC-AUC ≥ 0.9: {pooled_auc:.3f} → {'HELD' if pooled_auc >= 0.9 else 'FAILED'}",
            f"- T12 {dataset}: recall ≥ 0.9 and kept/gold ≤ 2 at needed ≥ {KEEP}: recall {recall:.2f}, kept/gold {ratio:.2f} → "
            f"{'HELD' if recall >= 0.9 and ratio <= 2 else 'FAILED'}",
        ]
        if dataset == "qasper":
            verdicts.append(f"- T13 qasper: nothing kept for ≥ 50% of unanswerable questions: {nothing_kept.mean():.0%} → "
                            f"{'HELD' if nothing_kept.mean() >= 0.5 else 'FAILED'}")

    report = "\n".join(out + ["## Verdicts", ""] + verdicts)
    print(report)
    (RESULTS / "e5_qa.md").write_text(report + "\n")


if __name__ == "__main__":
    main()
