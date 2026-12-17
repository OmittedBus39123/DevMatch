"""Small, dependency-light client for GitHub's public REST API."""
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
        raise GitHubAPIError("Could not reach GitHub. Check your connection and try again.") from exc
    if response.status_code == 403 and response.headers.get("X-RateLimit-Remaining") == "0":
        raise GitHubAPIError("GitHub's unauthenticated API rate limit was reached. Please wait and try again.")
    if response.status_code == 404:
        raise GitHubAPIError("GitHub could not find that repository or issue.")
    if not response.ok:
        raise GitHubAPIError(f"GitHub returned an error ({response.status_code}). Please try again later.")
    return response.json()


def _positive_int(value, name):
    try:
        number = int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a positive integer.") from exc
    if number < 1:
        raise ValueError(f"{name} must be a positive integer.")
    return number


def search_issues(language="", topic="", limit=20, page=1):
    """Return open issues labelled good first issue/help wanted."""
    limit = min(_positive_int(limit, "Limit"), 50)
    page = _positive_int(page, "Page")
    terms = ["is:issue", "is:open", "no:assignee", '(label:"good first issue" OR label:"help wanted")']
    if language:
        terms.append(f"language:{language}")
    if topic:
        terms.append(topic)
    data = _get("/search/issues", {
        "q": " ".join(terms),
        "sort": "updated",
        "order": "desc",
        "per_page": limit,
        "page": page,
    })
    results = []
    for item in data.get("items", []):
        repo_url = item.get("repository_url", "")
        repo_name = "/".join(repo_url.rstrip("/").split("/")[-2:])
        results.append({
            "title": item.get("title", "Untitled issue"),
            "url": item.get("html_url", "#"),
            "number": item.get("number"),
            "repository": repo_name,
            "labels": [label.get("name", "") for label in item.get("labels", [])],
            "comments": item.get("comments", 0),
            "updated_at": item.get("updated_at", ""),
            "body": (item.get("body") or "").strip()[:500],
        })
    # GitHub exposes at most the first 1,000 search results.
    available = min(data.get("total_count", len(results)), 1000)
    return {
        "issues": results,
        "page": page,
        "has_previous": page > 1,
        "has_next": page * limit < available,
    }


def get_repository(full_name):
    if full_name.count("/") != 1 or any(part in ("", ".", "..") for part in full_name.split("/")):
        raise ValueError("Enter a repository in owner/name format.")
    data = _get(f"/repos/{full_name}")
    return {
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
