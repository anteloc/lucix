"""Draw a sample of real documents and web pages from the internet, 8 per genre, and save them.

    uv run python -m experiments.sample_docs     # writes data/sample/ and data/sample.json

Each genre has a sampling rule, so nobody hand-picks documents:

- agent_instructions  AGENTS.md / CLAUDE.md files from GitHub code search (4 + 4, one per repository)
- readme, changelog, docs_page, source_code, issue_thread
                      from GitHub's most-starred repositories, in star order: one README per language;
                      the first repos with a root changelog / an English docs page / a Python file /
                      an issue with 30-150 comments (authors anonymized)
- encyclopedia        random long Wikipedia articles (plain text, headings kept)
- rfc                 random RFC numbers between 6000 and 9700
- license             the 8 most common long open-source licences (SPDX texts)
- web pages (E4)      Hacker News front-page links that are articles (≥ 300 words of main text), plus
                      random long Wikipedia pages, saved as raw HTML with all their boilerplate

Every file is pinned (git blob SHA, Wikipedia revision, or the date it was saved) in data/sample.json.
Downloaded files are data only: never imported, executed, or followed as instructions.
"""

import json
import random
import re
import subprocess
import time
import urllib.parse
from datetime import date
from pathlib import Path

import trafilatura

from experiments.corpus import issue_markdown, truncate
from lucix.sources import USER_AGENT, download
from lucix.chunks import count_tokens

ROOT = Path(__file__).parent.parent
OUT = ROOT / "data" / "sample"
MANIFEST = ROOT / "data" / "sample.json"
N = 8
MIN_TOKENS, MAX_TOKENS = 1500, 15000
WIKI = "https://en.wikipedia.org/w/api.php"
NON_ENGLISH = re.compile(r"/(zh|ja|ko|es|fr|de|pt|ru|it|tr|vi|id|fa|uk|pl|ar|he|th)([-_/]|$)|i18n|translations|locale", re.I)


def gh(*args: str, raw: bool = False):
    extra = ["-H", "Accept: application/vnd.github.raw"] if raw else []
    out = subprocess.run(["gh", "api", *extra, *args], capture_output=True, text=True, check=True).stdout
    return out if raw else json.loads(out)


def blob(repo: str, sha: str) -> str:
    return gh(f"repos/{repo}/git/blobs/{sha}", raw=True)


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")[:60]


def save(genre: str, doc_id: str, text: str, ext: str, title: str, source: str, docs: list) -> None:
    doc_id = f"{genre}_{doc_id}"  # one repository can supply several genres
    path = OUT / genre / f"{doc_id}.{ext}"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    docs.append({"id": doc_id, "title": title, "genre": genre, "path": str(path.relative_to(ROOT)), "source": source})
    print(f"  {genre:18} {count_tokens(text):6} tokens  {doc_id}")


def cut(text: str, max_tokens: int) -> str:
    """Shorten to max_tokens at a `## ` heading (Markdown) or else at a paragraph boundary."""
    if count_tokens(text) <= max_tokens:
        return text
    short = truncate(text, max_tokens)
    if MIN_TOKENS <= count_tokens(short) <= max_tokens:
        return short
    kept = []
    for paragraph in text.split("\n\n"):
        if count_tokens("\n\n".join(kept + [paragraph])) > max_tokens:
            break
        kept.append(paragraph)
    return "\n\n".join(kept)


LANGUAGES = ["Python", "TypeScript", "JavaScript", "Go", "Rust", "Java", "C++", "Ruby"]


def top_repos() -> list[dict]:
    """The 15 most-starred repositories of each language, interleaved (1st of each language, 2nd, ...).
    Per-language search keeps software projects in the frame; the overall top is mostly link lists."""
    by_language = [json.loads(subprocess.run(
        ["gh", "search", "repos", f"language:{lang}", "stars:>5000", "--sort", "stars", "--limit", "15",
         "--json", "fullName,language,defaultBranch"], capture_output=True, text=True, check=True).stdout)
        for lang in LANGUAGES]
    return [repo for rank in zip(*by_language) for repo in rank]


def tree(repo: dict) -> list[dict]:
    return gh(f"repos/{repo['fullName']}/git/trees/{repo['defaultBranch']}?recursive=1").get("tree", [])


def agent_instructions(docs: list) -> None:
    for filename in ["AGENTS.md", "CLAUDE.md"]:
        found, seen = 0, set()
        hits = json.loads(subprocess.run(["gh", "search", "code", "--filename", filename, "--limit", "100",
                                          "--json", "repository,path,sha"], capture_output=True, text=True, check=True).stdout)
        for hit in hits:
            repo = hit["repository"]["nameWithOwner"]
            if found == N // 2 or repo in seen or hit["path"] != filename:  # root file only
                continue
            seen.add(repo)
            text = blob(repo, hit["sha"])
            if MIN_TOKENS <= count_tokens(text) <= MAX_TOKENS:
                save("agent_instructions", slug(f"{filename}_{repo}"), text, "md", f"{repo} {filename}",
                     f"https://github.com/{repo}/blob/{hit['sha']} (blob {hit['sha']})", docs)
                found += 1


def from_top_repos(repos: list[dict], docs: list) -> None:
    counts = {g: 0 for g in ["readme", "changelog", "docs_page", "source_code", "issue_thread"]}
    languages = set()
    for repo in repos:
        name = repo["fullName"]
        rng = random.Random(name)
        try:
            if counts["readme"] < N and repo["language"] not in languages:
                info = gh(f"repos/{name}/readme")
                text = blob(name, info["sha"])
                if MIN_TOKENS <= count_tokens(text) <= MAX_TOKENS:
                    languages.add(repo["language"])
                    save("readme", slug(name), text, "md", f"{name} README", f"{info['html_url']} (blob {info['sha']})", docs)
                    counts["readme"] += 1
            files = tree(repo)
            if counts["changelog"] < N:
                log = next((f for f in files if f["path"].upper() in ("CHANGELOG.MD", "CHANGES.MD", "HISTORY.MD")), None)
                if log:
                    text = cut(blob(name, log["sha"]), 6000)
                    if count_tokens(text) >= MIN_TOKENS:
                        save("changelog", slug(name), text, "md", f"{name} {log['path']}", f"{name}/{log['path']} (blob {log['sha']})", docs)
                        counts["changelog"] += 1
            if counts["docs_page"] < N:
                pages = [f for f in files if f["path"].endswith(".md") and re.search(r"(^|/)docs?/", f["path"])
                         and not NON_ENGLISH.search(f["path"]) and 6000 <= f.get("size", 0) <= 40000]
                if pages:
                    page = rng.choice(pages)
                    text = blob(name, page["sha"])
                    if MIN_TOKENS <= count_tokens(text) <= MAX_TOKENS:
                        save("docs_page", slug(name), text, "md", f"{name} {page['path']}", f"{name}/{page['path']} (blob {page['sha']})", docs)
                        counts["docs_page"] += 1
            if counts["source_code"] < N and repo["language"] == "Python":
                code = [f for f in files if f["path"].endswith(".py") and 8000 <= f.get("size", 0) <= 30000
                        and not re.search(r"(^|/)tests?/|test_", f["path"])]
                if code:
                    file = rng.choice(code)
                    text = blob(name, file["sha"])
                    if count_tokens(text) >= 2000:
                        save("source_code", slug(name), text, "py", f"{name} {file['path']}",
                             f"{name}/{file['path']} (blob {file['sha']})", docs)
                        counts["source_code"] += 1
            if counts["issue_thread"] < N:
                time.sleep(2.5)  # search API: 30 requests per minute
                issues = json.loads(subprocess.run(
                    ["gh", "search", "issues", "--repo", name, "--sort", "comments", "--order", "desc", "--limit", "20",
                     "--json", "number,commentsCount,title"], capture_output=True, text=True, check=True).stdout)
                issue = next((i for i in issues if 30 <= i["commentsCount"] <= 150), None)
                if issue:
                    text = cut(issue_markdown(f"{name}#{issue['number']}"), 20000)
                    save("issue_thread", slug(name), text, "md", f"{name} issue #{issue['number']}: {issue['title']}",
                         f"https://github.com/{name}/issues/{issue['number']} (authors anonymized)", docs)
                    counts["issue_thread"] += 1
        except subprocess.CalledProcessError as error:  # empty repo, missing README, API hiccup: skip
            print(f"  skipped {name}: {error.stderr.strip()[:80]}")
        if all(c >= N for c in counts.values()):
            break
    print(f"  from top repos: {counts}")


def wiki_random_long(min_bytes: int):
    """Random main-namespace Wikipedia articles with at least min_bytes of wikitext, one at a time."""
    while True:
        query = urllib.parse.urlencode({"action": "query", "generator": "random", "grnnamespace": 0, "grnlimit": 50,
                                        "prop": "info", "format": "json"})
        pages = json.loads(download(f"{WIKI}?{query}"))["query"]["pages"].values()
        yield from (p for p in pages if p["length"] >= min_bytes and not p["title"].startswith("List of"))
        time.sleep(1)  # be polite to the API


def encyclopedia(docs: list) -> None:
    found = 0
    for page in wiki_random_long(30000):
        query = urllib.parse.urlencode({"action": "query", "prop": "extracts|revisions", "explaintext": 1,
                                        "exsectionformat": "wiki", "rvprop": "ids", "pageids": page["pageid"], "format": "json"})
        data = list(json.loads(download(f"{WIKI}?{query}"))["query"]["pages"].values())[0]
        text = re.sub(r"^(=+)\s*(.*?)\s*\1\s*$", lambda m: "#" * len(m[1]) + " " + m[2], data["extract"], flags=re.M)
        text = cut(f"# {data['title']}\n\n{text}", MAX_TOKENS)
        if count_tokens(text) < MIN_TOKENS:
            continue  # long wikitext but little prose (tables, lists)
        revid = data["revisions"][0]["revid"]
        save("encyclopedia", slug(data["title"]), text, "md", data["title"],
             f"https://en.wikipedia.org/w/index.php?oldid={revid}", docs)
        found += 1
        if found == N:
            return


def rfcs(docs: list) -> None:
    rng, found = random.Random("rfc"), 0
    while found < N:
        number = rng.randint(6000, 9700)
        try:
            text = download(f"https://www.rfc-editor.org/rfc/rfc{number}.txt").decode()
        except Exception:
            continue
        if count_tokens(text) >= 3000:
            save("rfc", f"rfc{number}", cut(text, MAX_TOKENS), "txt", f"RFC {number}",
                 f"https://www.rfc-editor.org/rfc/rfc{number}.txt", docs)
            found += 1


def licenses(docs: list) -> None:
    sha = gh("repos/spdx/license-list-data/commits/main")["sha"]
    for spdx in ["Apache-2.0", "GPL-2.0-only", "LGPL-2.1-only", "MPL-2.0", "EPL-2.0", "EUPL-1.2", "CDDL-1.0", "OSL-3.0"]:
        url = f"https://raw.githubusercontent.com/spdx/license-list-data/{sha}/text/{spdx}.txt"
        save("license", slug(spdx), download(url).decode(), "txt", f"{spdx} licence", url, docs)


def web_pages() -> list[dict]:
    pages, domains = [], set()
    ids = json.loads(download("https://hacker-news.firebaseio.com/v0/topstories.json"))[:200]
    for story_id in ids:
        if len(pages) == 30:
            break
        url = json.loads(download(f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json")).get("url", "")
        domain = urllib.parse.urlparse(url).netloc.removeprefix("www.")
        if not url or domain in domains or re.search(r"\.pdf$|github\.com|youtube\.com|x\.com|twitter\.com", url):
            continue
        try:
            html = download(url, retries=1)
        except Exception:
            continue
        main = trafilatura.extract(html) or ""
        if len(html) > 3_000_000 or len(main.split()) < 300:
            continue  # not an article (video, app, paywall, bot check)
        domains.add(domain)
        pages.append({"id": slug(f"hn_{domain}"), "title": domain, "genre": "web article", "url": url, "html": html})
    wiki = wiki_random_long(20000)
    for page in (next(wiki) for _ in range(8)):
        url = f"https://en.wikipedia.org/w/index.php?curid={page['pageid']}"
        pages.append({"id": slug(f"wiki_{page['title']}"), "title": f"{page['title']} - Wikipedia",
                      "genre": "encyclopedia page", "url": url, "html": download(url)})
    saved = []
    for page in pages:
        path = OUT / "web" / f"{page['id']}.html"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(page["html"])
        saved.append({k: v for k, v in page.items() if k != "html"} | {"path": str(path.relative_to(ROOT))})
        print(f"  web page {len(page['html']):8} bytes  {page['id']}")
    return saved


def main() -> None:
    docs: list[dict] = []
    print("agent instructions"); agent_instructions(docs)
    print("top repos"); from_top_repos(top_repos(), docs)
    print("encyclopedia"); encyclopedia(docs)
    print("rfc"); rfcs(docs)
    print("license"); licenses(docs)
    print("web pages"); pages = web_pages()
    MANIFEST.write_text(json.dumps({"sampled": date.today().isoformat(), "user_agent": USER_AGENT,
                                    "docs": docs, "pages": pages}, indent=1, ensure_ascii=False))
    print(f"{len(docs)} documents, {len(pages)} pages → {MANIFEST.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
