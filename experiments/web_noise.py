"""Experiment E4: natural boilerplate. Does `signal_share` agree with a standard extractor on real pages?

Each page is converted whole to Markdown (navigation, sidebars, footers and all) with `markdownify`, chunked
like any document, and scored with the frozen `signal_share`. The reference is `trafilatura`, a widely used
main-content extractor: a chunk's reference share is the share of its tokens trafilatura keeps (by word
3-gram overlap). trafilatura is a heuristic too, so this measures agreement with it, not absolute truth.

- pilot:  the 4 pages of data/corpus.toml. Theories fixed before that run:
  T9   Spearman ρ between `signal_share` and the reference share ≥ 0.7, pooled over chunks.
  T10  `signal_share` finds the mostly-boilerplate chunks (reference share < 0.5) with ROC-AUC ≥ 0.8.
- sample: 38 pages drawn from the internet (30 Hacker News front-page articles, 8 random Wikipedia pages;
  data/sample.json). Theories fixed before this run:
  T9s, T10s  the same two tests on the sample.
  T14  the pilot's post-hoc idea, now on fresh pages: `value = signal_share × importance` (`lucix profile`'s ranking)
       reaches ρ ≥ 0.7 and AUC ≥ 0.8 pooled, and a higher ρ than `signal_share` alone.
  Per-page ρ is also reported as a mean over pages with a 95% bootstrap interval.

Added after the sample run, so post hoc and not a verdict: spot-checks showed trafilatura dropping real
content (match tables, most of an Ars Technica article), so the ruler itself is measured. A second,
independent extractor, jusText (paragraph-level boilerplate classifier), scores every chunk the same way.
The report gives the two extractors' agreement with each other, Jev's agreement with each, and Jev on the
chunks where both extractors agree (both < 0.3 or both > 0.7), the cleanest labels available.

Run from the repo root:   uv run python -m experiments.web_noise
Writes <page>.md (whole page) and <page>.main.md (trafilatura's content) next to each saved HTML file,
and results/e4_web_noise.csv, results/e4_web_noise.md.
"""

import re
from pathlib import Path

import justext
import pandas as pd
import trafilatura
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score

from experiments import corpus
from experiments.stats import fmt
from lucix import jev
from lucix.chunks import count_tokens, load_chunks
from lucix.questions import INTRINSIC
from lucix.sources import whole_page

ROOT = Path(__file__).parent.parent
RESULTS = ROOT / "results"
HIGHER_IS_SIGNAL = {"signal_share", "usefulness", "importance", "value"}


def words(text: str) -> str:
    """Comparable form: link targets and markup dropped, lowercase words joined by spaces."""
    text = re.sub(r"\]\([^)]*\)", "]", text)
    return " ".join(re.findall(r"[a-z0-9]+", text.lower()))


def trigrams(w: str) -> set[tuple[str, ...]]:
    tokens = w.split()
    return set(zip(tokens, tokens[1:], tokens[2:]))


def reference_share(chunk_text: str, main_trigrams: set, main_lines: set[str]) -> float:
    """Share of the chunk's tokens that trafilatura kept. A line of 3+ words counts by the share of its
    word 3-grams found in the main text (robust to citation markers and link syntax); a shorter line
    (menu item, heading) counts only when it is a whole line of the main text."""
    signal = total = 0.0
    for line in chunk_text.splitlines():
        w = words(line)
        if not w:
            continue
        n = count_tokens(line)
        total += n
        grams = trigrams(w)
        signal += n * (len(grams & main_trigrams) / len(grams) if grams else float(w in main_lines))
    return signal / total if total else 1.0


def score_page(page: dict) -> list[dict]:
    html = (ROOT / page["path"]).read_text(errors="replace")
    md_path = (ROOT / page["path"]).with_suffix(".md")
    md_path.write_text(whole_page(html))
    main_text = trafilatura.extract(html, output_format="markdown", include_comments=False) or ""
    md_path.with_suffix(".main.md").write_text(main_text)
    main_trigrams = trigrams(words(main_text))
    main_lines = {words(line) for line in main_text.splitlines() if words(line)}
    # Second, independent reference: jusText's non-boilerplate paragraphs.
    jt_text = "\n".join(p.text for p in justext.justext(html.encode(), justext.get_stoplist("English"))
                        if not p.is_boilerplate)
    jt_trigrams = trigrams(words(jt_text))
    jt_lines = {words(line) for line in jt_text.splitlines() if words(line)}
    title, chunks = load_chunks(md_path, page["title"])
    answers = jev.ask_many([c.state(title) for c in chunks], INTRINSIC)
    return [{"page": page["id"], "chunk": c.id, "tokens": c.tokens,
             "reference_share": reference_share(c.text, main_trigrams, main_lines),
             "justext_share": reference_share(c.text, jt_trigrams, jt_lines),
             "signal_share": jev.signal_share(a), **a} for c, a in zip(chunks, answers)]


def agreement(df: pd.DataFrame, features: list[str]) -> pd.DataFrame:
    boiler = df.reference_share < 0.5
    return pd.DataFrame({f: {
        "ρ with reference": spearmanr(df[f], df.reference_share).statistic,
        "AUC mostly-boilerplate": roc_auc_score(boiler, -df[f] if f in HIGHER_IS_SIGNAL else df[f]),
    } for f in features}).T


def main() -> None:
    sets = {"pilot": corpus.pages(), "sample": corpus.sample()["pages"]}
    df = pd.DataFrame([row | {"set": name} for name, pages in sets.items() for page in pages for row in score_page(page)])
    df["value"] = df.signal_share * df.importance  # `lucix profile`'s ranking: amount of signal x worth of the chunk
    df.to_csv(RESULTS / "e4_web_noise.csv", index=False)
    features = ["signal_share", "value", "usefulness", "importance", "has_boilerplate", "has_off_topic"]

    out = [f"# E4 – natural boilerplate in raw web pages (model {jev.MODEL})", ""]
    verdicts = []
    for name in sets:
        d = df[df.set == name]
        per_page = pd.DataFrame({p: {
            "chunks": len(g), "tokens": g.tokens.sum(),
            "reference content share": (g.tokens * g.reference_share).sum() / g.tokens.sum(),
            "estimated content share": (g.tokens * g.signal_share).sum() / g.tokens.sum(),
            "ρ signal_share": spearmanr(g.signal_share, g.reference_share).statistic,
            "ρ value": spearmanr(g.value, g.reference_share).statistic,
        } for p, g in d.groupby("page", sort=False)}).T
        agree = agreement(d, features)
        out += [f"## {name}: {d.page.nunique()} pages, {len(d)} chunks "
                f"({(d.reference_share < 0.5).sum()} mostly boilerplate by the reference)", "",
                "Agreement with trafilatura, pooled over chunks:", "", agree.to_markdown(floatfmt=".2f"), "",
                f"Per page, mean [95% CI over pages]: ρ signal_share {fmt(per_page['ρ signal_share'])}, "
                f"ρ value {fmt(per_page['ρ value'])}", "",
                per_page.to_markdown(floatfmt=".2f"), ""]
        rho, auc = agree.loc["signal_share", "ρ with reference"], agree.loc["signal_share", "AUC mostly-boilerplate"]
        suffix = "" if name == "pilot" else "s"
        verdicts += [f"- T9{suffix} ({name}) signal_share ρ ≥ 0.7: {rho:.2f} → {'HELD' if rho >= 0.7 else 'FAILED'}",
                     f"- T10{suffix} ({name}) signal_share AUC ≥ 0.8: {auc:.2f} → {'HELD' if auc >= 0.8 else 'FAILED'}"]
        if name == "sample":
            v_rho, v_auc = agree.loc["value", "ρ with reference"], agree.loc["value", "AUC mostly-boilerplate"]
            ok = v_rho >= 0.7 and v_auc >= 0.8 and v_rho > rho
            verdicts.append(f"- T14 (sample) value ρ ≥ 0.7, AUC ≥ 0.8 and ρ above signal_share: ρ {v_rho:.2f}, "
                            f"AUC {v_auc:.2f}, vs signal_share ρ {rho:.2f} → {'HELD' if ok else 'FAILED'}")

    # Post hoc: how reliable is the ruler? (all pages, pilot and sample)
    agreed = df[((df.reference_share < 0.3) & (df.justext_share < 0.3)) | ((df.reference_share > 0.7) & (df.justext_share > 0.7))]
    ruler = pd.DataFrame({
        "trafilatura vs jusText": {"ρ": spearmanr(df.reference_share, df.justext_share).statistic,
                                   "AUC": roc_auc_score(df.reference_share < 0.5, -df.justext_share)},
        **{f"{f} vs jusText": {"ρ": spearmanr(df[f], df.justext_share).statistic,
                               "AUC": roc_auc_score(df.justext_share < 0.5, -df[f])} for f in ["signal_share", "value", "usefulness"]},
        **{f"{f}, chunks where both extractors agree": {"ρ": spearmanr(agreed[f], agreed.reference_share).statistic,
                                                         "AUC": roc_auc_score(agreed.reference_share < 0.5, -agreed[f])}
           for f in ["signal_share", "value", "usefulness"]},
    }).T
    out += ["## Post hoc: reliability of the reference (all 42 pages)", "",
            f"ρ and AUC (mostly-boilerplate by the second argument). Both extractors agree on {len(agreed)} of {len(df)} chunks.", "",
            ruler.to_markdown(floatfmt=".2f"), ""]

    disagree = df[df.set == "sample"].assign(gap=lambda t: t.value - t.reference_share).sort_values("gap")
    cols = ["page", "chunk", "tokens", "reference_share", "signal_share", "importance"]
    out += ["## Largest disagreements on the sample (value vs reference, for spot-checks)", "",
            disagree.head(6)[cols].to_markdown(index=False, floatfmt=".2f"), "",
            disagree.tail(6)[cols].to_markdown(index=False, floatfmt=".2f"), ""]
    report = "\n".join(out + ["## Verdicts", ""] + verdicts)
    print(report)
    (RESULTS / "e4_web_noise.md").write_text(report + "\n")


if __name__ == "__main__":
    main()
