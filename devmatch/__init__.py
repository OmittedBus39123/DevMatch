from flask import Flask
from .routes import bp


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(SECRET_KEY="dev-only-change-me", TESTING=False)
    if test_config:
        app.config.update(test_config)
    app.register_blueprint(bp)
    return app
