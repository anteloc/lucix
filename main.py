"""Give an agent only what its task needs: cut documents down with Jev and estimate what its context gains.

    uv run main.py Sukarno.md --task "Summarize Sukarno's foreign policy"       # report on stdout
    uv run main.py docs/ https://example.org/page --task "..." --out out/       # also context.md, report.json
    uv run main.py notes.md --task "..." --max-tokens 4000 --print context      # just the context, to pipe on
    uv run main.py docs/ --task "..." --threshold 0.7 --print agent             # what an agent reads
    uv run main.py docs/guide.md --expand "Installation"                        # a left-out section, in full
    uv run main.py --mcp                                                        # the same, as an MCP server
    uv run main.py Sukarno.md                                                   # no task: intrinsic signal

Agents run it through skills/denoise/scripts/denoise (same arguments, from any directory), or --mcp.

Sources: files (.md split by headings, .py by code, .html converted, anything else as plain text), folders,
http(s) URLs and "-" for stdin. What each number means and how far to trust it: snr/distill.py and the
"Tool" section of REPORT.md.
"""

import argparse
import json
import re
from pathlib import Path

import pandas as pd

from snr import distill, jev, sources
from snr.chunks import split
from snr.questions import INTRINSIC

YES = 0.7  # a Noul above this counts as yes (the Jev skill's default)
FLAGS = {"has_filler": "filler", "has_repetition": "repetition", "has_off_topic": "off-topic",
         "has_boilerplate": "boilerplate"}


def intrinsic_table(chunks, answers) -> pd.DataFrame:
    return pd.DataFrame({
        "section": [c.id for c in chunks],
        "tokens": [c.tokens for c in chunks],
        "signal": [jev.signal_share(a) for a in answers],  # calibrated share of signal tokens
        "importance": [a["importance"] for a in answers],  # 0 trivia .. 1 essential
        "noise found": [", ".join(name for q, name in FLAGS.items() if a[q] > YES) for a in answers],
    }).assign(value=lambda t: t.signal * t.importance).sort_values("value", ascending=False)


def intrinsic(documents: list[sources.Document]) -> None:
    """No task known: how dense, important and noise-free each section is (experiments E1, E3, E4)."""
    for doc in documents:
        title, chunks = split(doc.text, doc.suffix, doc.title, doc.name)
        table = intrinsic_table(chunks, jev.ask_many([c.state(title) for c in chunks], INTRINSIC))
        print(f"## {title}\n\n{table.to_markdown(index=False, floatfmt='.2f')}\n")
        print(f"{len(chunks)} sections, {table.tokens.sum()} tokens, "
              f"SNR {jev.snr(list(table.tokens), list(table.signal)):.2f} (signal tokens / noise tokens)\n")


def save(out: Path, documents: list[sources.Document], d: distill.Distillation, agent_price: float | None) -> None:
    """context.md, report.md, report.json, and sources/: what Jev read of each page or stdin."""
    out.mkdir(parents=True, exist_ok=True)
    (out / "context.md").write_text(distill.context(d))
    (out / "report.md").write_text(distill.report(d, agent_price))
    (out / "report.json").write_text(json.dumps(distill.as_dict(d, agent_price), indent=1, ensure_ascii=False) + "\n")
    for i, doc in enumerate(documents):
        if doc.source == "-" or doc.source.startswith("http") or Path(doc.source).suffix.lower() in sources.HTML:
            (out / "sources").mkdir(exist_ok=True)
            (out / "sources" / f"{i:02d}_{re.sub(r'[^A-Za-z0-9]+', '_', doc.name)[:60]}{doc.suffix}").write_text(doc.text)


def main() -> None:
    parser = argparse.ArgumentParser(description="Cut documents down to what an agent's task needs, with Jev, "
                                                 "and estimate what the agent's context gains.")
    parser.add_argument("sources", nargs="*", metavar="SOURCE", help="file, folder, http(s) URL, or - for stdin")
    parser.add_argument("--task", help="the agent's task; without it, score each section's intrinsic signal")
    parser.add_argument("--threshold", type=float, help=f"keep chunks with needed ≥ this (default {distill.KEEP})")
    parser.add_argument("--max-tokens", type=int, help="token budget for the kept context, most-needed chunks first")
    parser.add_argument("--agent-price", type=float, metavar="USD",
                        help="the agent model's price per million input tokens, to show the saving per read")
    parser.add_argument("--out", type=Path, help="write context.md, report.md, report.json (and sources/) here")
    parser.add_argument("--print", choices=["report", "agent", "context", "json"], dest="show",
                        help="what to print on stdout: report (default), agent (coverage, what was cut, the "
                             "best sections left out, then the context), context, or json")
    parser.add_argument("--expand", action="append", metavar="SECTION",
                        help="print this section of the SOURCEs in full, e.g. one the context left out "
                             "(repeatable; no --task, no Jev call)")
    parser.add_argument("--mcp", action="store_true",
                        help="serve `denoise` and `expand` as an MCP server on stdio (no other arguments)")
    args = parser.parse_args()

    task_only = [f for f, v in [("--threshold", args.threshold), ("--max-tokens", args.max_tokens),
                                ("--agent-price", args.agent_price), ("--out", args.out), ("--print", args.show)]
                 if v is not None]
    if args.mcp:
        if args.sources or args.task or args.expand or task_only:
            parser.error("--mcp takes no other arguments")
        from snr import server  # the MCP SDK loads only in this mode

        return server.run()
    if not args.sources:
        parser.error("give at least one SOURCE (or --mcp)")
    if args.expand and (args.task or task_only):
        parser.error(f"{', '.join((['--task'] if args.task else []) + task_only)}: not used with --expand")
    if not args.task and not args.expand and task_only:
        parser.error(f"{', '.join(task_only)}: only used with --task")
    try:
        if args.expand:
            print(distill.expand(args.sources, args.expand), end="")
        elif args.task:
            with_task(args)
        else:
            intrinsic(sources.read_all(args.sources))
    except ValueError as e:  # bad sources, sections not found: a message, not a traceback
        parser.exit(1, f"{parser.prog}: error: {e}\n")


def with_task(args: argparse.Namespace) -> None:
    documents = sources.read_all(args.sources)
    threshold = distill.KEEP if args.threshold is None else args.threshold
    d = distill.distill(documents, args.task, threshold, args.max_tokens)
    if args.out:
        save(args.out, documents, d, args.agent_price)
    show = args.show or "report"
    if show == "report":
        print(distill.report(d, args.agent_price))
    elif show == "agent":
        print(distill.for_agent(d), end="")
    elif show == "context":
        print(distill.context(d), end="")
    else:
        print(json.dumps(distill.as_dict(d, args.agent_price), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
