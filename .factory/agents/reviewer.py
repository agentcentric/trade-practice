"""Reviewer agent: reads an agent PR's diff against its spec and posts a review comment."""

from __future__ import annotations

import re

from common import REVIEWER_MARK, complete, env, gh, latest_spec, prompt, repo, repo_context

MAX_DIFF_CHARS = 60_000


def main() -> None:
    number = int(env("PR_NUMBER"))
    pr = gh("GET", f"/repos/{repo()}/pulls/{number}")
    diff = gh("GET", f"/repos/{repo()}/pulls/{number}", accept="application/vnd.github.diff")
    truncated = len(diff) > MAX_DIFF_CHARS
    diff = diff[:MAX_DIFF_CHARS]

    spec = "No linked ticket spec found."
    match = re.search(r"(?:closes|fixes|resolves)\s+#(\d+)", pr["body"] or "", re.IGNORECASE)
    if match:
        spec = latest_spec(int(match.group(1))) or spec

    user = (
        f"# Repository context\n\n{repo_context()}\n\n# Spec\n\n{spec}\n\n"
        f"# Pull request: {pr['title']}\n\n{pr['body'] or ''}\n\n# Diff\n\n```diff\n{diff}\n```"
        + ("\n\n(The diff was truncated.)" if truncated else "")
    )
    review = complete(prompt("reviewer"), user)
    body = f"{REVIEWER_MARK}\n{review}\n\n---\n_Reviewer agent. Ryan makes the merge decision._"
    gh("POST", f"/repos/{repo()}/pulls/{number}/reviews", json={"event": "COMMENT", "body": body})


if __name__ == "__main__":
    main()
