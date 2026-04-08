from flask import Flask
from config import get_config


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(get_config())

    from app.routes.health import health_bp
    from app.routes.index import index_bp
    from app.routes.notes import notes_bp

    app.register_blueprint(health_bp)
    app.register_blueprint(index_bp)
    app.register_blueprint(notes_bp, url_prefix="/notes")

    return app
