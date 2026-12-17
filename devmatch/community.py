"""Persistent community features for DevMatch.

The first production-oriented slice uses SQLite. Set DATABASE_PATH to a persistent
volume path when deploying; use a managed database adapter before horizontal scaling.
"""
import hmac
import os
import re
import secrets
import sqlite3
from datetime import datetime, timezone
from functools import wraps
from contextlib import contextmanager

from flask import Blueprint, current_app, jsonify, request, session

community_bp = Blueprint("community", __name__, url_prefix="/api/community")


@contextmanager
def _db():
    path = current_app.config.get("DATABASE_PATH") or os.environ.get("DATABASE_PATH", "devmatch.sqlite3")
    if path != ":memory:":
        parent = os.path.dirname(path)
        if parent:
            os.makedirs(parent, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            github_id INTEGER PRIMARY KEY,
            username TEXT NOT NULL UNIQUE,
            avatar_url TEXT,
            github_url TEXT,
            display_name TEXT NOT NULL DEFAULT '',
            bio TEXT NOT NULL DEFAULT '',
            skills TEXT NOT NULL DEFAULT '',
            interests TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS bookmarks (
            github_id INTEGER NOT NULL REFERENCES users(github_id) ON DELETE CASCADE,
            issue_id TEXT NOT NULL,
            issue_url TEXT NOT NULL,
            title TEXT NOT NULL,
            repository TEXT NOT NULL DEFAULT '',
            payload TEXT NOT NULL DEFAULT '{}',
            created_at TEXT NOT NULL,
            PRIMARY KEY (github_id, issue_id)
        );
        CREATE TABLE IF NOT EXISTS follows (
            github_id INTEGER NOT NULL REFERENCES users(github_id) ON DELETE CASCADE,
            repository TEXT NOT NULL,
            created_at TEXT NOT NULL,
            PRIMARY KEY (github_id, repository)
        );
        CREATE TABLE IF NOT EXISTS discussions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            github_id INTEGER NOT NULL REFERENCES users(github_id) ON DELETE CASCADE,
            username TEXT NOT NULL,
            title TEXT NOT NULL,
            body TEXT NOT NULL,
            topic TEXT NOT NULL DEFAULT 'General',
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS discussion_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            discussion_id INTEGER NOT NULL REFERENCES discussions(id) ON DELETE CASCADE,
            reporter_id INTEGER NOT NULL REFERENCES users(github_id) ON DELETE CASCADE,
            reason TEXT NOT NULL,
            created_at TEXT NOT NULL,
            UNIQUE(discussion_id, reporter_id)
        );
    """)
    try:
        yield connection
        connection.commit()
    finally:
        connection.close()


def _now():
    return datetime.now(timezone.utc).isoformat()


def _user():
    return session.get("devmatch_user")


def _upsert_user(db, user):
    now = _now()
    db.execute("""
        INSERT INTO users (github_id, username, avatar_url, github_url, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(github_id) DO UPDATE SET
          username=excluded.username, avatar_url=excluded.avatar_url,
          github_url=excluded.github_url, updated_at=excluded.updated_at
    """, (int(user["id"]), user["login"], user.get("avatar_url"), user.get("html_url"), now, now))


def _login_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        user = _user()
        if not user:
            return jsonify({"error": "Sign in with GitHub to use this feature."}), 401
        with _db() as db:
            _upsert_user(db, user)
        return fn(*args, **kwargs)
    return wrapped


def _csrf_valid():
    expected = session.get("_community_csrf", "")
    supplied = request.headers.get("X-CSRF-Token", "")
    return bool(expected and supplied and hmac.compare_digest(expected, supplied))


def _csrf_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if not _csrf_valid():
            return jsonify({"error": "Your session token is missing or expired. Refresh the page and try again."}), 400
        return fn(*args, **kwargs)
    return wrapped


def _identity():
    user = _user()
    return int(user["id"]), user["login"]


def _clean(value, limit):
    return re.sub(r"\\s+", " ", str(value or "")).strip()[:limit]


@community_bp.get("/session")
def session_info():
    if "_community_csrf" not in session:
        session["_community_csrf"] = secrets.token_urlsafe(32)
    user = _user()
    return jsonify({
        "signed_in": bool(user),
        "csrf_token": session["_community_csrf"],
        "user": user,
    })


@community_bp.get("/profile")
@_login_required
def get_own_profile():
    github_id, _ = _identity()
    with _db() as db:
        row = db.execute("SELECT * FROM users WHERE github_id=?", (github_id,)).fetchone()
    return jsonify(dict(row))


@community_bp.put("/profile")
@_login_required
@_csrf_required
def update_profile():
    github_id, _ = _identity()
    data = request.get_json(silent=True) or {}
    display_name = _clean(data.get("display_name"), 60)
    bio = _clean(data.get("bio"), 280)
    skills = _clean(data.get("skills"), 400)
    interests = _clean(data.get("interests"), 400)
    with _db() as db:
        db.execute("""UPDATE users SET display_name=?, bio=?, skills=?, interests=?, updated_at=?
                      WHERE github_id=?""",
                   (display_name, bio, skills, interests, _now(), github_id))
        row = db.execute("SELECT * FROM users WHERE github_id=?", (github_id,)).fetchone()
    return jsonify(dict(row))


@community_bp.get("/profiles/<username>")
def public_profile(username):
    with _db() as db:
        row = db.execute("SELECT github_id, username, avatar_url, github_url, display_name, bio, skills, interests, created_at FROM users WHERE username=? COLLATE NOCASE",
                         (username,)).fetchone()
        if not row:
            return jsonify({"error": "Profile not found."}), 404
        counts = {
            "saved_issues": db.execute("SELECT COUNT(*) FROM bookmarks WHERE github_id=?", (row["github_id"],)).fetchone()[0],
            "followed_repositories": db.execute("SELECT COUNT(*) FROM follows WHERE github_id=?", (row["github_id"],)).fetchone()[0],
            "discussions": db.execute("SELECT COUNT(*) FROM discussions WHERE github_id=?", (row["github_id"],)).fetchone()[0],
        }
    return jsonify({"profile": dict(row), "activity": counts})


@community_bp.route("/bookmarks", methods=["GET", "POST"])
@_login_required
def bookmarks():
    github_id, _ = _identity()
    if request.method == "GET":
        with _db() as db:
            rows = db.execute("SELECT issue_id, issue_url, title, repository, payload, created_at FROM bookmarks WHERE github_id=? ORDER BY created_at DESC", (github_id,)).fetchall()
        import json
        return jsonify({"bookmarks": [{**dict(row), "issue": json.loads(row["payload"])} for row in rows]})
    if not _csrf_valid():
        return jsonify({"error": "Your session token is missing or expired."}), 400
    data = request.get_json(silent=True) or {}
    issue_id = _clean(data.get("issue_id"), 180)
    issue_url = _clean(data.get("issue_url"), 500)
    title = _clean(data.get("title"), 240)
    repository = _clean(data.get("repository"), 180)
    if not issue_id or not issue_url.startswith("https://github.com/") or not title:
        return jsonify({"error": "A valid GitHub issue URL, title, and issue ID are required."}), 400
    import json
    with _db() as db:
        db.execute("""INSERT INTO bookmarks (github_id, issue_id, issue_url, title, repository, payload, created_at)
                      VALUES (?, ?, ?, ?, ?, ?, ?)
                      ON CONFLICT(github_id, issue_id) DO UPDATE SET
                      issue_url=excluded.issue_url, title=excluded.title, repository=excluded.repository, payload=excluded.payload""",
                   (github_id, issue_id, issue_url, title, repository, json.dumps(data.get("issue") or {}), _now()))
    return jsonify({"saved": True, "issue_id": issue_id}), 201


@community_bp.delete("/bookmarks/<path:issue_id>")
@_login_required
@_csrf_required
def delete_bookmark(issue_id):
    github_id, _ = _identity()
    with _db() as db:
        db.execute("DELETE FROM bookmarks WHERE github_id=? AND issue_id=?", (github_id, issue_id))
    return jsonify({"saved": False})


@community_bp.route("/follows", methods=["GET", "POST"])
@_login_required
def follows():
    github_id, _ = _identity()
    if request.method == "GET":
        with _db() as db:
            rows = db.execute("SELECT repository, created_at FROM follows WHERE github_id=? ORDER BY created_at DESC", (github_id,)).fetchall()
        return jsonify({"repositories": [dict(row) for row in rows]})
    if not _csrf_valid():
        return jsonify({"error": "Your session token is missing or expired."}), 400
    repository = _clean((request.get_json(silent=True) or {}).get("repository"), 180)
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
        return jsonify({"error": "Use the owner/repository format."}), 400
    with _db() as db:
        db.execute("INSERT OR IGNORE INTO follows (github_id, repository, created_at) VALUES (?, ?, ?)",
                   (github_id, repository, _now()))
    return jsonify({"following": True, "repository": repository}), 201


@community_bp.delete("/follows/<path:repository>")
@_login_required
@_csrf_required
def unfollow_repository(repository):
    github_id, _ = _identity()
    with _db() as db:
        db.execute("DELETE FROM follows WHERE github_id=? AND repository=?", (github_id, repository))
    return jsonify({"following": False})


@community_bp.route("/discussions", methods=["GET", "POST"])
def discussions():
    if request.method == "GET":
        with _db() as db:
            rows = db.execute("""SELECT d.id, d.username, d.title, d.body, d.topic, d.created_at,
                                 u.avatar_url, u.github_url
                                 FROM discussions d JOIN users u ON u.github_id=d.github_id
                                 ORDER BY d.created_at DESC LIMIT 100""").fetchall()
        return jsonify({"discussions": [dict(row) for row in rows]})
    if not _user():
        return jsonify({"error": "Sign in with GitHub to start a discussion."}), 401
    if not _csrf_valid():
        return jsonify({"error": "Your session token is missing or expired."}), 400
    github_id, username = _identity()
    with _db() as db:
        _upsert_user(db, _user())
    data = request.get_json(silent=True) or {}
    title = _clean(data.get("title"), 120)
    body = str(data.get("body") or "").strip()[:5000]
    topic = _clean(data.get("topic"), 40) or "General"
    if len(title) < 5 or len(body) < 20:
        return jsonify({"error": "Titles need 5 characters and discussion posts need at least 20."}), 400
    with _db() as db:
        cursor = db.execute("INSERT INTO discussions (github_id, username, title, body, topic, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                            (github_id, username, title, body, topic, _now()))
        discussion_id = cursor.lastrowid
    return jsonify({"id": discussion_id, "username": username, "title": title, "body": body, "topic": topic}), 201


@community_bp.post("/discussions/<int:discussion_id>/report")
@_login_required
@_csrf_required
def report_discussion(discussion_id):
    github_id, _ = _identity()
    reason = _clean((request.get_json(silent=True) or {}).get("reason"), 300)
    if len(reason) < 5:
        return jsonify({"error": "Please provide a short reason for the report."}), 400
    with _db() as db:
        exists = db.execute("SELECT id FROM discussions WHERE id=?", (discussion_id,)).fetchone()
        if not exists:
            return jsonify({"error": "Discussion not found."}), 404
        try:
            db.execute("INSERT INTO discussion_reports (discussion_id, reporter_id, reason, created_at) VALUES (?, ?, ?, ?)",
                       (discussion_id, github_id, reason, _now()))
        except sqlite3.IntegrityError:
            return jsonify({"error": "You have already reported this discussion."}), 409
    return jsonify({"reported": True}), 201


@community_bp.get("/achievements")
@_login_required
def achievements():
    github_id, _ = _identity()
    with _db() as db:
        saved = db.execute("SELECT COUNT(*) FROM bookmarks WHERE github_id=?", (github_id,)).fetchone()[0]
        follows_count = db.execute("SELECT COUNT(*) FROM follows WHERE github_id=?", (github_id,)).fetchone()[0]
        posts = db.execute("SELECT COUNT(*) FROM discussions WHERE github_id=?", (github_id,)).fetchone()[0]
    items = [
        {"id": "curator", "name": "Opportunity Curator", "description": "Save 5 open-source issues.", "progress": min(saved, 5), "target": 5, "unlocked": saved >= 5},
        {"id": "scout", "name": "Project Scout", "description": "Follow 3 repositories.", "progress": min(follows_count, 3), "target": 3, "unlocked": follows_count >= 3},
        {"id": "voice", "name": "Community Voice", "description": "Start 1 community discussion.", "progress": min(posts, 1), "target": 1, "unlocked": posts >= 1},
    ]
    return jsonify({"achievements": items, "unlocked": sum(item["unlocked"] for item in items)})


@community_bp.get("/analytics")
def community_analytics():
    with _db() as db:
        users = db.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        bookmarks_count = db.execute("SELECT COUNT(*) FROM bookmarks").fetchone()[0]
        followed = db.execute("SELECT COUNT(*) FROM follows").fetchone()[0]
        discussions_count = db.execute("SELECT COUNT(*) FROM discussions").fetchone()[0]
    return jsonify({"registered_contributors": users, "issues_saved": bookmarks_count,
                    "repository_follows": followed, "discussions": discussions_count,
                    "note": "Counts include DevMatch activity only, not contributions on GitHub."})
