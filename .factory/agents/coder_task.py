"""Builds the task file the coding agent (OpenHands) works from."""

from __future__ import annotations

import sys
from pathlib import Path

from common import MOCKUP_END, MOCKUP_START, PLANNER_MARK, env, gh, latest_spec, prompt, repo


def main() -> None:
    number = int(env("ISSUE_NUMBER"))
    issue = gh("GET", f"/repos/{repo()}/issues/{number}")
    spec = latest_spec(number)
    if not spec:
        sys.exit("No planner spec on this issue; run the planner first")
    spec = spec.replace(PLANNER_MARK, "").split("\n---\n_Planner agent")[0].strip()

    mockup_note = ""
    if MOCKUP_START in spec:
        before, rest = spec.split(MOCKUP_START, 1)
        mockup, _ = rest.split(MOCKUP_END, 1)
        spec = before.strip()
        mockup_note = (
            "\n\n## Approved mockup\n\nRyan approved this mockup. Match its layout and styling in the "
            "real React components; it is a static picture, so do not copy its fake data or inline "
            f"scripts.\n\n{mockup.strip()}\n"
        )

    task = (
        f"{prompt('coder')}\n\n# Ticket #{number}: {issue['title']}\n\n"
        f"## Original request\n\n{issue['body'] or ''}\n\n## Approved spec\n\n{spec}\n{mockup_note}"
    )
    Path(sys.argv[1]).write_text(task)
    print(f"Wrote task for #{number} ({len(task)} chars)")


if __name__ == "__main__":
    main()
