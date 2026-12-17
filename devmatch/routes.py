from flask import Blueprint, jsonify, render_template, request
from .github_api import GitHubAPIError, get_repository, search_issues

bp = Blueprint("main", __name__)


@bp.get("/")
def index():
    return render_template("index.html")


@bp.get("/api/issues")
def issues():
    try:
        results = search_issues(
            language=request.args.get("language", "").strip(),
            topic=request.args.get("topic", "").strip(),
            limit=request.args.get("limit", 20),
        )
        return jsonify({"issues": results, "count": len(results)})
    except (GitHubAPIError, ValueError) as exc:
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
