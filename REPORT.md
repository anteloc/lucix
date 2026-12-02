# Jev as a signal-to-noise meter for agent context

Can Jev (TypeSafe's System One model) tell how much signal a chunk of text carries, so that an agent gets a distilled document instead of the whole thing? This report tests that on samples drawn from the internet, with four kinds of ground truth:

| | Experiment | Documents | Ground truth |
|---|---|---|---|
| E5 | Agent tasks, human labels | 60 NLP papers (QASPER) + 35 Wikipedia articles (SQuAD 2.0); 621 questions, 151 unanswerable | evidence paragraphs marked by the datasets' annotators |
| E2 | Agent tasks, Claude labels | 11 documents in 10 genres; 70 tasks, 12 absent | gold sections written by Claude |
| E3 | Injected noise | 72 documents sampled from the internet, 8 in each of 9 genres (+ a 10-document pilot) | exact: noise added in known amounts |
| E4 | Natural boilerplate | 38 web pages sampled from the internet (+ a 4-page pilot) | two standard content extractors (trafilatura, jusText) |
| E1 | Choosing the questions and calibrating them | Sukarno.md | exact |

Every answer comes from `jev-1.14.0`. The whole study took 10,876 requests and 15.6M input tokens, for **$0.65**. Intervals are 95% bootstraps over documents, so chunks from one document never count as independent evidence.

## Would it work? What an agent's context gains

This section measures the context an agent would receive, before and after Jev filters it. It uses the saved answers from the experiments below, with no new calls. Full tables: [`results/distillation.md`](results/distillation.md); code: [`experiments/distillation.py`](experiments/distillation.py).

**With a task** (keep chunks unless Jev clearly says they're not needed, `needed ≥ 0.3`):

| Documents (gold labels) | context removed | needed text kept | tasks that kept everything they need | needed-text density: median before → median after (median gain per task) | ceiling: context removed if only the needed chunks were kept |
|---|---|---|---|---|---|
| Wikipedia, SQuAD 2.0 (human), 279 tasks | **83%** [80, 85] | **99%** | 99% | 0.08 → 1.00 (**8.6×**) | 92% |
| 10 genres: prompt, skill, README, API, code, RFC, licence, thread… (Claude), 58 tasks | **72%** [61, 81] | **96%** | 84% | 0.08 → 0.59 (**5.2×**) | 90% |
| NLP papers, QASPER (human), 191 tasks | **59%** [54, 63] | **91%** | 86% | 0.11 → 0.29 (**2.3×**) | 86% |

- **The threshold sets the risk.**
  - A cautious threshold (`needed ≥ 0.1`) keeps everything needed for 100% / 100% / 98% of tasks, while still removing 72% / 52% / 32% of the context.
  - A strict one (0.7) removes 89% / 87% / 79%, but drops needed text in 7% / 41% / 31% of tasks.
- **When the document can't help with the task**, the default rule drops 91% (Wikipedia), 100% (10 genres) and 76% (papers) of it.
- **By genre** (Claude gold, 0.3):
  - The tutorial, changelog and Sukarno shrink by 88–95%, with needed-text density up 14–18×.
  - The system prompt, skill and API reference shrink by 54–73% (3–4×).
  - Source code (45%) and the issue thread (44%) shrink least.

**Against the other methods.** For the same amount of context, Jev keeps what the task needs more often than every standard way of picking chunks for a query:
- **Truncation:** reading order, cut at the budget. This is what an agent gets with no tool.
- **Keyword search:** BM25, via `rank-bm25`.
- **Embedding search:** `BAAI/bge-base-en-v1.5`.
- **A cross-encoder reranker:** `BAAI/bge-reranker-base`, the usual second stage of a search pipeline.

Every method sees what Jev sees: document title, section path and chunk. Below, each is given the tokens Jev keeps at `needed ≥ 0.3`. Cells show the share of tasks that kept every labelled chunk. Full tables, with 10%, 25% and 50% budgets, ROC-AUC and 95% intervals: [`results/baseline.md`](results/baseline.md); code: [`experiments/baseline.py`](experiments/baseline.py).

| Documents | truncation | keyword search | embeddings | reranker | Jev |
|---|---|---|---|---|---|
| Wikipedia, SQuAD 2.0 (human), 279 tasks | 25% | 92% | 80% | 94% | **99%** |
| 10 genres (Claude), 58 tasks | 16% | 64% | 76% | 72% | **84%** |
| NLP papers, QASPER (human), 191 tasks | 39% | 55% | 64% | 62% | **86%** |

- **The margin depends on how literal the task is.**
  - Where questions reuse the document's words (SQuAD), the reranker and even keyword search come close: 94% and 92% against 99%.
  - On agent-facing documents, Jev's lead over the best alternative is 8 points at this budget and 9 points at 25% of the document. With 58 tasks the intervals overlap, so that lead is suggestive, not proven.
  - On papers, where the needed evidence is described rather than named, the lead is clear: needed text kept is 0.91 [0.88, 0.94] for Jev against at most 0.68 [0.60, 0.75] for the others.
- **The same order holds at fixed budgets.** At 25% of the document, Jev keeps everything needed in 100% / 88% / 73% of tasks. The best alternative manages 95% / 79% / 50%.
- **Cost and speed.**
  - The local models are free but need a GPU or patience. On this Mac's GPU the reranker scored about 12 task-chunk pairs per second (766 s for 9,399 pairs) and the embeddings took 175 s.
  - Jev costs about $0.002 per 20k-token document and task, and runs on TypeSafe's servers.
- **Caveats.**
  - The embedding model and the reranker read at most 512 tokens per chunk, so the longer sections (up to 1,500 tokens) are cut for them. Smaller chunks would help them but change what is kept.
  - Larger rerankers and an LLM judging relevance were not tested.

**Without a task** (38 random web pages, keep chunks with `value = signal_share × importance` above a threshold; content measured by two extractors):

| Threshold | context removed | boilerplate removed | content kept | content density, before → after |
|---|---|---|---|---|
| `value ≥ 0.1` (cautious) | 15% | 24–26% | 96–97% | 0.57 → 0.66 |
| `value ≥ 0.3` | 35% | 55% | 84–87% | 0.57 → 0.76 |
| `value ≥ 0.5` | 52% | 75–76% | 66–72% | 0.57 → 0.91 |
| `signal_share ≥ 0.3` alone | 4% | 7–8% | 100% | 0.57 → 0.58 |

- **The ceiling is higher.** Filtering whole chunks by either extractor's own judgement removes 47–72% of a page while keeping 90% of its content.
- **Jev gets about half of that at 0.3,** and only with `importance` in the score: the noise question alone removes almost nothing.

**Noise alerts.** Without deleting anything, "any noise-type question above 0.9" flags 98% of chunks carrying 25% injected noise, and 4% of clean chunks. At 0.5 it flags all noisy chunks, but also 33% of clean ones.

**Cost** (measured on the tool's two single-task runs, three questions per chunk):
- Jev reads about 2.4–3.3 tokens per document token. That is **$0.002 for a 20k-token document** and $0.0005 for a 4k-token one.
- Filtering pays for itself whenever the agent's model charges more than **about $0.15–0.17 per million input tokens** to read the context once.
- Agents re-send their context on every turn, so the saving grows with each turn (less where the provider caches prompts).

**What this does not show.** These are context metrics: how much less an agent reads, and whether what it needs is still there. Whether the agent then *answers better* is not measured; that needs an LLM to answer the SQuAD and QASPER questions from the full and the filtered context, scored against the datasets' gold answers. Filtering also cannot *add* information. It raises the density of what is there, 2.3–8.6× with a task. The gain is largest on well-sectioned documents and smallest where the needed information is spread out (papers, code, long threads).

## The tool: cut a context down for a task, with estimates

The `lucix` command applies the task-mode result to any input. Code: [`skills/lucix/scripts/lucix/distill.py`](skills/lucix/scripts/lucix/distill.py) (logic), [`skills/lucix/scripts/lucix/sources.py`](skills/lucix/scripts/lucix/sources.py) (inputs), [`skills/lucix/scripts/lucix/cli.py`](skills/lucix/scripts/lucix/cli.py) (command), [`skills/lucix/scripts/lucix/server.py`](skills/lucix/scripts/lucix/server.py) (MCP server), [`skills/lucix/`](skills/lucix/SKILL.md) (agent skill). Installation and every option: [README.md](README.md).

```bash
lucix denoise Sukarno.md --task "Summarize Sukarno's foreign policy"             # what an agent reads
lucix denoise docs/ https://example.org/page --task "..." --print report --out out/  # estimates; + context.md, report.json
lucix denoise notes.md --task "..." --max-tokens 4000 --print context            # only the context, to pipe on
lucix denoise docs/ --task "..." --threshold 0.7                                 # cut harder
lucix expand docs/guide.md --section "Installation"                              # a left-out section, in full
lucix mcp                                                                        # the same, as an MCP server
```

1. **Input.**
   - Files: Markdown is split by headings, Python by code, `.html` is converted, anything else is plain text.
   - Folders, http(s) URLs and stdin (`-`).
   - Web pages go through trafilatura (main content as Markdown, headings kept). What was read is saved under `out/sources/`.
2. **One Jev request per chunk, one question:** `needed`, the best of E5's three task questions. Asked alone, it gives the same answers as in the experiments: mean difference < 0.01 on 73 chunks, and 72 of 73 keep decisions identical. It also costs less, about 2.0–2.7 Jev tokens per document token.
3. **Keep chunks with `needed` ≥ threshold** (default 0.3), optionally within a token budget, most-needed chunks first.
4. **Output.**
   - By default, what an agent reads: coverage, what was cut, the ten most-needed sections left out (best first), then the context.
   - `context.md` (`--print context`): the kept chunks in reading order. Each document ends with a note naming the sections that were left out.
   - `report.md` / `report.json` (`--print report` / `json`): the numbers below, a what-if table for thresholds 0.1–0.9, and the per-document and per-chunk results.
5. **Read back.** `lucix expand SOURCE --section NAME` prints left-out sections in full, with no Jev call.

**For agents, in two modes with the same output.**
- **Command:** agents run `lucix denoise` and `lucix expand`. [`skills/lucix/`](skills/lucix/SKILL.md) is an agent skill that does so through `scripts/lucix.sh`, which runs the skill's own copy of `lucix` from any directory (the same script as `./lucix.sh` in the repository root).
- **MCP:** `lucix mcp` serves the tools `denoise` and `expand` on stdio, through the official MCP Python SDK.
- The skill's guidance and the server's instructions are the table below.

**How hard to cut, on held-out data.** Each calibration was fitted without the dataset it is tested on ([`results/calibration.md`](results/calibration.md), "Keep rules"). Cells show text removed / tasks that kept every labelled chunk, means over answerable tasks. The last two columns let the agent read back the most-needed sections left out, best first, up to three, only while something is missing. That assumes the agent always notices a gap, so they are upper bounds.

| `needed ≥` | SQuAD 2.0 | 11 documents | QASPER | SQuAD, reading back | 11 documents, reading back | QASPER, reading back |
|---|---|---|---|---|---|---|
| 0.1 | 72% / 100% | 59% / 100% | 32% / 98% | 72% / 100% | 59% / 100% | 32% / 100% |
| 0.3 (default) | 83% / 99% | 76% / 84% | 59% / 86% | 83% / 100% | 75% / 98% | 57% / 96% |
| 0.5 | 86% / 98% | 82% / 78% | 68% / 78% | 86% / 100% | 81% / 97% | 65% / 94% |
| 0.7 | 89% / 93% | 88% / 59% | 78% / 69% | 88% / 100% | 85% / 86% | 72% / 92% |

- **The most-needed left-out sections are the right ones to read back.** After a 0.7 cut, the single best one makes 74–100% of tasks complete, and the best three 86–100%.
- **So cutting hard and reading back on demand beats the default.** It removes more (88 / 85 / 72% against 83 / 76 / 59%) and leaves more tasks complete (100 / 86 / 92% against 99 / 84 / 86%), as long as the agent notices what it is missing. That is how the skill tells agents to cut as much as possible.
- **A target was tested and not adopted.** The rule kept the most-needed chunks until an estimated share of the needed text was kept. It cut no better than a threshold that removes as much, and on papers its estimate was optimistic: a 95% target kept 0.90 of the labelled needed text.

**What it measures and estimates.**
- **Exact:** tokens and chunks before and after, plus Jev's billed tokens and cost. That is $0.0017 for Sukarno (19.9k tokens) and $0.0004 for the httpx quickstart. Filtering pays for itself once the agent's model costs more than $0.12–0.15 per million input tokens per read.
- **Estimated:** needed text kept, needed-text density and SNR, before and after filtering.
  - Jev's raw `needed` is over-confident: about a quarter of the chunks it answers 0.8 are labelled needed.
  - So each answer is first calibrated, by isotonic regression over all 12,035 labelled (task, chunk) pairs of E2 and E5 ([`experiments/calibrate_needed.py`](experiments/calibrate_needed.py)).
- **Coverage**, per document, from its top `needed`:
  - *clear* (≥ 0.9), *partial* (0.7–0.9) or *doubtful* (< 0.7).
  - 87–95% of answerable tasks had a top `needed` ≥ 0.7, against 0–36% of absent ones.
  - Needed text is counted only in clear or partial documents. Otherwise, in a folder of unrelated files, the calibration (fitted on tasks posed against their own document) credits every unrelated chunk with a few percent. On `data/corpus/` plus a docs page, the ungated estimate read 70% of needed text kept; gated, it reads 96%, all of it from the one document that answers the task.

**How far to trust the estimates.** Each dataset was held out in turn, with the calibration fitted on the other two ([`results/calibration.md`](results/calibration.md)). Cells show labelled / estimated / mean absolute error per task, at `needed ≥ 0.3`:

| | QASPER | SQuAD 2.0 | 11 documents |
|---|---|---|---|
| needed text kept | 0.95 / 0.96 / 0.07 | 1.00 / 0.96 / 0.04 | 0.97 / 0.95 / 0.07 |
| density before | 0.13 / 0.14 / 0.08 | 0.08 / 0.08 / 0.03 | 0.10 / 0.08 / 0.04 |
| density after | 0.37 / 0.33 / 0.21 | 0.74 / 0.59 / 0.21 | 0.61 / 0.42 / 0.23 |
| answerable tasks without an estimate (top `needed` < 0.7) | 25 of 191 | 15 of 279 | 3 of 58 |

- **Needed text kept** is the estimate to rely on. Its average is right, and it is off by 0.04–0.07 per task.
- **Density after filtering** comes out low in every dataset, so the report labels it, and the lift, a lower bound.
- **Calibration is not a probability that the task can be answered.** Coverage bands describe Jev's answers. How often a "partial" document really holds the answer depends on how often tasks are answerable, which the tool cannot know.

**Limits.**
- Everything is counted in whole chunks.
- Chunks in a doubtful document are still kept if they pass the threshold. Dropping whole documents was not validated, and it would lose the 5–13% of answerable tasks whose top `needed` is under 0.7.
- The calibration covers `jev-1.14.0` only and English text.
- The tool says how much less the agent reads and how much of what it needs survives. It does not measure whether the agent then answers better (see "What this does not show").
- `uv run pytest` makes no Jev calls. It covers:
  - the keep rule, the budget and the gating;
  - the context, the agent output and `expand`;
  - the sources and the JSON;
  - the command line's argument checks;
  - the skill's wrapper, run from another directory;
  - the MCP server, through an in-process MCP client.

## Bottom line

**With a task, the hypothesis holds on most document types; scientific papers are the exception.**

- **Human-labelled Wikipedia (SQuAD 2.0).**
  - `needed` separates answer chunks from the rest at ROC-AUC 0.99.
  - The keep rule (`needed ≥ 0.3`) finds 99% of answer paragraphs while keeping 17% of tokens.
- **Claude-labelled documents in 10 genres:** AUC 0.96 and 95% recall, and nothing kept for absent tasks.
- **Human-labelled scientific papers (QASPER) fail all three tests.**
  - AUC is 0.90, and recall 0.89, but the rule keeps 41% of each paper.
  - Its precision is half that of a human annotator (0.36 vs 0.73), though its recall is higher (0.89 vs 0.73).
  - Most unanswerable questions still keep something.
  - When many sections discuss the same method, `needed` over-includes them.

**Without a task, Jev ranks noise reliably but doesn't measure it absolutely, and needs a second question for real pages.**

- **Injected noise, 72 documents in 9 genres.**
  - The noisier variant of a chunk scores lower 98–100% of the time in every genre (100% pooled).
  - Per-document ρ averages 0.81 [0.79, 0.83]; no genre goes below 0.74.
  - Absolute signal shares are off by 0.13 on average (target ≤ 0.12, failed twice). The calibration fitted on Sukarno overstates noise in other formats.
- **Natural boilerplate, 38 random web pages.**
  - The noise question alone fails (ρ 0.35 against trafilatura): it judges noise *within* a section, so whole sections that are boilerplate pass.
  - `value = signal_share × importance` does much better (ρ 0.56, AUC 0.83), but misses the pre-registered ρ ≥ 0.7.
  - The ruler is weak too: the two standard extractors agree with each other only at ρ 0.55, and Jev's `value` agrees with jusText at ρ 0.57.
  - On the chunks where both extractors agree, `value` separates boilerplate at AUC 0.95.
- **The noise-type questions** (filler, repetition, off-topic, boilerplate) **detect injected noise almost perfectly across the 82 documents** (AUC ≥ 0.99 at 25% noise, pooled). They say *which* noise is there, not how much.

## Verdicts

Thresholds were fixed before each run; "post hoc" marks analyses added afterwards.

| | Theory | Pass if | Result | Verdict |
|---|---|---|---|---|
| **E5** | **Human-labelled tasks** | | | |
| T11 | `needed` separates gold chunks, SQuAD / QASPER | ROC-AUC ≥ 0.9 | 0.992 / 0.898 | Held / **Failed** |
| T12 | Keep rule `needed ≥ 0.3`, SQuAD / QASPER | recall ≥ 0.9 and kept ≤ 2× gold tokens | 0.99, 1.0× / 0.89, 3.1× | Held / **Failed** |
| T13 | QASPER unanswerable: nothing kept | ≥ 50% of questions | 27% | **Failed** |
| **E2** | **Claude-labelled tasks, 11 documents** | | | |
| T4a′ | `needed` separates gold sections | AUC ≥ 0.9 pooled, ≥ 0.8 per document | 0.962; worst 0.87 | Held |
| T4b′ | Keep rule `needed ≥ 0.3` | recall ≥ 0.9, kept ≤ 2× gold | 0.95, 1.6× | Held |
| T4c | Absent tasks keep nothing | ≥ 80% | 12 of 12 | Held |
| **E3** | **Injected noise** | | | |
| T6 / T6s | `signal_share` ranks noise, pilot / 72-document sample | ρ ≥ 0.7 pooled and per document (pilot) or per genre (sample); pairwise ≥ 0.9 | 0.83 / 0.78 pooled; worst 0.75 / 0.74; pairwise 1.00 / 1.00 | Held / Held |
| T7 / T7s | Calibration transfers, pilot / sample | mean abs. error ≤ 0.12 | 0.124 / 0.126 | **Failed** / **Failed** |
| T8 / T8s | Noise Nouls detect their noise type, pilot / sample | AUC ≥ 0.8 at 25% noise | 1.00 / ≥ 0.99 | Held / Held |
| **E4** | **Natural boilerplate (reference: trafilatura)** | | | |
| T9 / T9s | `signal_share` agrees, pilot / sample | ρ ≥ 0.7 | 0.50 / 0.35 | **Failed** / **Failed** |
| T10 / T10s | `signal_share` finds mostly-boilerplate chunks | AUC ≥ 0.8 | 0.84 / 0.71 | Held / **Failed** |
| T14 | `value = signal_share × importance` on fresh pages | ρ ≥ 0.7, AUC ≥ 0.8, beats `signal_share` | ρ 0.56, AUC 0.83, beats it | **Failed** (on ρ) |
| **E1** | **Sukarno** | | | |
| T1 / T1′ | Pre-registered composite / replacement `noise_share` tracks injected noise | ρ ≥ 0.7 | 0.53 / 0.94 (post hoc) | **Failed** / Held |
| T2, T3 | Noise Nouls detect; decomposed beats holistic | AUC ≥ 0.8; higher ρ | 1.00; mixed | Held; mixed |
| T4a, T4b, T5 | Sukarno-only task tests | — | AUC 0.99; recall 0.83 at 0.5; task SNR ρ 0.28 | Held; **Failed**; **Failed** |
| P1–P3 | Natural-noise expectations (badge table, pasted log, signature markup score lowest) | all three | all three | Held |

## What to ask Jev

These are the questions in [`skills/lucix/scripts/lucix/questions.py`](skills/lucix/scripts/lucix/questions.py); the formulas in [`skills/lucix/scripts/lucix/jev.py`](skills/lucix/scripts/lucix/jev.py) are plain code.

**With a task** (the reliable mode), one request per chunk, task in a structured `instructions` object:

| Question | Type | Use | Evidence |
|---|---|---|---|
| `needed`: does `chunk` state information an agent needs for this task | Noul | **keep or drop**, keep at ≥ 0.3; raise the threshold on dense technical documents | AUC 0.99 (SQuAD), 0.96 (10 genres), 0.90 (papers) |
| `on_subject` | Noul | interchangeable with `needed`; ask one | within ±0.01 AUC everywhere |
| `relevant_share`: how much of `chunk` is relevant | Score | **trim** long kept chunks; never use it as the keep rule | a one-sentence answer reads as "a sentence or two": 14% recall on SQuAD at ≥ 0.3 |

**Without a task**, one request per chunk:

| Question | Type | Use | Evidence |
|---|---|---|---|
| `noise_share`: how much of `chunk` tells the reader nothing about `section` | Score | **rank chunks by noise inside them**; treat the calibrated share as approximate (±0.13) | pairwise ordering 98–100% per genre, 82 documents |
| `importance` (or the holistic `usefulness`) | Score | **is the chunk worth including at all**: catches sections that are boilerplate as a whole | `value` AUC 0.95 where the extractors agree |
| `has_filler`, `has_repetition`, `has_off_topic`, `has_boilerplate` | Noul | **diagnostics**: which noise to remove | AUC ≥ 0.99 at 25% noise, all genres |

Rank by `value = signal_share × importance` (the `value` column of `lucix profile`).

## How the samples were drawn

All sampling is by rule, in code, and every file is pinned and saved. The documents are 362k tokens in all (1.5k–18k each, median 4k), and the pages 396k tokens.
- [`experiments/sample_docs.py`](experiments/sample_docs.py) draws the documents and pages, and [`data/sample.json`](data/sample.json) lists what it drew, with blob SHAs, revision IDs and fetch dates.
- [`experiments/qa_datasets.py`](experiments/qa_datasets.py) builds the QA documents and tasks.

| Genre (8 each) | Rule |
|---|---|
| agent instructions | root `AGENTS.md` (4) and `CLAUDE.md` (4) files from GitHub code search, one per repository |
| README, changelog, docs page, Python source file, issue thread | the 15 most-starred repositories in each of 8 languages, taken round-robin; the first that have each artefact. Issue threads have 30–150 comments, with authors anonymized. |
| encyclopedia | random Wikipedia articles with ≥ 30 kB of wikitext and ≥ 1,500 tokens of prose |
| RFC | random RFC numbers 6000–9700, ≥ 3,000 tokens |
| licence | the 8 most common long open-source licences (SPDX texts) |
| web pages (E4) | Hacker News front-page links that are articles (≥ 300 words of main text), 30; random long Wikipedia pages, 8 |
| QASPER (E5) | 60 random dev papers; questions whose annotators agree on answerability, with text evidence |
| SQuAD 2.0 (E5) | all 35 dev articles; 8 answerable and 4 unanswerable questions each, at random |

The GitHub frame is "most popular", so it over-represents a few large projects and some popular link-list repositories.

## E5: agent tasks with human labels

Details: [`results/e5_qa.md`](results/e5_qa.md). Tasks, with gold chunks and each annotator's chunks: `data/qa/<dataset>/tasks.json`.

| Dataset | ROC-AUC `needed` (per document) | recall at ≥ 0.3 | tokens kept | kept ÷ gold | unanswerable: nothing kept |
|---|---|---|---|---|---|
| SQuAD 2.0 (Wikipedia) | 0.991 [0.981, 0.995] | 0.99 [0.97, 1.00] | 17% [15, 20] | 1.4× [1.2, 1.7] | 42% |
| QASPER (NLP papers) | 0.91 [0.89, 0.93] | 0.91 [0.88, 0.94] | 41% [37, 46] | 3.9× [3.3, 5.0] | 27% |

- **SQuAD articles are a series of distinct paragraphs.** The answer's paragraph stands out.
- **QASPER papers keep circling the same method, data and results.**
  - **The comparison with humans is post hoc.** Two annotators of the same question pick overlapping evidence: one recovers 0.73 of the other's chunks, at precision 0.73.
  - Jev recovers more (0.89) at half the precision (0.36): it is recall-heavy on papers.
  - Raising the threshold to 0.7 gives 0.74 recall at 0.51 precision, still below a human.
- **Unanswerable questions are near-misses in both datasets.**
  - QASPER's were written from the abstract, and SQuAD's adversarially, against one paragraph.
  - Jev keeps something for most of them, but keeps about half as many tokens as for answerable ones (8.6% vs 17% on SQuAD, 24% vs 41% on QASPER).
  - SQuAD's are unanswerable only from their paragraph, not necessarily from the whole article, so that row is not a clean false-positive rate.

## E2: Claude-labelled tasks on 11 documents

These are the 11 documents of [`data/corpus.toml`](data/corpus.toml): system prompt, agent skill, tutorial, API reference, README, changelog, RFC, source code, licence, issue thread, and Sukarno. Gold sets are in [`data/tasks/`](data/tasks/); details are in [`results/e2_tasks.md`](results/e2_tasks.md).

- **Pooled:** AUC 0.962, recall 0.95 at 24% of tokens (1.6× the gold, median), and 12 of 12 absent tasks keep nothing.
- **Weakest:** the issue thread (AUC 0.87; repeated fixes, 6.5× gold) and source code (keeps 55% of the file).
- **Easiest:** well-sectioned prose such as the tutorial and changelog, at about 1.0× gold.

## E3: injected noise on 72 sampled documents

Same method as E1: filler, repeated lines, off-topic facts and web/licence boilerplate inserted at 25/50/75% of tokens.
- **Chunks:** 4 base chunks per document, picked by rule; 284 chunks and 3,596 variants.
- **Calibration:** frozen from Sukarno, so everything here is out of sample.

Details: [`results/e3_corpus_noise.md`](results/e3_corpus_noise.md); plot: [`results/e3_corpus_noise.png`](results/e3_corpus_noise.png).

| Genre (8 docs) | ρ `signal_share` | ρ `usefulness` | pairwise | abs. error | clean chunks read as |
|---|---|---|---|---|---|
| agent instructions | 0.86 [0.79, 0.89] | 0.81 [0.76, 0.84] | 1.00 | 0.09 [0.07, 0.10] | 0.98 |
| issue thread | 0.85 [0.82, 0.88] | 0.69 [0.60, 0.77] | 1.00 | 0.13 [0.10, 0.15] | 0.88 |
| README | 0.77 [0.74, 0.79] | 0.62 [0.55, 0.69] | 0.99 | 0.15 [0.14, 0.16] | 0.87 |
| changelog | 0.75 [0.68, 0.83] | 0.72 [0.65, 0.79] | 1.00 | 0.13 [0.09, 0.16] | 0.99 |
| docs page | 0.83 [0.78, 0.87] | 0.77 [0.71, 0.82] | 1.00 | 0.11 [0.10, 0.12] | 0.97 |
| Python source | 0.90 [0.87, 0.92] | 0.77 [0.71, 0.82] | 1.00 | 0.11 [0.10, 0.13] | 0.95 |
| encyclopedia | 0.75 [0.73, 0.77] | 0.60 [0.54, 0.63] | 1.00 | 0.12 [0.11, 0.13] | 0.95 |
| RFC | 0.83 [0.77, 0.86] | 0.67 [0.63, 0.72] | 0.98 | 0.18 [0.17, 0.19] | 0.80 |
| licence | 0.74 [0.68, 0.82] | 0.65 [0.58, 0.75] | 0.99 | 0.13 [0.12, 0.14] | 0.90 |
| **all 72** | **0.81 [0.79, 0.83]** | 0.70 [0.68, 0.73] | **1.00** | **0.13 [0.12, 0.13]** | 0.92 |

- **Ranking holds in every genre.** Within a chunk, more injected noise means a lower score 98–100% of the time.
- **The scale is not.**
  - At 25% noise, `noise_share` reads about 0.70 on these documents against 0.56 on Sukarno, so the frozen calibration overstates noise.
  - It is worst on RFCs, whose "clean" chunks already hold page headers and footers (read as 0.80 signal); that is truth error as much as Jev error.
  - Repetition is the subtlest type (ρ 0.84 against ≥ 0.91 for the others).
- **The holistic `usefulness` is consistently weaker on injected noise** (0.70).

## E4: natural boilerplate on 38 sampled web pages

Each page was converted whole to Markdown (navigation, sidebars, footers and all), chunked, and scored. The pre-registered reference is trafilatura; jusText was added post hoc to measure the reference itself. Details: [`results/e4_web_noise.md`](results/e4_web_noise.md).

| On the 38 sampled pages (1,003 chunks) | ρ with trafilatura | AUC, mostly-boilerplate chunks |
|---|---|---|
| `signal_share` | 0.35 | 0.71 |
| `value = signal_share × importance` | 0.56 | 0.83 |
| `usefulness` | 0.56 | 0.83 |

| Post hoc, all 42 pages (1,173 chunks) | ρ | AUC |
|---|---|---|
| trafilatura vs jusText (the two references) | 0.55 | 0.76 |
| `value` vs jusText | 0.57 | 0.88 |
| `value`, on the 718 chunks where both extractors agree | 0.66 | 0.95 |
| `signal_share`, same 718 chunks | 0.37 | 0.82 |

- **Jev's `value` agrees with each extractor about as well as the extractors agree with each other.** The pre-registered ρ ≥ 0.7 was above the ruler's own reliability.
- **Spot-checks of the largest disagreements mostly show reference errors.**
  - trafilatura dropped Champions League match tables (four of the eight random Wikipedia pages are table-heavy sports or statistics pages).
  - It also dropped most of an Ars Technica article and a whole section of a Guardian article.
- **The real Jev weakness is the noise question on its own.**
  - It accepts any section that is coherent with itself, like the navigation boxes under "External links" on Wikipedia.
  - `importance` or `usefulness` is needed alongside it.
- **By source:** `value` reaches ρ 0.65 on the Hacker News articles and 0.50 on the Wikipedia pages.

## E1 and the profile (Sukarno and the 11 documents)

**E1 chose the questions.** A pre-registered average of six answers failed (ρ 0.53): the presence Nouls saturate, and `density` is fooled by off-topic facts. The single `noise_share` Score worked: ρ 0.94, 100% ordering, calibrated to 0.084 error on held-out Sukarno chunks. Details: [`results/e1_noise.md`](results/e1_noise.md).

**The profile of the 11 documents** ([`results/profile_corpus.md`](results/profile_corpus.md)) met all three expectations stated in advance:
- the pandas README's badge table, a pasted 6k-token `pip` log in an issue thread, and an API reference's HTML signature markup each score lowest in their document;
- estimated signal ranges from 0.98 (changelog) to 0.81 (issue thread).

## Caveats

- **Human labels cover two genres only** (papers, Wikipedia). For READMEs, prompts, code, changelogs, RFCs, licences and threads, task results rest on Claude-written labels (E2) for one document each.
- **The references are imperfect.**
  - QASPER annotators agree at 0.73.
  - SQuAD's unanswerables are paragraph-relative.
  - The two web extractors agree at ρ 0.55.
  - E3's "clean" chunks may already hold some noise.
- **The frames are popularity-based** (most-starred repositories, the Hacker News front page) and all English, with one model version (`jev-1.14.0`, pinned in `skills/lucix/scripts/lucix/jev.py`).
- **The `value` composite and the human-agreement comparisons were chosen or added after seeing data.** E4's sample was the first fresh test of `value`, and it missed one of its two bars.

## Next steps (suggested)

1. On dense technical documents, add a second request that asks `needed` with neighbouring chunks in the state, or raise the keep threshold. Measure both on QASPER.
2. Calibrate `noise_share` per format (prose, line-structured text, code), or publish ranks rather than shares.
3. Get human task labels for agent-facing genres (READMEs, prompts, code); the current ones are Claude's.

## Reproduce

```bash
uv sync
uv run python -m experiments.sample_docs      # re-draw the internet sample (draws new pages; the saved one is in data/)
uv run python -m experiments.corpus           # re-download the 11 pinned documents
uv run python -m experiments.noise_injection  # E1
uv run python -m experiments.task_relevance   # E2
uv run python -m experiments.corpus_noise     # E3
uv run python -m experiments.web_noise        # E4
uv run python -m experiments.qa_relevance     # E5 (QASPER and SQuAD dev sets in data/qa/)
uv run python -m experiments.profile          # profile of the 11 documents
uv run python -m experiments.distillation     # context before vs after filtering, from the saved answers
uv run --group baselines python -m experiments.baseline  # Jev against truncation, BM25, embeddings, a reranker
uv run python -m experiments.calibrate_needed # fit and validate the calibration; keep rules on held-out data
uv run pytest                                 # the tool, CLI, skill wrapper and MCP server; no Jev calls
```

Every Jev answer the experiments use is cached in `results/jev_cache/` (SQLite, via `diskcache`; set in `experiments/__init__.py`). Prefix any command with `LUCIX_REPLAY=1` to forbid live calls: all numbers above reproduce without an API key. Every experiment was checked this way twice, byte for byte.

**Files.**

| Path | What it is |
|---|---|
| `skills/lucix/scripts/lucix/cli.py` | the `lucix` command: `denoise`, `expand`, `profile`, `mcp` |
| `skills/lucix/scripts/lucix/distill.py` | keep rule, estimates, coverage, cost, context, report, agent output and `expand` |
| `skills/lucix/scripts/lucix/server.py` | the MCP server: tools `denoise` and `expand` |
| `skills/lucix/` | the agent skill: `SKILL.md`, and `scripts/` with the `lucix` package above and `lucix.sh`, which runs it from anywhere (the repository's `lucix.sh` and `install.sh` run and install it) |
| `skills/lucix/scripts/lucix/sources.py` | reads files, folders, URLs and stdin into documents |
| `skills/lucix/scripts/lucix/chunks.py` | splits Markdown, Python and plain text into chunks and counts tokens |
| `skills/lucix/scripts/lucix/questions.py` | the Jev questions (the hypothesis) |
| `skills/lucix/scripts/lucix/jev.py` | cached Jev calls (`LUCIX_CACHE`), the calibrations (`p_needed()`, `signal_share()`) and `snr()` |
| `skills/lucix/scripts/lucix/needed_calibration.json` | calibration points for `needed`, written by `experiments/calibrate_needed.py` |
| `experiments/` | samplers, dataset loaders, E1–E5, the profile, the calibration, the baselines, and `stats.py` (bootstrap intervals); they use `results/jev_cache/` |
| `tests/` | pytest tests for lucix |
| `data/corpus.toml`, `data/corpus/`, `data/web/` | the 11 pinned documents and 4 pages of the pilot |
| `data/sample.json`, `data/sample/` | the documents and pages drawn from the internet |
| `data/qa/` | QASPER and SQuAD 2.0 dev sets, and the documents and tasks built from them |
| `data/tasks/` | Claude-written gold task sets, one file per pilot document |
| `data/noise.toml` | noise pools for E1 and E3 |
| `results/` | cached answers, CSVs, plots and summaries |
