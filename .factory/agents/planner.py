"""Planner agent: turns an idea issue into a spec, and revises it from Ryan's comments."""

from __future__ import annotations

import sys

from common import PLANNER_MARK, complete, env, gh, issue_comments, prompt, repo, repo_context


def main() -> None:
    number = int(env("ISSUE_NUMBER"))
    owner = env("OWNER_LOGIN")
    issue = gh("GET", f"/repos/{repo()}/issues/{number}")

    thread = [f"### Idea from {issue['user']['login']}\n\n# {issue['title']}\n\n{issue['body'] or ''}"]
    for c in issue_comments(number):
        if PLANNER_MARK in c["body"]:
            thread.append(f"### Your earlier spec\n\n{c['body']}")
        elif c["user"]["login"] == owner:
            thread.append(f"### Feedback from {owner}\n\n{c['body']}")

    user = f"# Repository context\n\n{repo_context()}\n\n# Ticket thread\n\n" + "\n\n".join(thread)
    spec = complete(prompt("planner"), user)
    if not spec:
        sys.exit("Model returned an empty spec")

    footer = (
        "\n\n---\n_Planner agent. Reply with changes and I'll revise, or add the "
        "`agent:approved` label to send this spec to the coding agent._"
    )
    gh("POST", f"/repos/{repo()}/issues/{number}/comments", json={"body": f"{PLANNER_MARK}\n{spec}{footer}"})


if __name__ == "__main__":
    main()
