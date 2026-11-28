"""The tool as an MCP server: `denoise` and `expand` over stdio, for agents whose client speaks MCP.

    uv run main.py --mcp                    # from the repo
    skills/denoise/scripts/denoise --mcp    # from anywhere (the skill's wrapper)

The tools return the same Markdown as the command line: `denoise` = `main.py SOURCE... --task T --print agent`,
`expand` = `main.py SOURCE... --expand SECTION`. Both are thin wrappers over snr/distill.py. The official MCP
Python SDK (`mcp`, its MCPServer class) does the protocol; it runs these synchronous tools in a worker thread
and returns a raised error to the client as a tool error, with its message (`_errors_for_the_agent`).

Relative paths resolve from the directory the server was started in, so absolute paths are safest.
Needs TYPESAFE_API_KEY in the server's environment (denoise only).
"""

from collections.abc import Iterator
from contextlib import contextmanager
from typing import Annotated

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from pydantic import Field

from snr import distill
from snr.sources import read_all

INSTRUCTIONS = """\
Use `denoise` before reading long documents, docs folders or web pages for a task, when only part of them is
likely relevant: it returns only the sections the task needs, with a coverage verdict.
- coverage clear: work from the kept text. partial: work from it, read back left-out sections if stuck.
  doubtful: the sources probably don't hold what the task needs; look elsewhere.
- To cut as much as possible, use threshold 0.7. Before relying on the kept text, check it holds what you
  need; if not, `expand` the listed left-out sections one at a time, best first: the three best restore
  everything for most tasks, and the result is still cut more than the default 0.3 alone.
- The text is sent to TypeSafe's Jev API: don't use it on secrets or data you may not share."""

server = MCPServer("denoise", instructions=INSTRUCTIONS)


@contextmanager
def _errors_for_the_agent() -> Iterator[None]:
    """Give the agent the message of a failure (a bad source, an unknown section name, a missing API key), so
    it can fix its call: the SDK reports anything but a ToolError as a bare "Error executing tool"."""
    try:
        yield
    except Exception as e:
        raise ToolError(f"{type(e).__name__}: {e}") from e


Sources = Annotated[list[str], Field(description="file paths, folders or http(s) URLs; absolute paths are safest")]


@server.tool()
def denoise(
    sources: Sources,
    task: Annotated[str, Field(description="what you are trying to do now, in a sentence: Jev keeps the sections "
                                           "that state information needed for it")],
    threshold: Annotated[float, Field(ge=0, le=1, description="keep sections with needed ≥ this: 0.1 cautious, "
                                                              "0.3 default, 0.7 cuts hardest")] = distill.KEEP,
    max_tokens: Annotated[int | None, Field(gt=0, description="optional budget for the kept text, "
                                                              "most-needed sections first")] = None,
) -> str:
    """Read documents with only what a task needs. Returns Markdown: coverage (clear, partial or doubtful),
    what was cut, the most-needed sections left out (best first), then the kept sections in reading order.
    One Jev request per section: about $0.002 per 20,000 tokens."""
    with _errors_for_the_agent():
        return distill.for_agent(distill.distill(read_all(sources), task, threshold, max_tokens))


@server.tool()
def expand(
    sources: Sources,
    sections: Annotated[list[str], Field(min_length=1, description="section names as `denoise` lists them "
                                                                   "(or full section paths)")],
) -> str:
    """Read sections in full, e.g. ones `denoise` left out. Pass the source shown with the section (or the
    same sources as to denoise). No Jev call. An unknown name fails with the list of names there are."""
    with _errors_for_the_agent():
        return distill.expand(sources, sections)


def run() -> None:
    server.run()  # stdio
