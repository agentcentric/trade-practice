"""Shared helpers for the factory agents: GitHub REST calls and the model client."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Any

import requests
from openai import OpenAI

ROOT = Path(__file__).resolve().parents[2]
PROMPTS = ROOT / ".factory" / "prompts"
API = "https://api.github.com"

# Hidden markers let agents find their own earlier comments.
PLANNER_MARK = "<!-- factory:planner -->"
REVIEWER_MARK = "<!-- factory:reviewer -->"
MOCKUP_START = "<!-- factory:mockup -->"
MOCKUP_END = "<!-- /factory:mockup -->"
PAGES_DOMAIN = "trade-practice-2nk.pages.dev"


def mockup_url(number: int) -> str:
    return f"https://mock-{number}.{PAGES_DOMAIN}"


def has_label(issue: dict[str, Any], name: str) -> bool:
    return any(label["name"] == name for label in issue.get("labels", []))


def extract_html(text: str) -> str:
    """Model output to a bare HTML document, dropping any markdown fence."""
    text = text.strip()
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else ""
        text = text.rsplit("```", 1)[0]
    return text.strip()


def env(name: str, default: str | None = None) -> str:
    value = os.environ.get(name, default)
    if not value:
        raise SystemExit(f"Missing environment variable {name}")
    return value


def gh(method: str, path: str, **kwargs: Any) -> Any:
    headers = {
        "Authorization": f"Bearer {env('GITHUB_TOKEN')}",
        "Accept": kwargs.pop("accept", "application/vnd.github+json"),
        "X-GitHub-Api-Version": "2022-11-28",
    }
    res = requests.request(method, f"{API}{path}", headers=headers, timeout=60, **kwargs)
    res.raise_for_status()
    if "json" in res.headers.get("Content-Type", ""):
        return res.json()
    return res.text


def repo() -> str:
    return env("GITHUB_REPOSITORY")


def issue_comments(number: int) -> list[dict[str, Any]]:
    comments: list[dict[str, Any]] = []
    page = 1
    while True:
        batch = gh("GET", f"/repos/{repo()}/issues/{number}/comments", params={"per_page": 100, "page": page})
        comments.extend(batch)
        if len(batch) < 100:
            return comments
        page += 1


def latest_spec(number: int) -> str | None:
    specs = [c["body"] for c in issue_comments(number) if PLANNER_MARK in c["body"]]
    return specs[-1] if specs else None


def repo_context(max_files: int = 300) -> str:
    """AGENTS.md, factory.yml and the file list, so agents know the codebase shape."""
    files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True)
    listing = "\n".join(files.stdout.splitlines()[:max_files])
    parts = []
    for name in ("AGENTS.md", "factory.yml"):
        path = ROOT / name
        if path.exists():
            parts.append(f"## {name}\n\n{path.read_text()}")
    parts.append(f"## Files\n\n{listing}")
    return "\n\n".join(parts)


def prompt(name: str) -> str:
    return (PROMPTS / f"{name}.md").read_text()


def complete(system: str, user: str, max_tokens: int = 4000) -> str:
    client = OpenAI(base_url=env("LLM_BASE_URL"), api_key=env("LLM_API_KEY"))
    res = client.chat.completions.create(
        model=env("LLM_MODEL"),
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        max_tokens=max_tokens,
        temperature=0.2,
        # Venice-specific: don't prepend Venice's own system prompt.
        extra_body={"venice_parameters": {"include_venice_system_prompt": False}},
    )
    usage = res.usage
    if usage:
        print(f"tokens: {usage.prompt_tokens} in, {usage.completion_tokens} out")
    return (res.choices[0].message.content or "").strip()
