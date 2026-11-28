"""The test corpus: read the manifest (data/corpus.toml) and download what it pins.

    uv run python -m experiments.corpus     # (re)download every entry with a url, issue or copy_of

Experiments only call `docs()` and `pages()`; they never touch the network.
"""

import json
import re
import subprocess
import tomllib
from pathlib import Path

from lucix.chunks import count_tokens
from lucix.sources import download

ROOT = Path(__file__).parent.parent
MANIFEST = ROOT / "data" / "corpus.toml"


def docs() -> list[dict]:
    return tomllib.loads(MANIFEST.read_text())["docs"]


def pages() -> list[dict]:
    return tomllib.loads(MANIFEST.read_text())["pages"]


def sample() -> dict:
    """The documents and pages drawn by experiments/sample_docs.py: {"docs": [...], "pages": [...]}."""
    return json.loads((ROOT / "data" / "sample.json").read_text())


def truncate(text: str, max_tokens: int) -> str:
    """Cut before the last `## ` heading that keeps the text within max_tokens."""
    for heading in reversed(list(re.finditer(r"^## ", text, re.M))):
        if count_tokens(text[: heading.start()]) <= max_tokens:
            return text[: heading.start()]
    return text


def demote_headings(body: str) -> str:
    """Turn headings inside a post into bold lines (outside code fences), so each post stays one section."""
    lines, in_code = [], False
    for line in body.splitlines():
        if line.lstrip().startswith("```"):
            in_code = not in_code
        elif not in_code and (heading := re.match(r"#{1,6}\s+(.*)", line)):
            line = f"**{heading[1]}**"
        lines.append(line)
    return "\n".join(lines)


def issue_markdown(ref: str) -> str:
    """A GitHub issue and all its comments as Markdown, one `##` section per post, authors anonymized."""
    repo, number = ref.split("#")
    gh = lambda *args: subprocess.run(["gh", "api", *args], capture_output=True, text=True, check=True).stdout
    issue = json.loads(gh(f"repos/{repo}/issues/{number}"))
    comments = [json.loads(line) for line in gh("--paginate", f"repos/{repo}/issues/{number}/comments",
                                                "--jq", ".[] | {user: .user.login, date: .created_at, body}").splitlines()]
    aliases: dict[str, str] = {}

    def alias(login: str) -> str:
        return aliases.setdefault(login, f"user{len(aliases) + 1}")

    posts = [(f"Issue by {alias(issue['user']['login'])} ({issue['created_at'][:10]})", issue["body"])]
    posts += [(f"Comment {i} by {alias(c['user'])} ({c['date'][:10]})", c["body"]) for i, c in enumerate(comments, 1)]
    text = "\n\n".join([f"# {issue['title']}"] + [f"## {head}\n\n{demote_headings(body or '')}" for head, body in posts])
    for login, name in aliases.items():  # @mentions of authors
        text = re.sub(rf"@{re.escape(login)}\b", f"@{name}", text)
    return text


def main() -> None:
    for doc in docs():
        if "url" in doc:
            text = download(doc["url"]).decode()
        elif "issue" in doc:
            text = issue_markdown(doc["issue"])
        elif "copy_of" in doc:
            text = (ROOT / doc["copy_of"]).read_text()
        else:
            continue  # already in the repo
        if "max_tokens" in doc:
            text = truncate(text, doc["max_tokens"])
        path = ROOT / doc["path"]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
        print(f"{doc['id']:22} {count_tokens(text):6} tokens  {doc['path']}")
    for page in pages():
        path = ROOT / page["path"]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(download(page["url"]))
        print(f"{page['id']:22} {path.stat().st_size:6} bytes   {page['path']}")


if __name__ == "__main__":
    main()
