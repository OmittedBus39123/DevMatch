import hmac
import secrets

from flask import (
    Blueprint,
    current_app,
    jsonify,
    make_response,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from .github_api import GitHubAPIError, get_repository, search_issues

bp = Blueprint("main", __name__)


@bp.app_context_processor
def inject_auth_state():
    if "_logout_csrf" not in session:
        session["_logout_csrf"] = secrets.token_urlsafe(32)
    return {"current_user": session.get("devmatch_user"), "logout_csrf": session["_logout_csrf"]}


@bp.get("/")
def index():
    return render_template("index.html")


@bp.get("/login")
def login():
    if session.get("devmatch_user"):
        return redirect(url_for("main.index"))
    if not current_app.config.get("GITHUB_CLIENT_ID") or not current_app.config.get(
        "GITHUB_CLIENT_SECRET"
    ):
        return make_response(
            "GitHub sign-in is not configured yet. The site administrator must set "
            "GITHUB_CLIENT_ID and GITHUB_CLIENT_SECRET.",
            503,
        )
    callback = current_app.config.get("GITHUB_REDIRECT_URI") or url_for(
        "main.github_callback", _external=True
    )
    return current_app.extensions["oauth"].github.authorize_redirect(callback)


@bp.get("/auth/github/callback")
def github_callback():
    if not current_app.config.get("GITHUB_CLIENT_ID") or not current_app.config.get(
        "GITHUB_CLIENT_SECRET"
    ):
        return make_response("GitHub sign-in is not configured.", 503)
    try:
        client = current_app.extensions["oauth"].github
        token = client.authorize_access_token()
        profile = client.get("user", token=token).json()
    except Exception:
        current_app.logger.exception("GitHub OAuth sign-in failed")
        return make_response("GitHub sign-in could not be completed. Please try again.", 400)

    if not isinstance(profile, dict) or not profile.get("id") or not profile.get("login"):
        return make_response("GitHub did not return a valid account profile.", 400)

    session.clear()
    session["devmatch_user"] = {
        "id": profile["id"],
        "login": profile["login"],
        "avatar_url": profile.get("avatar_url"),
        "html_url": profile.get("html_url"),
    }
    return redirect(url_for("main.index"))


@bp.post("/logout")
def logout():
    supplied = request.form.get("csrf_token", "")
    expected = session.get("_logout_csrf", "")
    if not expected or not hmac.compare_digest(supplied, expected):
        return make_response("Invalid logout request. Refresh the page and try again.", 400)
    session.clear()
    return redirect(url_for("main.index"))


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


@bp.get("/robots.txt")
def robots():
    return (
        "User-agent: *\nAllow: /\nDisallow: /api/\nDisallow: /auth/\nDisallow: /login\n",
        200,
        {"Content-Type": "text/plain"},
    )
