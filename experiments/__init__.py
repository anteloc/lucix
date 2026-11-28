"""The experiments behind REPORT.md. Run each from the repo root: `uv run python -m experiments.<name>`.

Every experiment reads and writes the repo's own Jev cache, results/jev_cache/, which holds every answer the
report rests on (10,876 requests), so the results replay without an API key (LUCIX_REPLAY=1). Set here, before
any request, rather than taken from the environment: a LUCIX_CACHE meant for the tool must not hide them.
"""

import os
from pathlib import Path

os.environ["LUCIX_CACHE"] = str(Path(__file__).parent.parent / "results" / "jev_cache")
