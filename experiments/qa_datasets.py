"""Human-labelled agent tasks for E5, built from two public QA datasets (downloaded once into data/qa/).

- QASPER dev v0.3 (Dasigi et al., 2021; CC BY 4.0): questions about NLP papers, written by people who had
  read only the title and abstract; NLP experts answered them from the full paper and marked the evidence
  paragraphs, or marked the question unanswerable.
  https://qasper-dataset.s3.us-west-2.amazonaws.com/qasper-train-dev-v0.3.tgz
- SQuAD 2.0 dev (Rajpurkar et al., 2018; CC BY-SA 4.0): crowd-written questions about Wikipedia articles;
  unanswerable questions were written adversarially to look answerable from one paragraph.
  https://rajpurkar.github.io/SQuAD-explorer/dataset/dev-v2.0.json

`load(dataset)` writes each sampled paper or article as a document (data/qa/<dataset>/docs/) and returns
[(doc, tasks)], tasks in the format of data/tasks/*.toml: gold = the chunks that hold annotated evidence,
[] for unanswerable questions. Every task is also saved to data/qa/<dataset>/tasks.json for review.

Rules, fixed before any results:
- QASPER: 60 random papers. A question is used when its annotators agree on answerability. Answerable:
  gold = every chunk containing an annotator's evidence paragraph; skipped when the evidence is only a
  figure or table, or a paragraph can't be located. All annotators said unanswerable: an absent task.
- SQuAD: all 35 articles, 8 answerable + 4 unanswerable questions each, at random. Gold = the chunk holding
  the question's paragraph (skipped if the paragraph straddles two chunks).
"""

import json
import random
import re
from pathlib import Path

from lucix.chunks import load_chunks

ROOT = Path(__file__).parent.parent
QA = ROOT / "data" / "qa"
PAPERS = 60
SQUAD_ANSWERABLE, SQUAD_UNANSWERABLE = 8, 4


def _norm(text: str) -> str:
    return " ".join(text.split())


def _in_chunk(paragraph: str, chunk_text: str) -> bool:
    """The whole paragraph sits in this chunk (start and end found, whitespace-insensitive)."""
    p, c = _norm(paragraph), _norm(chunk_text)
    return p[:150] in c and p[-150:] in c


def _gold(paragraphs: list[str], chunks) -> list[str] | None:
    """Chunk ids holding all the paragraphs, or None if any paragraph can't be placed in one chunk."""
    ids = []
    for paragraph in paragraphs:
        hits = [c.id for c in chunks if _in_chunk(paragraph, c.text)]
        if not hits:
            return None
        ids += [h for h in hits if h not in ids]
    return ids


def _qasper() -> list[tuple[dict, list[dict]]]:
    papers = json.loads((QA / "qasper" / "qasper-dev-v0.3.json").read_text())
    out = []
    for paper_id in random.Random("qasper").sample(sorted(papers), PAPERS):
        paper = papers[paper_id]
        lines = [f"# {paper['title']}", "", "## Abstract", "", paper["abstract"]]
        for section in paper["full_text"]:
            parts = (section["section_name"] or "Untitled").split(" ::: ")
            lines += ["", "#" * min(1 + len(parts), 4) + " " + parts[-1].strip(), ""]
            lines += ["\n\n".join(p for p in section["paragraphs"] if p.strip())]
        path = QA / "qasper" / "docs" / f"{paper_id}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(lines) + "\n")
        doc = {"id": f"qasper_{paper_id}", "title": paper["title"], "genre": "scientific paper", "path": str(path.relative_to(ROOT))}
        _, chunks = load_chunks(path, paper["title"])

        tasks = []
        for i, qa in enumerate(paper["qas"]):
            answers = [a["answer"] for a in qa["answers"]]
            if len({a["unanswerable"] for a in answers}) > 1:
                continue  # annotators disagree on answerability
            if answers[0]["unanswerable"]:
                tasks.append({"id": f"q{i}", "text": qa["question"], "gold": []})
                continue
            evidence = list(dict.fromkeys(e for a in answers for e in a["evidence"] if not e.startswith("FLOAT SELECTED")))
            gold = _gold(evidence, chunks) if evidence else None
            if gold:
                # Each annotator's own evidence chunks, kept to measure how much annotators agree (E5).
                own = [_gold(texts, chunks) for a in answers
                       if (texts := [e for e in a["evidence"] if not e.startswith("FLOAT SELECTED")])]
                tasks.append({"id": f"q{i}", "text": qa["question"], "gold": gold, "annotators": [o for o in own if o]})
        if tasks:
            out.append((doc, tasks))
    return out


def _squad() -> list[tuple[dict, list[dict]]]:
    articles = json.loads((QA / "squad" / "dev-v2.0.json").read_text())["data"]
    out = []
    for article in articles:
        title = article["title"].replace("_", " ")
        paragraphs = [p["context"] for p in article["paragraphs"]]
        path = QA / "squad" / "docs" / f"{re.sub(r'[^A-Za-z0-9]+', '_', title)}.txt"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"{title}\n\n" + "\n\n".join(paragraphs) + "\n")
        doc = {"id": f"squad_{path.stem}", "title": title, "genre": "encyclopedia article (SQuAD)", "path": str(path.relative_to(ROOT))}
        _, chunks = load_chunks(path, title)

        rng = random.Random(f"squad|{title}")
        qas = [(p["context"], qa) for p in article["paragraphs"] for qa in p["qas"]]
        answerable = rng.sample([x for x in qas if not x[1]["is_impossible"]], SQUAD_ANSWERABLE)
        unanswerable = rng.sample([x for x in qas if x[1]["is_impossible"]], SQUAD_UNANSWERABLE)
        tasks = [{"id": f"u{i}", "text": qa["question"], "gold": []} for i, (_, qa) in enumerate(unanswerable)]
        for i, (context, qa) in enumerate(answerable):
            gold = _gold([context], chunks)
            if gold:
                tasks.append({"id": f"a{i}", "text": qa["question"], "gold": gold})
        out.append((doc, tasks))
    return out


def load(dataset: str) -> list[tuple[dict, list[dict]]]:
    docs = {"qasper": _qasper, "squad": _squad}[dataset]()
    (QA / dataset / "tasks.json").write_text(json.dumps({d["id"]: t for d, t in docs}, indent=1, ensure_ascii=False))
    return docs
