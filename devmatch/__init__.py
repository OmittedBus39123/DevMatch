import os

from authlib.integrations.flask_client import OAuth
from flask import Flask

from .community import community_bp
from .routes import bp


def create_app(test_config=None):
    app = Flask(__name__)
    is_production = os.environ.get("FLASK_ENV") == "production"
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-change-me"),
        GITHUB_CLIENT_ID=os.environ.get("GITHUB_CLIENT_ID"),
        GITHUB_CLIENT_SECRET=os.environ.get("GITHUB_CLIENT_SECRET"),
        GITHUB_REDIRECT_URI=os.environ.get("GITHUB_REDIRECT_URI"),
        DATABASE_PATH=os.environ.get("DATABASE_PATH", "devmatch.sqlite3"),
        TESTING=False,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=is_production,
    )
    if test_config:
        app.config.update(test_config)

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
