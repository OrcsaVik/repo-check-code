import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Base configuration class"""

    # Flask configuration
    FLASK_ENV = os.environ.get("FLASK_ENV", "production")
    SECRET_KEY = os.environ.get("SECRET_KEY") or "dev-secret-key-change-in-production"

    # File upload configuration
    MAX_CONTENT_LENGTH = int(
        os.environ.get("MAX_CONTENT_LENGTH", 10485760)
    )  # 10MB default
    UPLOAD_FOLDER = os.environ.get("UPLOAD_FOLDER", "static/uploads")
    OUTPUT_FOLDER = os.environ.get("OUTPUT_FOLDER", "static/uploads/pdfs")

    # TeX compilation configuration
    TEX_RUNTIME = int(os.environ.get("TEX_RUNTIME", 60))  # 60 seconds default
    TEX_RUNS = int(os.environ.get("TEX_RUNS", 2))  # Number of XeLaTeX runs
    CLEANUP_HOURS = int(os.environ.get("CLEANUP_HOURS", 24))  # Hours to keep temp files

    # CORS configuration
    CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "*").split(",")

    @staticmethod
    def init_app(app):
        pass


class DevelopmentConfig(Config):
    """Development configuration"""

    DEBUG = True


class ProductionConfig(Config):
    """Production configuration"""

    DEBUG = False


# Configuration dictionary
config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
