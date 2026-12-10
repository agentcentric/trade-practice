"""Planner agent: turns an idea issue into a spec, and revises it from Ryan's comments."""

from __future__ import annotations

import os
import sys
from pathlib import Path

from common import (
    MOCKUP_END,
    MOCKUP_START,
    PLANNER_MARK,
    ROOT,
    complete,
    env,
    extract_html,
    gh,
    has_label,
    issue_comments,
    mockup_url,
    prompt,
    repo,
    repo_context,
)

UI_FILES = ("frontend/src/App.tsx", "frontend/src/Chart.tsx", "frontend/src/index.css")


def make_mockup(number: int, spec: str, thread: list[str]) -> str:
    """Generate the HTML mockup, save it for the deploy job, and return the comment section."""
    sources = "\n\n".join(
        f"## {name}\n\n```\n{(ROOT / name).read_text()}\n```" for name in UI_FILES if (ROOT / name).exists()
    )
    user = (
        f"# Ticket #{number}\n\n" + "\n\n".join(thread) + f"\n\n# Approved-to-be spec\n\n{spec}\n\n"
        f"# Current UI source\n\n{sources}"
    )
    html = extract_html(complete(prompt("mockup"), user, max_tokens=12000))
    if not html.lower().startswith("<!doctype html"):
        sys.exit("Mockup output was not an HTML document")
    out = Path(os.environ.get("MOCKUP_DIR", "mockup"))
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(html)
    return (
        f"\n\n## Mockup\n\nClickable mockup: {mockup_url(number)} "
        "(live about a minute after this comment).\n\n"
        f"{MOCKUP_START}\n<details><summary>Mockup source (used by the coding agent)</summary>\n\n"
        f"```html\n{html}\n```\n\n</details>\n{MOCKUP_END}"
    )


def main() -> None:
    number = int(env("ISSUE_NUMBER"))
    owner = env("OWNER_LOGIN")
    issue = gh("GET", f"/repos/{repo()}/issues/{number}")

    thread = [f"### Idea from {issue['user']['login']}\n\n# {issue['title']}\n\n{issue['body'] or ''}"]
    for c in issue_comments(number):
        if PLANNER_MARK in c["body"]:
            earlier = c["body"].split(MOCKUP_START)[0]  # the mockup source is too long to resend
            thread.append(f"### Your earlier spec\n\n{earlier}")
        elif c["user"]["login"] == owner:
            thread.append(f"### Feedback from {owner}\n\n{c['body']}")

    user = f"# Repository context\n\n{repo_context()}\n\n# Ticket thread\n\n" + "\n\n".join(thread)
    spec = complete(prompt("planner"), user)
    if not spec:
        sys.exit("Model returned an empty spec")

    mockup = make_mockup(number, spec, thread) if has_label(issue, "ui") else ""
    footer = (
        "\n\n---\n_Planner agent. Reply with changes and I'll revise, or add the "
        "`agent:approved` label to send this spec"
        + (" and mockup" if mockup else "")
        + " to the coding agent._"
    )
    body = f"{PLANNER_MARK}\n{spec}{mockup}{footer}"
    gh("POST", f"/repos/{repo()}/issues/{number}/comments", json={"body": body})


if __name__ == "__main__":
    main()
