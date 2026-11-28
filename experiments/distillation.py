"""Would it work? What an agent's context gains when Jev filters it.

Reads the saved results of E2, E3, E4 and E5 (no new Jev calls; replays from the cache) and measures, as an
agent would experience it, the context before and after filtering:

Task mode, per labelled task (keep chunks with `needed` ≥ threshold, the rule of `lucix denoise`):
- tokens removed    1 - kept tokens / document tokens
- signal kept       gold tokens kept / gold tokens
- task complete     every gold chunk kept: nothing the agent needed was dropped
- signal density    gold tokens / all tokens, in the full document and in the kept context (lift = after / before)
- SNR               gold tokens / non-gold tokens, before and after
- oracle            the same if exactly the gold chunks were kept: the ceiling for chunk-level filtering
Signal is counted at chunk level: a gold chunk counts as signal in full, even if one sentence matters.

No task, natural boilerplate (E4's 38 sampled pages), keeping chunks with a score ≥ threshold:
- content kept, boilerplate removed, content density lift, against both references (trafilatura, jusText).

Noise alerts (E3's 72 sampled documents): how often "any noise Noul > 0.5" flags a chunk, by injected share.

Cost: Jev input tokens actually billed for the tool's two single-task runs, against the agent tokens saved.

Run from the repo root:   LUCIX_REPLAY=1 uv run python -m experiments.distillation
Writes results/distillation.md.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from experiments import corpus
from experiments.stats import fmt
from lucix import jev
from lucix.chunks import load_chunks
from lucix.questions import task_questions

ROOT = Path(__file__).parent.parent
RESULTS = ROOT / "results"
THRESHOLDS = [0.1, 0.3, 0.5, 0.7]
JEV_PRICE = jev.PRICE


def task_metrics(df: pd.DataFrame, threshold: float) -> pd.DataFrame:
    """One row per (doc, task): the context before and after keeping chunks with needed ≥ threshold."""
    rows = []
    for (doc, task), g in df.groupby(["doc", "task"], sort=False):
        kept = g[g.needed >= threshold]
        total, gold = g.tokens.sum(), g[g.gold].tokens.sum()
        kept_total, kept_gold = kept.tokens.sum(), kept[kept.gold].tokens.sum()
        rows.append({
            "doc": doc, "task": task, "absent": gold == 0,
            "tokens_removed": 1 - kept_total / total,
            "signal_kept": kept_gold / gold if gold else np.nan,
            "complete": float(kept.gold.sum() == g.gold.sum()) if gold else np.nan,
            "density_before": gold / total,
            "density_after": kept_gold / kept_total if kept_total else np.nan,
            "snr_before": gold / (total - gold) if total > gold else np.inf,
            "snr_after": kept_gold / (kept_total - kept_gold) if kept_total > kept_gold else np.inf,
            "oracle_removed": 1 - gold / total,
        })
    return pd.DataFrame(rows)


def task_summary(name: str, df: pd.DataFrame) -> dict:
    out = {}
    for th in THRESHOLDS:
        m = task_metrics(df, th)
        a, absent = m[~m.absent], m[m.absent]
        per_doc = a.groupby("doc")
        out[(name, th)] = {
            "tasks": len(a),
            "tokens removed": fmt(per_doc.tokens_removed.mean()),
            "signal kept": fmt(per_doc.signal_kept.mean()),
            "tasks complete": f"{a.complete.mean():.0%}",
            "density before → after (median)": f"{a.density_before.median():.2f} → {a.density_after.median():.2f}",
            "lift (median)": f"{(a.density_after / a.density_before).median():.1f}×",
            "SNR before → after (median)": f"{a.snr_before.median():.2f} → {a.snr_after.median():.2f}",
            "oracle: tokens removed": f"{a.oracle_removed.mean():.0%}",
            "absent tasks: tokens removed": f"{absent.tokens_removed.mean():.0%}" if len(absent) else "—",
        }
    return out


def web_summary(pages: pd.DataFrame) -> pd.DataFrame:
    """Keep chunks with score ≥ threshold on each page; content = tokens x reference share."""
    rows = {}
    for score in ["value", "signal_share"]:
        for th in [0.1, 0.2, 0.3, 0.5]:
            per_page = []
            for _, g in pages.groupby("page"):
                kept = g[g[score] >= th]
                row = {"tokens removed": 1 - kept.tokens.sum() / g.tokens.sum()}
                for ref, col in [("trafilatura", "reference_share"), ("jusText", "justext_share")]:
                    content, kept_content = (g.tokens * g[col]).sum(), (kept.tokens * kept[col]).sum()
                    boiler, kept_boiler = (g.tokens * (1 - g[col])).sum(), (kept.tokens * (1 - kept[col])).sum()
                    row[f"content kept ({ref})"] = kept_content / content if content else np.nan
                    row[f"boilerplate removed ({ref})"] = 1 - kept_boiler / boiler if boiler else np.nan
                    before, after = content / g.tokens.sum(), (kept_content / kept.tokens.sum() if len(kept) else np.nan)
                    row[f"density {ref}"] = (before, after)
                per_page.append(row)
            p = pd.DataFrame(per_page)
            rows[(score, th)] = {
                "tokens removed": fmt(p["tokens removed"]),
                **{c: fmt(p[c]) for c in p.columns if c.startswith(("content", "boilerplate"))},
                **{f"content density {ref} (median)": "{:.2f} → {:.2f}".format(
                    np.nanmedian([b for b, _ in p[f"density {ref}"]]), np.nanmedian([a for _, a in p[f"density {ref}"]]))
                   for ref in ["trafilatura", "jusText"]},
            }
    return pd.DataFrame(rows).T


def noise_alerts(e3: pd.DataFrame) -> pd.DataFrame:
    """Share of chunks flagged by 'any noise Noul > cut-off', by injected noise share."""
    strongest = e3[["has_filler", "has_repetition", "has_off_topic", "has_boilerplate"]].max(axis=1)
    table = pd.DataFrame({f"flagged at > {cut}": (strongest > cut).groupby(e3.target_share).mean() for cut in [0.5, 0.7, 0.9]})
    table.index = [f"{s:.0%} injected noise" if s else "clean chunks (false alarms, or real noise)" for s in table.index]
    return table


def single_task_cost() -> pd.DataFrame:
    """Jev input tokens billed for the tool's two single-task runs (3 task questions per chunk), from the cache."""
    runs = [("Sukarno.md", "Summarize Sukarno's foreign policy"),
            ("data/corpus/httpx_quickstart.md", "Upload a file with httpx")]
    rows = {}
    for path, task in runs:
        title, chunks = load_chunks(ROOT / path)
        questions = json.dumps({k: q.model_dump(mode="json", exclude_none=True)
                                for k, q in task_questions("task", task).items()})
        results = [jev.system_one(json.dumps(c.state(title), ensure_ascii=False), questions, jev.MODEL) for c in chunks]
        kept = sum(c.tokens for c, r in zip(chunks, results) if r["answers"]["task.needed"]["noul"] >= 0.3)
        doc_tokens = sum(c.tokens for c in chunks)
        jev_tokens = sum(r["input_tokens"] for r in results)
        saved = doc_tokens - kept
        rows[f"{path} — {task}"] = {
            "document tokens": doc_tokens, "Jev input tokens": jev_tokens, "Jev cost ($)": f"{jev_tokens * JEV_PRICE / 1e6:.5f}",
            "agent tokens saved": saved, "agent tokens saved per Jev token": f"{saved / jev_tokens:.2f}",
            "break-even agent price ($/Mtok)": f"{JEV_PRICE * jev_tokens / saved:.3f}",
        }
    return pd.DataFrame(rows).T


def main() -> None:
    e2 = pd.read_csv(RESULTS / "e2_tasks.csv", keep_default_na=False)
    e5 = pd.read_csv(RESULTS / "e5_qa.csv", keep_default_na=False)
    e4 = pd.read_csv(RESULTS / "e4_web_noise.csv")
    e3 = pd.read_csv(RESULTS / "e3_corpus_noise.csv")

    out = ["# Would it work? Distillation metrics", "",
           "Task mode: keep chunks with `needed` ≥ threshold. Means over documents [95% bootstrap CI]; "
           "'tasks complete' = share of tasks that kept every gold chunk.", ""]
    summary = {}
    summary |= task_summary("SQuAD 2.0 (human gold)", e5[e5.dataset == "squad"])
    summary |= task_summary("QASPER papers (human gold)", e5[e5.dataset == "qasper"])
    summary |= task_summary("11 documents, 10 genres (Claude gold)", e2)
    out += [pd.DataFrame(summary).T.to_markdown(), ""]

    genres = {d["id"]: d["genre"] for d in corpus.docs()}
    m = task_metrics(e2, 0.3)
    a = m[~m.absent]
    per_doc = a.groupby("doc", sort=False).agg(
        tasks=("task", "size"), tokens_removed=("tokens_removed", "mean"), signal_kept=("signal_kept", "mean"),
        complete=("complete", "mean"), density_before=("density_before", "median"), density_after=("density_after", "median"))
    per_doc.insert(0, "genre", [genres[d] for d in per_doc.index])
    per_doc["lift"] = per_doc.density_after / per_doc.density_before
    out += ["## Per document of the 11 (needed ≥ 0.3)", "", per_doc.to_markdown(floatfmt=".2f"), ""]

    out += ["## No task: filtering natural boilerplate on the 38 sampled web pages", "",
            "Keep chunks with score ≥ threshold. Means over pages [95% CI]. "
            "`value` = signal_share × importance (`lucix profile`'s ranking).", "",
            web_summary(e4[e4.set == "sample"]).to_markdown(), ""]
    sample = e4[e4.set == "sample"]
    for ref, col in [("trafilatura", "reference_share"), ("jusText", "justext_share")]:
        oracle = sample[sample[col] >= 0.5]
        out.append(f"Oracle by {ref} (keep chunks it rates ≥ 0.5 content): tokens removed "
                   f"{1 - oracle.tokens.sum() / sample.tokens.sum():.0%}, content kept "
                   f"{(oracle.tokens * oracle[col]).sum() / (sample.tokens * sample[col]).sum():.0%}.")
    out += ["", "## Noise alerts: share of chunks where any noise Noul passes the cut-off (E3, 72 sampled documents)", "",
            noise_alerts(e3[e3.set == "sample"]).to_markdown(floatfmt=".2f"), ""]
    out += ["## Cost of a single-task distillation (measured, Jev at $0.042 per million input tokens)", "",
            single_task_cost().to_markdown(), ""]

    report = "\n".join(out)
    print(report)
    (RESULTS / "distillation.md").write_text(report + "\n")


if __name__ == "__main__":
    main()
