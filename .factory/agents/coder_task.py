"""Builds the task file the coding agent (OpenHands) works from."""

from __future__ import annotations

import sys
from pathlib import Path

from common import PLANNER_MARK, env, gh, latest_spec, prompt, repo


def main() -> None:
    number = int(env("ISSUE_NUMBER"))
    issue = gh("GET", f"/repos/{repo()}/issues/{number}")
    spec = latest_spec(number)
    if not spec:
        sys.exit("No planner spec on this issue; run the planner first")
    spec = spec.replace(PLANNER_MARK, "").split("\n---\n_Planner agent")[0].strip()

    task = (
        f"{prompt('coder')}\n\n# Ticket #{number}: {issue['title']}\n\n"
        f"## Original request\n\n{issue['body'] or ''}\n\n## Approved spec\n\n{spec}\n"
    )
    Path(sys.argv[1]).write_text(task)
    print(f"Wrote task for #{number} ({len(task)} chars)")


if __name__ == "__main__":
    main()
