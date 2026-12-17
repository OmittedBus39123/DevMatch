import os
import secrets

from authlib.integrations.flask_client import OAuth
from flask import Flask

from .network import bp as community_bp
from .routes import bp


def create_app(test_config=None):
    app = Flask(__name__)
    is_production = os.environ.get("FLASK_ENV") == "production"
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY")
        or (None if is_production else secrets.token_hex(32)),
        GITHUB_CLIENT_ID=os.environ.get("GITHUB_CLIENT_ID"),
        GITHUB_CLIENT_SECRET=os.environ.get("GITHUB_CLIENT_SECRET"),
        GITHUB_REDIRECT_URI=os.environ.get("GITHUB_REDIRECT_URI")
        or (
            os.environ["RENDER_EXTERNAL_URL"].rstrip("/") + "/auth/github/callback"
            if os.getenv("RENDER_EXTERNAL_URL")
            else None
        ),
        DATABASE_PATH=os.environ.get("DATABASE_PATH", "devmatch.sqlite3"),
        DATABASE_URL=os.getenv("DATABASE_URL"),
        MODERATOR_IDS=os.getenv("MODERATOR_IDS", ""),
        OPENAI_API_KEY=os.getenv("OPENAI_API_KEY"),
        OPENAI_MODEL=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
        MAX_CONTENT_LENGTH=65536,
        TESTING=False,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=is_production,
    )
    if test_config:
        if test_config.get("TESTING"):
            app.config.update(
                DATABASE_URL=None,
                OPENAI_API_KEY=None,
                MODERATOR_IDS="",
                GITHUB_CLIENT_ID=None,
                GITHUB_CLIENT_SECRET=None,
            )
        app.config.update(test_config)

    if is_production and (not app.config["SECRET_KEY"] or len(app.config["SECRET_KEY"]) < 32):
        raise RuntimeError("Set SECRET_KEY for production")

    @app.after_request
    def secure(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' https://avatars.githubusercontent.com; frame-ancestors 'none'; base-uri 'none'"
        )
        if response.mimetype != "text/css":
            response.headers["Cache-Control"] = "private, no-store"
        return response

    oauth = OAuth(app)
    oauth.register(
        name="github",
        client_id=app.config.get("GITHUB_CLIENT_ID"),
        client_secret=app.config.get("GITHUB_CLIENT_SECRET"),
        access_token_url="https://github.com/login/oauth/access_token",
        authorize_url="https://github.com/login/oauth/authorize",
        api_base_url="https://api.github.com/",
        client_kwargs={"scope": "read:user"},
    )
    app.extensions["oauth"] = oauth
    app.register_blueprint(bp)
    app.register_blueprint(community_bp)
    return app
