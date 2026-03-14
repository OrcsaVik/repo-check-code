import os
from flask import Flask
from flask_cors import CORS

from app_config import get_config
from utils.logger import logger
from routes.api import api_bp
from routes.pages import pages_bp


def create_app(config_name: str = None):
    """Flask 应用工厂函数"""
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "development")

    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
    )

    config_class = get_config(config_name)
    app.config.from_object(config_class)

    cors_origins = app.config.get("CORS_ORIGINS", "*")
    if isinstance(cors_origins, str):
        cors_origins = [cors_origins] if cors_origins != "*" else "*"
    CORS(app, origins=cors_origins)

    os.makedirs(app.config.get("UPLOAD_FOLDER", "static/uploads"), exist_ok=True)
    os.makedirs(app.config.get("OUTPUT_FOLDER", "static/uploads/pdfs"), exist_ok=True)

    app.register_blueprint(api_bp)
    app.register_blueprint(pages_bp)

    logger.info(f"Flask app created with config: {config_name}")

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
