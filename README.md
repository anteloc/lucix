# lucix

Give an AI agent only what its task needs: cut documents down with Jev, TypeSafe's System One model, and estimate what the agent's context gains. Results, which questions work, and how far to trust the estimates: [REPORT.md](REPORT.md).

```bash
uv sync
export TYPESAFE_API_KEY=...        # not needed to replay the cached results (JEV_REPLAY=1)

uv run main.py Sukarno.md --task "Summarize Sukarno's foreign policy"          # report: estimates and metrics
uv run main.py docs/ https://example.org/page --task "..." --out out/          # + context.md, report.json, sources/
uv run main.py notes.md --task "..." --max-tokens 4000 --print context         # only the cut-down context
uv run main.py docs/ --task "..." --threshold 0.7 --print agent                # what an agent reads (below)
uv run main.py docs/guide.md --expand "Installation"                           # a left-out section, in full
cat notes.md | uv run main.py - --task "..." --threshold 0.1 --agent-price 3   # stdin, cautious, with savings in $
uv run main.py Sukarno.md                                                      # no task: intrinsic signal per section
uv run pytest                                                                  # the tool, CLI, wrapper, MCP; no Jev calls

uv run python -m experiments.sample_docs       # draw documents and web pages from the internet (data/sample.json)
uv run python -m experiments.corpus            # re-download the 11 pinned documents (data/corpus.toml)
uv run python -m experiments.noise_injection   # E1: injected noise, Sukarno (fits the calibration)
uv run python -m experiments.task_relevance    # E2: agent tasks, Claude-written gold, 11 documents
uv run python -m experiments.corpus_noise      # E3: injected noise, 82 documents (calibration frozen)
uv run python -m experiments.web_noise         # E4: natural boilerplate, 42 web pages
uv run python -m experiments.qa_relevance      # E5: agent tasks, human gold (QASPER, SQuAD 2.0)
uv run python -m experiments.profile           # what Jev sees in each of the 11 documents
uv run python -m experiments.distillation      # would it work? context before vs after filtering (no new calls)
uv run --group baselines python -m experiments.baseline  # is Jev worth it? vs truncation, BM25, embeddings, reranker
uv run python -m experiments.calibrate_needed  # fit and validate the calibration; held-out keep rules
```

Sources: files (`.md` split by headings, `.py` by code, `.html` converted, anything else as plain text), folders, http(s) URLs (web pages via trafilatura) and `-` for stdin. Keep rule: `needed ≥ 0.3` by default (0.1 cautious, 0.7 cuts hardest), optionally within a token budget.

## For agents: as a skill's script, or as an MCP server

Both modes run the same two operations and return the same Markdown:
- **denoise:** coverage (clear, partial or doubtful), what was cut, the ten most-needed sections left out (best first), then the kept sections.
- **expand:** sections read back in full, by the names the output lists. No Jev call.

**Script mode.** [`skills/denoise/`](skills/denoise/SKILL.md) is an agent skill. Its `scripts/denoise` runs `main.py` from any directory, with this repository's environment, and takes the same arguments. To install it, link the folder into a skills directory, for example:

```bash
ln -s "$PWD/skills/denoise" ~/.claude/skills/denoise          # every project; or a project's .claude/skills/
skills/denoise/scripts/denoise notes.md --task "..." --print agent
```

The wrapper finds this repository through the link. A copied skill folder needs `DENOISE_REPO=/path/to/this/repo` instead.

**MCP mode.** `uv run main.py --mcp`, or `skills/denoise/scripts/denoise --mcp` from anywhere, serves the tools `denoise(sources, task, threshold, max_tokens)` and `expand(sources, sections)` on stdio. It uses the official MCP Python SDK. Code: [`snr/server.py`](snr/server.py). For Claude Code, add this to a project's `.mcp.json` (or use `claude mcp add`):

```json
{
  "mcpServers": {
    "denoise": {
      "command": "/path/to/this/repo/skills/denoise/scripts/denoise",
      "args": ["--mcp"],
      "env": { "TYPESAFE_API_KEY": "${TYPESAFE_API_KEY}" }
    }
  }
}
```

Relative paths in tool calls resolve from the server's working directory, so absolute paths are safest. Both modes send the text to TypeSafe's API.

| Path | What it is |
|---|---|
| `main.py` | the command line (and `--mcp`) |
| `snr/distill.py` | the tool: keep rule, estimates, coverage, cost, context, report, agent output and `expand` |
| `snr/server.py` | the MCP server: tools `denoise` and `expand` |
| `skills/denoise/` | the agent skill: `SKILL.md` and `scripts/denoise`, which runs `main.py` from anywhere |
| `snr/sources.py` | reads files, folders, URLs and stdin into documents |
| `snr/chunks.py` | splits Markdown, Python and plain text into chunks and counts tokens |
| `snr/questions.py` | the Jev questions (the hypothesis) |
| `snr/jev.py` | cached Jev calls (`results/jev_cache/`), the calibrations (`p_needed()`, `signal_share()`) and `snr()` |
| `snr/needed_calibration.json` | calibration points for `needed`, written by `experiments/calibrate_needed.py` |
| `experiments/` | samplers, dataset loaders, E1–E5, the profile, the calibration, and `stats.py` (bootstrap intervals) |
| `tests/` | pytest tests for the tool |
| `data/corpus.toml`, `data/corpus/`, `data/web/` | the 11 pinned documents and 4 pages of the pilot |
| `data/sample.json`, `data/sample/` | the documents and pages drawn from the internet |
| `data/qa/` | QASPER and SQuAD 2.0 dev sets, and the documents and tasks built from them |
| `data/tasks/` | Claude-written gold task sets, one file per pilot document |
| `data/noise.toml` | noise pools for E1 and E3 |
| `results/` | cached answers, CSVs, plots and summaries |
