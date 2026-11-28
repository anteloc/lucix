"""Profile: the intrinsic questions on every chunk of every corpus document (no gold labels).

Describes each document (estimated SNR, which noise types Jev flags, the lowest-signal chunks) and
checks three expectations about natural noise, stated before the run (see REPORT.md):

- P1  pandas README: the badge table ("pandas README #2") has the lowest signal_share in its document.
- P2  pydantic issue: the 14 parts of comment 70 (one pasted `pip install` log) average below the
      thread's median signal_share.
- P3  TypeSafe client API: the signature-markup parts (`system\\_one (part 1)` to `(part 4)`) average a
      lower signal_share than the document's other chunks.

Run from the repo root:   uv run python -m experiments.profile
Writes results/profile_corpus.csv and results/profile_corpus.md.
"""

from pathlib import Path

import pandas as pd

from experiments import corpus
from lucix import jev
from lucix.chunks import load_chunks
from lucix.questions import INTRINSIC

ROOT = Path(__file__).parent.parent
RESULTS = ROOT / "results"
YES = 0.7
FLAGS = ["has_filler", "has_repetition", "has_off_topic", "has_boilerplate"]


def main() -> None:
    rows = []
    for doc in corpus.docs():
        title, chunks = load_chunks(ROOT / doc["path"], doc["title"])
        answers = jev.ask_many([c.state(title) for c in chunks], INTRINSIC)
        rows += [{"doc": doc["id"], "genre": doc["genre"], "chunk": c.id, "tokens": c.tokens,
                  "signal_share": jev.signal_share(a), **a} for c, a in zip(chunks, answers)]
    df = pd.DataFrame(rows)
    df.to_csv(RESULTS / "profile_corpus.csv", index=False)

    summary = pd.DataFrame({doc: {
        "genre": g.genre.iloc[0], "chunks": len(g), "tokens": g.tokens.sum(),
        "est. signal share": (g.tokens * g.signal_share).sum() / g.tokens.sum(),
        "SNR": jev.snr(list(g.tokens), list(g.signal_share)),
        **{f"{f[4:]} (tokens)": g[g[f] > YES].tokens.sum() / g.tokens.sum() for f in FLAGS},
        "mean importance": g.importance.mean(),
    } for doc, g in df.groupby("doc", sort=False)}).T
    out = [f"# Profile of {len(summary)} documents ({len(df)} chunks, model {jev.MODEL})", "",
           f"Noise columns: share of the document's tokens in chunks where that Noul is above {YES}.", "",
           summary.to_markdown(floatfmt=".2f"), ""]

    out += ["## Lowest-signal chunks per document", ""]
    for doc, g in df.groupby("doc", sort=False):
        low = g.nsmallest(3, "signal_share")
        out.append(f"- **{doc}**: " + "; ".join(
            f"`{r.chunk}` {r.signal_share:.2f} ({', '.join(f[4:] for f in FLAGS if getattr(r, f) > YES) or 'no flag'})"
            for r in low.itertuples()))
    out.append("")

    readme = df[df.doc == "pandas_readme"]
    issue = df[df.doc == "pydantic_issue"]
    log = issue[issue.chunk.str.startswith("Comment 70 by")]
    api = df[df.doc == "typesafe_client_api"]
    markup = api.chunk.isin([f"system\\_one (part {i})" for i in range(1, 5)])
    checks = [
        ("P1 badge table is the lowest-signal chunk of the pandas README",
         readme.nsmallest(1, "signal_share").chunk.iloc[0] == "pandas README #2",
         f"lowest: {readme.nsmallest(1, 'signal_share').chunk.iloc[0]}"),
        ("P2 the pasted pip log averages below the thread's median",
         log.signal_share.mean() < issue.signal_share.median(),
         f"log {log.signal_share.mean():.2f} ({len(log)} parts) vs median {issue.signal_share.median():.2f}"),
        ("P3 signature-markup parts score below the API reference's other chunks",
         api[markup].signal_share.mean() < api[~markup].signal_share.mean(),
         f"markup {api[markup].signal_share.mean():.2f} vs others {api[~markup].signal_share.mean():.2f}"),
    ]
    out += ["## Expectations", ""] + [f"- {name}: {detail} → {'HELD' if ok else 'FAILED'}" for name, ok, detail in checks]
    report = "\n".join(out)
    print(report)
    (RESULTS / "profile_corpus.md").write_text(report + "\n")


if __name__ == "__main__":
    main()
