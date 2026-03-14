from flask import Blueprint, render_template, request, redirect, url_for, flash

pages_bp = Blueprint("pages", __name__)


@pages_bp.route("/")
def index():
    """首页 - 文件上传页面"""
    return render_template("index.html")


@pages_bp.route("/result")
def result():
    """结果页面"""
    job_id = request.args.get("job_id")
    success = request.args.get("success", "true").lower() == "true"
    error = request.args.get("error", "")

    if not job_id:
        flash("No job ID provided", "error")
        return redirect(url_for("pages.index"))

    return render_template("result.html", job_id=job_id, success=success, error=error)
