"""Small, dependency-light client for GitHub's public REST API."""

import re
from datetime import datetime, timezone

import requests

API_ROOT = "https://api.github.com"


class GitHubAPIError(Exception):
    """Raised when GitHub returns an error or cannot be reached."""


def _get(path, params=None):
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "DevMatch-Open-Source-Explorer",
    }
    try:
        response = requests.get(f"{API_ROOT}{path}", params=params, headers=headers, timeout=12)
    except requests.RequestException as exc:
        raise GitHubAPIError(
            "Could not reach GitHub. Check your connection and try again."
        ) from exc
    if response.status_code == 403 and response.headers.get("X-RateLimit-Remaining") == "0":
        raise GitHubAPIError(
            "GitHub's unauthenticated API rate limit was reached. Please wait and try again."
        )
    if response.status_code == 404:
        raise GitHubAPIError("GitHub could not find that repository or issue.")
    if not response.ok:
        raise GitHubAPIError(
            f"GitHub returned an error ({response.status_code}). Please try again later."
        )
    return response.json()


def search_issues(language="", topic="", limit=20, page=1):
    """Return one page of open, unassigned beginner-friendly issues and paging metadata."""
    terms = [
        "is:issue",
        "is:open",
        "no:assignee",
        '(label:"good first issue" OR label:"help wanted")',
    ]
    if language:
        terms.append(f"language:{language}")
    if topic:
        terms.append(topic)
    limit = min(max(int(limit), 1), 50)
    page = max(int(page), 1)
    data = _get(
        "/search/issues",
        {
            "q": " ".join(terms),
            "sort": "updated",
            "order": "desc",
            "per_page": limit,
            "page": page,
        },
    )
    results = []
    for item in data.get("items", []):
        repo_url = item.get("repository_url", "")
        repo_name = "/".join(repo_url.rstrip("/").split("/")[-2:])
        results.append(
            {
                "title": item.get("title", "Untitled issue"),
                "url": item.get("html_url", "#"),
                "number": item.get("number"),
                "repository": repo_name,
                "labels": [label.get("name", "") for label in item.get("labels", [])],
                "comments": item.get("comments", 0),
                "updated_at": item.get("updated_at", ""),
                "body": (item.get("body") or "").strip()[:500],
            }
        )
    total_count = int(data.get("total_count", len(results)))
    return {
        "issues": results,
        "count": total_count,
        "page": page,
        "per_page": limit,
        "has_more": page * limit < total_count,
    }


def get_repository(full_name):
    if (
        not re.fullmatch(r"[a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+", full_name)
        or full_name.count("/") != 1
        or any(part in ("", ".", "..") for part in full_name.split("/"))
    ):
        raise ValueError("Enter a repository in owner/name format.")
    data = _get(f"/repos/{full_name}")
    pushed = data.get("pushed_at")
    recent = (
        pushed
        and (
            datetime.now(timezone.utc) - datetime.fromisoformat(pushed.replace("Z", "+00:00"))
        ).days
        <= 90
    )
    signals = [
        label
        for label, present in [
            ("Push within 90 days", recent),
            ("License listed", data.get("license")),
            ("Issues enabled", data.get("has_issues")),
            ("Not archived", data.get("archived") is False),
        ]
        if present
    ]
    return {
        "signals": signals,
        "health": len(signals) * 25,
        "name": data.get("full_name"),
        "description": data.get("description") or "No description provided.",
        "url": data.get("html_url"),
        "stars": data.get("stargazers_count", 0),
        "language": data.get("language") or "Not specified",
        "open_issues": data.get("open_issues_count", 0),
        "license": (data.get("license") or {}).get("spdx_id", "Not specified"),
        "topics": data.get("topics", []),
        "default_branch": data.get("default_branch", "main"),
    }
