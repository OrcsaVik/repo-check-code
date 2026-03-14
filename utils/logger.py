import logging
import sys
from pathlib import Path


def setup_logger(name: str = "tex2pdf", level: int = logging.INFO) -> logging.Logger:
    """配置日志记录器"""
    logger = logging.getLogger(name)

    if logger.handlers:
        return logger

    logger.setLevel(level)

    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    log_dir = Path("logs")
    if log_dir.exists() or _can_create_log_dir():
        try:
            log_dir.mkdir(parents=True, exist_ok=True)
            file_handler = logging.FileHandler(log_dir / "tex2pdf.log")
            file_handler.setLevel(level)
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        except (OSError, PermissionError):
            pass

    return logger


def _can_create_log_dir() -> bool:
    """检查是否可以创建日志目录"""
    try:
        Path("logs").mkdir(parents=True, exist_ok=True)
        return True
    except (OSError, PermissionError):
        return False


logger = setup_logger()
