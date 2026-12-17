import os
from flask import Flask
from .routes import bp


def create_app(test_config=None):
    app = Flask(__name__)
    is_production = os.environ.get("FLASK_ENV") == "production"
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-change-me"),
        TESTING=False,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=is_production,
    )
    if test_config:
        app.config.update(test_config)
    app.register_blueprint(bp)
    return app
