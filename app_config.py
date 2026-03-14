"""
Flask 配置文件
使用环境变量进行配置管理
"""

import os
from pathlib import Path


class Config:
    """基础配置类"""

    # Flask 环境配置
    FLASK_ENV = os.getenv("FLASK_ENV", "production")
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")

    # 文件上传配置
    MAX_CONTENT_LENGTH = int(os.getenv("MAX_CONTENT_LENGTH", 10485760))  # 10MB
    UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", "static/uploads")
    OUTPUT_FOLDER = os.getenv("OUTPUT_FOLDER", "static/uploads/pdfs")

    # TeX 转换配置
    TEX_RUNTIME = int(os.getenv("TEX_RUNTIME", 60))  # 超时秒数
    TEX_RUNS = int(os.getenv("TEX_RUNS", 2))  # 编译次数

    # 清理配置
    CLEANUP_HOURS = int(os.getenv("CLEANUP_HOURS", 24))  # 文件保留小时数

    # CORS 配置
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*")

    @classmethod
    def init_app(cls, app):
        """初始化应用配置"""
        # 确保上传目录存在
        Path(cls.UPLOAD_FOLDER).mkdir(parents=True, exist_ok=True)
        Path(cls.OUTPUT_FOLDER).mkdir(parents=True, exist_ok=True)


class DevelopmentConfig(Config):
    """开发环境配置"""

    DEBUG = True
    FLASK_ENV = "development"


class ProductionConfig(Config):
    """生产环境配置"""

    DEBUG = False
    FLASK_ENV = "production"


# 配置字典
config_by_name = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": ProductionConfig,
}


def get_config(env=None):
    """获取配置类"""
    if env is None:
        env = os.getenv("FLASK_ENV", "production")
    return config_by_name.get(env, ProductionConfig)
