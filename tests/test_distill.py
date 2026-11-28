"""Tests for lucix that need no Jev call: keep rule, estimates, context, sources, JSON, the agent output,
expand, the `lucix` command (in process, and installed, through the skill's wrapper) and the MCP server
(Jev is replaced by a fake).

    uv run pytest
"""

import asyncio
import json
import math
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from lucix import cli, distill, jev, sources
from lucix.chunks import split

WRAPPER = Path(__file__).parent.parent / "skills" / "denoise" / "scripts" / "lucix"
GUIDE = "# Guide\n\n## Setup\n\nInstall it.\n\n### Retries\n\nSet retries=3.\n\n## Usage\n\nCall it.\n"


def fake_request_many(states, questions):
    """Stands in for jev.request_many: needed 0.95 for chunks that mention retries, else 0.05."""
    return [{"model": jev.MODEL, "input_tokens": 100,
             "answers": {"needed": {"type": "noul", "noul": 0.95 if "retries" in s["chunk"] else 0.05}}}
            for s in states]


def frame(rows: list[tuple]) -> pd.DataFrame:
    """Chunks as distill() builds them, from (document, chunk, tokens, needed) tuples."""
    df = pd.DataFrame(rows, columns=["document", "chunk", "tokens", "needed"])
    return df.assign(title=[f"doc {d}" for d in df.document], source=[f"doc{d}.md" for d in df.document],
                     section=df.chunk, text=[f"text of {c}" for c in df.chunk], p_needed=jev.p_needed(df.needed))


def result(df: pd.DataFrame, threshold: float = distill.KEEP, max_tokens: int | None = None) -> distill.Distillation:
    df = df.assign(kept=distill.keep(df, threshold, max_tokens))
    return distill.Distillation("a task", threshold, max_tokens, df, jev_input_tokens=1000, model=jev.MODEL)


def test_keep_threshold_and_budget():
    df = frame([(0, "a", 100, 0.95), (0, "b", 300, 0.9), (0, "c", 50, 0.5), (0, "d", 100, 0.2)])
    assert list(distill.keep(df, 0.3)) == [True, True, True, False]
    # Budget 200: "a" fits, "b" (300) no longer does and is skipped, "c" still fits.
    assert list(distill.keep(df, 0.3, max_tokens=200)) == [True, False, True, False]


def test_estimates_count_only_documents_that_look_relevant():
    df = frame([(0, "answer", 100, 0.97), (0, "other", 100, 0.1),  # covers the task
                (1, "unrelated", 1000, 0.5)])  # top needed 0.5 < 0.7: left out of the needed text
    e = distill.estimates(df, distill.keep(df, 0.3))
    needed = 100 * float(jev.p_needed(0.97)) + 100 * float(jev.p_needed(0.1))
    assert e["documents"] == 2 and e["documents_counted"] == 1
    assert e["needed_tokens"] == pytest.approx(needed)
    assert e["tokens_kept"] == 1100 and e["needed_kept"] == pytest.approx(100 * float(jev.p_needed(0.97)) / needed)
    assert e["coverage"] == "clear"


def test_estimates_are_nan_when_no_document_covers_the_task():
    df = frame([(0, "a", 100, 0.2), (0, "b", 100, 0.05)])
    e = distill.estimates(df, distill.keep(df, 0.3))
    assert e["coverage"] == "doubtful" and e["chunks_kept"] == 0 and e["tokens_removed"] == 1
    assert math.isnan(e["needed_kept"]) and math.isnan(e["density_before"])
    assert "n/a" in distill.report(result(df))


def test_context_keeps_reading_order_and_notes_what_was_left_out():
    d = result(frame([(0, "first", 10, 0.2), (0, "second", 20, 0.9), (0, "third", 30, 0.95), (1, "x", 5, 0.1)]))
    text = distill.context(d)
    assert text.index("## second") < text.index("## third") and "## first" not in text
    assert "1 of 3 sections, 10 tokens: `first`." in text and "doc 1" not in text  # nothing kept from document 1
    assert distill.context(result(frame([(0, "a", 10, 0.1)]))) == ""


def test_as_dict_is_strict_json():
    d = result(frame([(0, "a", 10, 0.1)]))  # nothing kept: NaN estimates must become null
    json.dumps(distill.as_dict(d, agent_price=3.0), allow_nan=False)


def test_p_needed_is_monotone_probability():
    p = jev.p_needed(np.linspace(0, 1, 101))
    assert np.all(np.diff(p) >= 0) and p.min() >= 0 and p.max() <= 1


def test_title_is_the_single_h1_else_the_name():
    assert split("# Only\n\n## A\n\ntext\n", ".md", name="file")[0] == "Only"
    title, chunks = split("# One\n\ntext\n\n# Two\n\nmore\n", ".md", name="file")
    assert title == "file" and [c.id for c in chunks] == ["One", "Two"]  # several h1s are sections


def test_read_folder_skips_hidden_and_unsupported_files(tmp_path):
    (tmp_path / "a.md").write_text("# A\n\ntext\n")
    (tmp_path / "page.html").write_text("<html><head><title>Page</title></head><body><article><h1>Page</h1>"
                                        "<p>" + "Some real content here. " * 20 + "</p></article></body></html>")
    (tmp_path / "image.png").write_bytes(b"\x89PNG")
    (tmp_path / ".hidden").mkdir()
    (tmp_path / ".hidden" / "b.md").write_text("# B\n")
    docs = sources.read(str(tmp_path))
    assert [d.name for d in docs] == ["a", "page"]
    assert docs[1].suffix == ".md" and docs[1].title == "Page" and "real content" in docs[1].text


def test_distill_wires_one_question_per_chunk(monkeypatch):
    asked = []

    def spy(states, questions):
        asked.append((len(states), list(questions)))
        return fake_request_many(states, questions)

    monkeypatch.setattr(jev, "request_many", spy)
    d = distill.distill([sources.Document("guide.md", GUIDE, ".md", "guide")], "set the retries")
    assert asked == [(3, ["needed"])] and d.jev_input_tokens == 300
    assert list(d.chunks.kept) == [False, True, False]


def test_for_agent_lists_the_best_left_out_first_then_the_context():
    d = result(frame([(0, "intro", 10, 0.2), (0, "answer", 20, 0.95), (0, "close", 30, 0.25)]))
    text = distill.for_agent(d)
    assert "Coverage: clear" in text and "Kept 1 of 3 sections, 20 of 60 tokens" in text
    assert text.index("- `close`") < text.index("- `intro`")  # best first: 0.25, then 0.2
    assert text.index("\n---\n") < text.index("## answer")
    assert "Nothing was kept." in distill.for_agent(result(frame([(0, "a", 10, 0.1)])))
    two = distill.for_agent(result(frame([(0, "answer", 20, 0.95), (1, "x", 5, 0.1)])))
    assert "2 documents; nothing kept from 1: doc1.md." in two and "- `x` in doc1.md (needed 0.10, 5 tokens)" in two


def test_expand_reads_sections_back_by_name_or_path(tmp_path):
    path = tmp_path / "guide.md"
    path.write_text(GUIDE)
    text = distill.expand([str(path)], ["Retries", "Usage"])
    assert "## Setup > Retries\n\nSet retries=3." in text and "Call it." in text and "Install it." not in text
    assert "Set retries=3." in distill.expand([str(path)], ["Setup > Retries"])
    with pytest.raises(ValueError, match="`Nope`.*`Setup`, `Retries`, `Usage`"):
        distill.expand([str(path)], ["Nope"])


def test_command_line_usage_errors_exit_2():
    for argv in [[], ["denoise", "x.md"], ["denoise", "--task", "t"], ["expand", "x.md"], ["mcp", "x.md"],
                 ["profile"], ["denoise", "x.md", "--task", "t", "--section", "A"]]:
        with pytest.raises(SystemExit) as stop:
            cli.main(argv)
        assert stop.value.code == 2, argv


def test_command_line_prints_what_the_mcp_tools_return(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(jev, "request_many", fake_request_many)
    path = str(tmp_path / "guide.md")
    Path(path).write_text(GUIDE)
    cli.main(["denoise", path, "--task", "set the retries"])
    assert capsys.readouterr().out == distill.for_agent(distill.distill(sources.read(path), "set the retries"))
    cli.main(["expand", path, "-s", "Usage", "--section", "Setup"])
    assert capsys.readouterr().out == distill.expand([path], ["Usage", "Setup"])
    with pytest.raises(SystemExit) as stop:
        cli.main(["expand", path, "--section", "Nope"])
    assert stop.value.code == 1 and "lucix: error: not found: `Nope`" in capsys.readouterr().err


def test_installed_command_runs_through_the_skill_wrapper_from_another_directory(tmp_path):
    (tmp_path / "guide.md").write_text(GUIDE)
    run = subprocess.run([WRAPPER, "expand", "guide.md", "--section", "Usage"], cwd=tmp_path, capture_output=True,
                         text=True)
    assert run.returncode == 0 and "## Usage\n\nCall it." in run.stdout
    run = subprocess.run([WRAPPER, "--version"], cwd=tmp_path, capture_output=True, text=True)
    assert run.returncode == 0 and run.stdout.startswith("lucix ")


def test_mcp_tools_return_what_the_command_line_prints(tmp_path, monkeypatch):
    from mcp import Client

    from lucix import server

    monkeypatch.setattr(jev, "request_many", fake_request_many)
    path = str(tmp_path / "guide.md")
    Path(path).write_text(GUIDE)

    async def session():
        async with Client(server.server) as client:
            tools = {t.name for t in (await client.list_tools()).tools}
            calls = [await client.call_tool("denoise", {"sources": [path], "task": "set the retries"}),
                     await client.call_tool("expand", {"sources": [path], "sections": ["Usage"]}),
                     await client.call_tool("expand", {"sources": [path], "sections": ["Nope"]})]
            return tools, calls

    tools, (denoised, expanded, missing) = asyncio.run(session())
    assert tools == {"denoise", "expand"}
    assert denoised.content[0].text == distill.for_agent(distill.distill(sources.read(path), "set the retries"))
    assert expanded.content[0].text == distill.expand([path], ["Usage"]) and not expanded.is_error
    assert missing.is_error and "not found: `Nope`" in missing.content[0].text
