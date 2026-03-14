import os
import uuid
import logging
from datetime import datetime, timedelta
from flask import Blueprint, request, jsonify, send_file, current_app

from services.tex_converter import (
    convert_tex_to_pdf,
    check_xelatex_available,
    get_xelatex_version,
    TexConversionError,
    XeLaTeXNotFoundError,
)
from utils.file_handler import (
    save_uploaded_file,
    FileHandlerError,
    FileSizeExceededError,
    InvalidFileTypeError,
)

logger = logging.getLogger(__name__)

api_bp = Blueprint("api", __name__, url_prefix="/api/v1")


jobs = {}


@api_bp.route("/health", methods=["GET"])
def health_check():
    """健康检查接口"""
    xelatex_available = check_xelatex_available()
    xelatex_version = get_xelatex_version() if xelatex_available else None

    return jsonify(
        {
            "status": "healthy" if xelatex_available else "degraded",
            "version": "1.0.0",
            "xelatex_available": xelatex_available,
            "xelatex_version": xelatex_version,
        }
    )


@api_bp.route("/convert", methods=["POST"])
def convert():
    """TeX 转 PDF 转换接口"""
    if "file" not in request.files:
        return jsonify(
            {"success": False, "error": "NO_FILE", "message": "No file provided"}
        ), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify(
            {"success": False, "error": "EMPTY_FILENAME", "message": "No file selected"}
        ), 400

    options = request.form.get("options")
    runs = None
    timeout = None
    output_name = None

    if options:
        import json

        try:
            opts = json.loads(options)
            runs = opts.get("runs")
            timeout = opts.get("timeout")
            output_name = opts.get("output_name")
        except json.JSONDecodeError:
            pass

    job_id = uuid.uuid4().hex[:12]

    try:
        upload_folder = current_app.config.get("UPLOAD_FOLDER", "static/uploads")
        saved_path, original_filename = save_uploaded_file(
            file,
            upload_folder,
            max_size=current_app.config.get("MAX_CONTENT_LENGTH", 10485760),
        )

        output_folder = current_app.config.get("OUTPUT_FOLDER", "static/uploads/pdfs")

        result = convert_tex_to_pdf(
            input_path=saved_path,
            output_dir=output_folder,
            runs=runs,
            timeout=timeout,
            output_name=output_name,
            cleanup=True,
        )

        jobs[job_id] = {
            "status": "completed",
            "job_id": job_id,
            "pdf_path": result["pdf_path"],
            "output_name": result["output_name"],
            "original_filename": original_filename,
            "created_at": datetime.now().isoformat(),
        }

        expires_at = datetime.now() + timedelta(
            hours=current_app.config.get("CLEANUP_HOURS", 24)
        )

        return jsonify(
            {
                "success": True,
                "job_id": job_id,
                "message": "Conversion completed successfully",
                "download_url": f"/api/v1/download/{job_id}",
                "expires_at": expires_at.isoformat(),
            }
        )

    except (FileSizeExceededError, InvalidFileTypeError) as e:
        return jsonify(
            {
                "success": False,
                "error": type(e).__name__.replace("Error", "").upper(),
                "message": str(e),
            }
        ), 400

    except XeLaTeXNotFoundError as e:
        logger.error(f"XeLaTeX not found: {e}")
        return jsonify(
            {
                "success": False,
                "error": "XELATEX_NOT_FOUND",
                "message": "XeLaTeX is not installed on the server",
            }
        ), 500

    except TexConversionError as e:
        logger.error(f"TeX conversion failed: {e}")
        jobs[job_id] = {
            "status": "failed",
            "job_id": job_id,
            "error": str(e),
            "stdout": e.stdout,
            "stderr": e.stderr,
            "created_at": datetime.now().isoformat(),
        }
        return jsonify(
            {
                "success": False,
                "error": "CONVERSION_FAILED",
                "message": str(e),
                "job_id": job_id,
            }
        ), 500

    except Exception as e:
        logger.exception(f"Unexpected error: {e}")
        return jsonify(
            {
                "success": False,
                "error": "INTERNAL_ERROR",
                "message": "An unexpected error occurred",
            }
        ), 500


@api_bp.route("/status/<job_id>", methods=["GET"])
def get_status(job_id):
    """获取转换任务状态"""
    job = jobs.get(job_id)

    if not job:
        return jsonify(
            {"success": False, "error": "JOB_NOT_FOUND", "message": "Job not found"}
        ), 404

    response = {
        "job_id": job_id,
        "status": job["status"],
    }

    if job["status"] == "completed":
        response["pdf_path"] = job["pdf_path"]
        response["output_name"] = job["output_name"]
        response["message"] = "Conversion successful"
    elif job["status"] == "failed":
        response["error"] = job.get("error", "Unknown error")
        response["message"] = "Conversion failed"

    return jsonify(response)


@api_bp.route("/download/<job_id>", methods=["GET"])
def download(job_id):
    """下载转换后的 PDF 文件"""
    job = jobs.get(job_id)

    if not job:
        return jsonify(
            {"success": False, "error": "JOB_NOT_FOUND", "message": "Job not found"}
        ), 404

    if job["status"] != "completed":
        return jsonify(
            {
                "success": False,
                "error": "JOB_NOT_COMPLETED",
                "message": "Job is not completed yet",
            }
        ), 400

    pdf_path = job["pdf_path"]

    if not os.path.exists(pdf_path):
        return jsonify(
            {
                "success": False,
                "error": "FILE_NOT_FOUND",
                "message": "PDF file not found",
            }
        ), 404

    return send_file(
        pdf_path,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=job["output_name"],
    )
