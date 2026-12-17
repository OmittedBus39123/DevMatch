from flask import Blueprint, jsonify, render_template, request
from .github_api import GitHubAPIError, get_repository, search_issues

bp = Blueprint("main", __name__)


@bp.get("/")
def index():
    return render_template("index.html")


@bp.get("/health")
def health():
    """Lightweight health check for deployment platforms."""
    return jsonify({"status": "ok"})


@bp.get("/api/issues")
def issues():
    try:
        limit = int(request.args.get("limit", "20"))
        page = int(request.args.get("page", "1"))
        if not 1 <= limit <= 50:
            raise ValueError("Limit must be between 1 and 50.")
        if not 1 <= page <= 1000:
            raise ValueError("Page must be between 1 and 1000.")
        result = search_issues(
            language=request.args.get("language", "").strip(),
            topic=request.args.get("topic", "").strip(),
            limit=limit,
            page=page,
        )
        return jsonify(result)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except GitHubAPIError as exc:
        return jsonify({"error": str(exc)}), 502


@bp.get("/api/repository")
def repository():
    name = request.args.get("name", "").strip()
    try:
        return jsonify(get_repository(name))
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except GitHubAPIError as exc:
        return jsonify({"error": str(exc)}), 502
