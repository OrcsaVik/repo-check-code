"""
XeLaTeX 转换服务模块
将 TeX 文档转换为 PDF 格式
"""

import subprocess
import shutil
import tempfile
from pathlib import Path
from typing import Optional, Dict, Any
import logging

from app_config import Config

logger = logging.getLogger(__name__)


class TexConversionError(Exception):
    """TeX 转换失败异常"""

    def __init__(self, message: str, stdout: str = "", stderr: str = ""):
        super().__init__(message)
        self.stdout = stdout
        self.stderr = stderr


class XeLaTeXNotFoundError(Exception):
    """XeLaTeX 未找到异常"""

    pass


def check_xelatex_available() -> bool:
    """检查系统 XeLaTeX 是否可用"""
    try:
        result = subprocess.run(
            ["xelatex", "--version"], capture_output=True, text=True, timeout=10
        )
        return result.returncode == 0
    except (subprocess.SubprocessError, FileNotFoundError):
        return False


def get_xelatex_version() -> Optional[str]:
    """获取 XeLaTeX 版本信息"""
    try:
        result = subprocess.run(
            ["xelatex", "--version"], capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0:
            return result.stdout.strip().split("\n")[0]
    except (subprocess.SubprocessError, FileNotFoundError):
        pass
    return None


def cleanup_intermediate_files(directory: Path, base_name: str) -> None:
    """清理 XeLaTeX 生成的中间文件"""
    intermediate_extensions = [
        ".aux",
        ".log",
        ".toc",
        ".bbl",
        ".blg",
        ".out",
        ".synctex.gz",
        ".nav",
        ".snm",
        ".vrb",
        ".xdv",
        ".run.xml",
    ]
    for ext in intermediate_extensions:
        file_path = directory / f"{base_name}{ext}"
        try:
            if file_path.exists():
                file_path.unlink()
                logger.debug(f"Cleaned up: {file_path}")
        except OSError as e:
            logger.warning(f"Failed to clean up {file_path}: {e}")


def validate_tex_file(file_path: Path) -> bool:
    """验证 TeX 文件的有效性"""
    if not file_path.exists() or not file_path.is_file():
        return False
    if file_path.suffix.lower() != ".tex":
        return False
    if file_path.stat().st_size == 0:
        return False
    return True


def convert_tex_to_pdf(
    input_path: str,
    output_dir: Optional[str] = None,
    runs: Optional[int] = None,
    timeout: Optional[int] = None,
    output_name: Optional[str] = None,
    cleanup: bool = True,
) -> Dict[str, Any]:
    """将 TeX 文档转换为 PDF 格式"""
    input_file = Path(input_path)

    if output_dir is None:
        output_dir = Config.OUTPUT_FOLDER
    output_directory = Path(output_dir)
    if runs is None:
        runs = Config.TEX_RUNS
    if timeout is None:
        timeout = Config.TEX_RUNTIME

    if not check_xelatex_available():
        raise XeLaTeXNotFoundError(
            "XeLaTeX is not installed or not found in PATH. "
            "Please install TeX Live or MiKTeX."
        )

    if not validate_tex_file(input_file):
        raise TexConversionError(
            f"Invalid TeX file: {input_path}. "
            "File must exist, be non-empty, and have .tex extension."
        )

    output_directory.mkdir(parents=True, exist_ok=True)

    if output_name:
        output_filename = output_name
        if not output_filename.endswith(".pdf"):
            output_filename += ".pdf"
    else:
        output_filename = input_file.stem + ".pdf"

    output_pdf_path = output_directory / output_filename

    with tempfile.TemporaryDirectory(prefix="tex2pdf_") as temp_dir:
        temp_path = Path(temp_dir)
        temp_input = temp_path / "main.tex"
        shutil.copy2(input_file, temp_input)

        input_dir = input_file.parent
        if input_dir.exists():
            for other_file in input_dir.iterdir():
                if other_file.is_file() and other_file.suffix in [
                    ".cls",
                    ".sty",
                    ".bib",
                ]:
                    shutil.copy2(other_file, temp_path / other_file.name)

        logger.info(f"Starting XeLaTeX conversion: {input_file.name}")

        last_stdout = ""
        last_stderr = ""

        for run in range(1, runs + 1):
            logger.info(f"XeLaTeX run {run}/{runs}")

            try:
                cmd = [
                    "xelatex",
                    "-interaction=nonstopmode",
                    "-output-directory",
                    str(temp_path),
                    "-jobname",
                    "main",
                    str(temp_input),
                ]

                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                    cwd=str(temp_path),
                )

                last_stdout = result.stdout
                last_stderr = result.stderr

                if result.returncode != 0:
                    logger.warning(
                        f"XeLaTeX run {run} returned non-zero: {result.returncode}"
                    )
                    if "Fatal error" in result.stderr or "Error" in result.stderr:
                        raise TexConversionError(
                            "XeLaTeX compilation failed",
                            stdout=result.stdout,
                            stderr=result.stderr,
                        )

            except subprocess.TimeoutExpired:
                raise TexConversionError(
                    f"XeLaTeX compilation timed out after {timeout} seconds",
                    stdout=last_stdout,
                    stderr=last_stderr,
                )
            except subprocess.SubprocessError as e:
                raise TexConversionError(
                    f"Subprocess error: {str(e)}",
                    stdout=last_stdout,
                    stderr=last_stderr,
                )

        temp_pdf = temp_path / "main.pdf"

        if not temp_pdf.exists():
            log_file = temp_path / "main.log"
            error_msg = "PDF file was not generated"

            if log_file.exists():
                with open(log_file, "r", encoding="utf-8", errors="ignore") as f:
                    log_content = f.read()
                    if "Error" in log_content:
                        lines = log_content.split("\n")
                        errors = [l for l in lines if "Error" in l or "!" in l]
                        if errors:
                            error_msg = "\n".join(errors[:5])

            raise TexConversionError(error_msg, stdout=last_stdout, stderr=last_stderr)

        shutil.move(str(temp_pdf), str(output_pdf_path))
        logger.info(f"PDF generated successfully: {output_pdf_path}")

        if cleanup:
            cleanup_intermediate_files(temp_path, "main")

        return {
            "success": True,
            "pdf_path": str(output_pdf_path),
            "output_name": output_filename,
            "stdout": last_stdout,
            "stderr": last_stderr,
        }


def convert_tex_to_pdf_simple(input_path: str, output_dir: Optional[str] = None) -> str:
    """简化的 TeX 转 PDF 转换函数，返回 PDF 路径"""
    result = convert_tex_to_pdf(input_path=input_path, output_dir=output_dir)

    if result["success"]:
        return result["pdf_path"]
    else:
        raise TexConversionError(result.get("error", "Unknown error"))
