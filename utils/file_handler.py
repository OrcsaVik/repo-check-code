import os
import uuid
import hashlib
from pathlib import Path
from typing import Optional, Tuple
from werkzeug.datastructures import FileStorage


ALLOWED_EXTENSIONS = {".tex"}
ALLOWED_MIME_TYPES = {"text/x-tex", "text/plain", "application/x-tex"}


class FileHandlerError(Exception):
    pass


class FileSizeExceededError(FileHandlerError):
    pass


class InvalidFileTypeError(FileHandlerError):
    pass


def allowed_file(filename: str) -> bool:
    """检查文件扩展名是否允许"""
    return Path(filename).suffix.lower() in ALLOWED_EXTENSIONS


def validate_file_type(file: FileStorage) -> bool:
    """验证文件类型"""
    content_type = file.content_type
    if content_type in ALLOWED_MIME_TYPES:
        return True

    filename = file.filename
    if filename and allowed_file(filename):
        return True

    return False


def generate_secure_filename(original_filename: str) -> str:
    """生成安全的随机文件名"""
    ext = Path(original_filename).suffix.lower()
    unique_id = uuid.uuid4().hex[:12]
    return f"{unique_id}{ext}"


def calculate_file_hash(file_path: Path) -> str:
    """计算文件哈希值"""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()


def save_uploaded_file(
    file: FileStorage,
    upload_folder: str,
    max_size: int = 10485760,
) -> Tuple[str, str]:
    """保存上传的文件

    Returns:
        Tuple of (saved_path, original_filename)
    """
    if file is None or file.filename == "":
        raise FileHandlerError("No file provided")

    if not allowed_file(file.filename):
        raise InvalidFileTypeError(
            f"File type not allowed. Only .tex files are accepted."
        )

    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    file.seek(0)

    if file_size > max_size:
        raise FileSizeExceededError(
            f"File size exceeds maximum allowed size of {max_size} bytes."
        )

    upload_path = Path(upload_folder)
    upload_path.mkdir(parents=True, exist_ok=True)

    secure_filename = generate_secure_filename(file.filename)
    original_filename = file.filename
    save_path = upload_path / secure_filename

    file.save(str(save_path))

    return str(save_path), original_filename


def cleanup_old_files(directory: Path, hours: int = 24) -> int:
    """清理旧文件

    Returns:
        Number of files deleted
    """
    import time

    if not directory.exists():
        return 0

    current_time = time.time()
    cutoff_time = current_time - (hours * 3600)
    deleted_count = 0

    for file_path in directory.iterdir():
        if file_path.is_file():
            file_mtime = file_path.stat().st_mtime
            if file_mtime < cutoff_time:
                try:
                    file_path.unlink()
                    deleted_count += 1
                except OSError:
                    pass

    return deleted_count
