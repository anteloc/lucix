# lucix

lucix cuts long documents down to the parts a task needs, before you give them to an AI model. You give it a file, a folder or a web page, and say what you're trying to do. It keeps the sections that matter, tells you how sure it is that nothing needed was lost, and lets you read back anything it left out.

It works by asking [Jev](https://docs.typesafe.ai), TypeSafe's judgement model, one question about each section: does it state information the task needs? In tests on Wikipedia articles, research papers and software docs, it removed 59–83% of the text and kept 91–99% of what each task needed. The evidence is in [REPORT.md](REPORT.md).

## Install

You need Python 3.13 or newer and a TypeSafe API key ([get one here](https://console.typesafe.ai/keys)).

With [uv](https://docs.astral.sh/uv/) (recommended):

```bash
uv tool install git+https://github.com/anteloc/lucix
```

This installs lucix in its own environment and puts the `lucix` command on your PATH. Other ways:

```bash
pipx install git+https://github.com/anteloc/lucix             # with pipx
pip install git+https://github.com/anteloc/lucix              # into the active Python environment
uvx --from git+https://github.com/anteloc/lucix lucix --help  # try it without installing
```

Then give lucix your API key and check that it runs:

```bash
export TYPESAFE_API_KEY=your-key    # add this line to your shell profile to keep it
lucix --version
```

To upgrade, run `uv tool upgrade lucix` (or `pipx upgrade lucix`). To remove it, run `uv tool uninstall lucix`.

## Quick start

```bash
lucix denoise https://en.wikipedia.org/wiki/Espresso --task "How is espresso brewed?"
```

```text
Task: How is espresso brewed?
Coverage: clear (top needed 0.98): a chunk clearly states what the task needs.
Kept 8 of 23 sections, 4,464 of 7,779 tokens (43% removed), by needed ≥ 0.3. Needed text kept: about 95% (estimate).

Most-needed sections left out, best first (read any of them in full with expand):
- `References (part 1)` in https://en.wikipedia.org/wiki/Espresso (needed 0.26, 479 tokens)
- `Espresso-based drinks` in https://en.wikipedia.org/wiki/Espresso (needed 0.24, 581 tokens)
- `References (part 4)` in https://en.wikipedia.org/wiki/Espresso (needed 0.24, 452 tokens)
…

---

# Espresso

Source: https://en.wikipedia.org/wiki/Espresso

## Espresso

**Espresso** … is a concentrated form of coffee produced by forcing hot water under high pressure through finely ground coffee beans. …
```

The output starts with a short summary. After the `---` come the kept sections, in their original order, ready to paste into a prompt. If something you need is missing, read a left-out section back in full:

```bash
lucix expand https://en.wikipedia.org/wiki/Espresso --section "Espresso-based drinks"
```

## Reading the output

**Coverage** says whether the sources seem to hold what the task needs:

| Coverage | Meaning | What to do |
|---|---|---|
| clear | a section clearly states what the task needs | use the kept text |
| partial | some sections look needed, none clearly | use it, and read back the listed sections if something is missing |
| doubtful | no section looks clearly needed | the sources probably don't answer the task: look elsewhere |

The rest of the summary:
- **Kept / removed:** how much text was cut, in tokens. Token counts are close to, but not exactly, any given model's count.
- **Needed text kept:** an estimate of how much of what the task needs survived the cut. In tests it was usually within 4–7 points of the true share.
- **Most-needed sections left out:** the ones to read back first if something is missing.

Each document in the kept text ends with a note naming every section that was left out.

## Commands

| Command | What it does |
|---|---|
| `lucix denoise SOURCE... --task TASK` | keeps only the sections the task needs |
| `lucix expand SOURCE... --section NAME` | prints sections in full, for example ones `denoise` left out |
| `lucix profile SOURCE...` | without a task: rates each section's signal, importance and noise |
| `lucix mcp` | serves `denoise` and `expand` to AI agents over MCP |

A **SOURCE** is one of these:
- **A file.** Markdown is split by headings, Python by functions and classes, other text into parts of about 500 tokens.
- **A folder.** lucix reads its `.md`, `.markdown`, `.txt`, `.rst`, `.py`, `.html` and `.htm` files and skips hidden ones.
- **A web page** (`http://` or `https://`), reduced to its main content.
- **`-`**, for standard input, read as Markdown.

`lucix COMMAND --help` lists every option. The options of `denoise`:

| Option | Meaning |
|---|---|
| `--task TASK` | required: what you're trying to do, in one sentence |
| `--threshold N` | how strict to be: keep sections whose `needed` score is at least N. 0.1 is cautious, 0.3 the default, 0.7 cuts hardest |
| `--max-tokens N` | keep at most N tokens, most-needed sections first |
| `--print FORMAT` | `agent` (default): the summary and the kept text; `report`: estimates and metrics; `context`: only the kept text; `json`: everything but the text |
| `--out DIR` | also save `context.md`, `report.md`, `report.json` and copies of the web pages read |
| `--agent-price USD` | your model's price per million input tokens; the report then shows the money saved each time the text is read |

lucix exits with 0 on success, 1 on bad input (a missing file, a failed download, an unknown section) and 2 on bad usage.

## Examples

**Cut a document down for a task:**

```bash
lucix denoise README.md --task "How do I configure the database connection?"
```

**A whole folder of docs:**

```bash
lucix denoise docs/ --task "How do I authenticate API requests?"
```

**A web page:**

```bash
lucix denoise https://en.wikipedia.org/wiki/Espresso --task "How is espresso brewed?"
```

**Several sources at once.** The summary names any document nothing was kept from:

```bash
lucix denoise docs/ CHANGELOG.md https://example.com/guide --task "What changed in authentication in version 2?"
```

**Text from another command**, through standard input:

```bash
git log -n 200 | lucix denoise - --task "When was retry support added?"
```

**Cut harder, or more carefully:**

```bash
lucix denoise docs/ --task "How do I authenticate API requests?" --threshold 0.7   # cut hardest
lucix denoise docs/ --task "How do I authenticate API requests?" --threshold 0.1   # keep anything that might be needed
```

At 0.7, something needed is dropped more often. Read it back with `lucix expand`.

**Fit a token budget:**

```bash
lucix denoise docs/ --task "How do I authenticate API requests?" --max-tokens 4000
```

**Save only the kept text:**

```bash
lucix denoise docs/ --task "How do I authenticate API requests?" --print context > context.md
```

**See the estimates**, the cost, what each threshold would keep, and the scores behind the cut:

```bash
lucix denoise docs/ --task "How do I authenticate API requests?" --print report
```

**See what it saves**, for a model that costs $3 per million input tokens:

```bash
lucix denoise docs/ --task "How do I authenticate API requests?" --print report --agent-price 3
```

**Keep every output.** This writes `out/context.md`, `out/report.md`, `out/report.json` and `out/sources/`, and still prints the summary:

```bash
lucix denoise docs/ https://example.com/guide --task "How do I authenticate API requests?" --out out/
```

**Use the numbers in a script:**

```bash
lucix denoise docs/ --task "How do I authenticate API requests?" --print json \
  | jq '.estimates | {coverage, tokens_removed, needed_kept}'
```

**Read back what was left out.** Use the names `denoise` lists. A full path such as `"History > Early history"` also works, and an unknown name prints the names there are:

```bash
lucix expand https://en.wikipedia.org/wiki/Espresso --section "Machines"
lucix expand docs/guide.md -s "Installation" -s "Configuration"
```

**Look at a document without a task.** For each section this shows its share of signal, its importance and any noise found (filler, repetition, off-topic text, boilerplate):

```bash
lucix profile README.md
```

## Cost and privacy

- **Cost:** Jev charges per input token. A 20,000-token document costs about $0.002; the Espresso example cost $0.0007.
- **Cache:** answers are cached, so running the same command again costs nothing.
- **Privacy:** `denoise` and `profile` send the text to TypeSafe's API, so don't use them on text you may not share. `expand` makes no Jev call.

## Configuration

| Environment variable | Meaning |
|---|---|
| `TYPESAFE_API_KEY` | your TypeSafe API key, needed by `denoise` and `profile` |
| `LUCIX_CACHE` | where answers are cached. Default: your user cache folder, such as `~/Library/Caches/lucix` on macOS or `~/.cache/lucix` on Linux |
| `LUCIX_REPLAY=1` | never call Jev: fail instead when an answer isn't cached |

## Development

```bash
git clone https://github.com/anteloc/lucix && cd lucix
uv sync
uv run lucix --help
uv run pytest
```

The research behind lucix is in [REPORT.md](REPORT.md), with the experiments, the data and how to reproduce every number.
