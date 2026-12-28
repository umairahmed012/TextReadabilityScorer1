"""Flask application entry point for ReadEase."""

from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    send_file,
    session,
    url_for,
)

from analyzer import analyze_text
from database import (
    init_db,
    save_analysis,
    get_all_analyses,
    get_analysis,
    delete_analysis,
    clear_all_analyses,
)
from utils.pdf_export import create_pdf_report
from utils.simplifier import simplify_text
from utils.file_extract import extract_text

import os
import uuid

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "local-development-only")
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

try:
    init_db()
except Exception:
    # The app must still start and analyze text even if the history
    # database is unavailable; history features degrade gracefully.
    app.logger.exception("History database unavailable at startup")


def visitor_id():
    """Stable per-visitor ID so history stays private to each browser."""
    if "visitor_id" not in session:
        session["visitor_id"] = uuid.uuid4().hex
        session.permanent = True
    return session["visitor_id"]


def build_result(analysis, record=None):
    """Attach database metadata needed by result and PDF templates."""
    if record:
        return {
            **analysis,
            "id": record["id"],
            "created_at": record["created_at"],
        }
    return analysis


@app.route("/", methods=["GET"])
def index():
    """Display the text input page."""
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    """Validate, analyze, and save submitted text."""
    text = request.form.get("text", "").strip()

    if not text:
        flash("Please enter or paste text before analyzing.", "danger")
        return redirect(url_for("index"))

    if len(text) < 3:
        flash("Please enter at least a few words for a meaningful analysis.", "warning")
        return redirect(url_for("index"))

    analysis = analyze_text(text)
    try:
        analysis_id = save_analysis(analysis, owner_id=visitor_id())
    except Exception:
        # Showing the scores matters more than saving history: never
        # fail the analysis because the database is unavailable. The
        # results page simply has no saved id (and no PDF button).
        app.logger.exception("Could not save analysis to history")
        flash(
            "Text analysis completed, but it could not be saved to history.",
            "warning",
        )
        return render_template("results.html", result=build_result(analysis))

    session["latest_analysis_id"] = analysis_id
    flash("Text analysis completed successfully.", "success")
    return redirect(url_for("results", analysis_id=analysis_id))


@app.route("/results/<int:analysis_id>")
def results(analysis_id):
    """Display a complete analysis dashboard."""
    try:
        record = get_analysis(analysis_id)
    except Exception:
        app.logger.exception("Could not load analysis from history")
        flash(
            "History is temporarily unavailable. Please try analyzing your text again.",
            "warning",
        )
        return redirect(url_for("index"))
    if not record:
        flash("That analysis could not be found.", "danger")
        return redirect(url_for("history"))

    analysis = analyze_text(record["original_text"])
    result = build_result(analysis, record)
    return render_template("results.html", result=result)


@app.route("/simplify", methods=["POST"])
def simplify():
    """Simplify submitted text and compare before/after scores."""
    text = request.form.get("text", "").strip()
    if not text:
        flash("Please enter text before simplifying.", "danger")
        return redirect(url_for("index"))
    simplified, changes = simplify_text(text)
    return render_template(
        "simplify.html",
        original=analyze_text(text),
        simplified_text=simplified,
        simplified=analyze_text(simplified),
        changes=changes,
    )


@app.route("/upload", methods=["POST"])
def upload():
    """Analyze text extracted from an uploaded TXT/PDF/DOCX file."""
    uploaded = request.files.get("document")
    if not uploaded or not uploaded.filename:
        flash("Please choose a .txt, .pdf, or .docx file to upload.", "danger")
        return redirect(url_for("index"))
    try:
        text = extract_text(uploaded.filename, uploaded.read())
    except Exception as error:
        flash(f"Could not read that file: {error}", "danger")
        return redirect(url_for("index"))
    if len(text) < 3:
        flash("No readable text was found in that file.", "warning")
        return redirect(url_for("index"))
    analysis = analyze_text(text)
    try:
        analysis_id = save_analysis(analysis, owner_id=visitor_id())
    except Exception:
        app.logger.exception("Could not save uploaded analysis")
        return render_template("results.html", result=build_result(analysis))
    flash(f"Analyzed uploaded file: {uploaded.filename}", "success")
    return redirect(url_for("results", analysis_id=analysis_id))


@app.route("/pricing")
def pricing():
    """Display proposed pricing plans (free during launch)."""
    return render_template("pricing.html")


@app.route("/compare", methods=["GET", "POST"])
def compare():
    """Compare readability of two texts side by side."""
    if request.method == "POST":
        text_a = request.form.get("text_a", "").strip()
        text_b = request.form.get("text_b", "").strip()
        if not text_a or not text_b:
            flash("Please enter both texts to compare.", "danger")
            return render_template("compare.html", text_a=text_a, text_b=text_b)
        return render_template(
            "compare.html", text_a=text_a, text_b=text_b,
            result_a=analyze_text(text_a), result_b=analyze_text(text_b),
        )
    return render_template("compare.html", text_a="", text_b="")


@app.route("/history")
def history():
    """Display previously saved analyses."""
    try:
        records = get_all_analyses(owner_id=visitor_id())
    except Exception:
        app.logger.exception("Could not load analysis history")
        flash(
            "History is temporarily unavailable. You can still analyze new text.",
            "warning",
        )
        return render_template("history.html", records=[], db_unavailable=True)
    return render_template("history.html", records=records)


@app.route("/history/delete/<int:analysis_id>", methods=["POST"])
def delete_history(analysis_id):
    """Delete one history record."""
    try:
        delete_analysis(analysis_id, owner_id=visitor_id())
    except Exception:
        app.logger.exception("Could not delete analysis from history")
        flash("That analysis could not be deleted right now.", "warning")
        return redirect(url_for("history"))
    flash("Analysis deleted.", "success")
    return redirect(url_for("history"))


@app.route("/history/clear", methods=["POST"])
def clear_history():
    """Clear all saved history."""
    try:
        clear_all_analyses(owner_id=visitor_id())
    except Exception:
        app.logger.exception("Could not clear analysis history")
        flash("History could not be cleared right now.", "warning")
        return redirect(url_for("history"))
    flash("All analysis history was cleared.", "success")
    return redirect(url_for("history"))


@app.route("/about")
def about():
    """Display project and readability formula information."""
    return render_template("about.html")


@app.route("/pdf/<int:analysis_id>")
def download_pdf(analysis_id):
    """Download a PDF report for a saved analysis."""
    try:
        record = get_analysis(analysis_id)
    except Exception:
        app.logger.exception("Could not load analysis for PDF export")
        flash(
            "History is temporarily unavailable, so the PDF could not be generated.",
            "warning",
        )
        return redirect(url_for("index"))
    if not record:
        flash("That PDF report could not be found.", "danger")
        return redirect(url_for("history"))

    analysis = analyze_text(record["original_text"])
    pdf_buffer = create_pdf_report(analysis, record["created_at"])
    return send_file(
        pdf_buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"text-readability-report-{analysis_id}.pdf",
    )


@app.errorhandler(404)
def not_found(error):
    flash("The page you requested could not be found.", "warning")
    return redirect(url_for("index"))


@app.errorhandler(413)
def request_too_large(error):
    flash("The submitted text is too large. Please submit less than 2 MB.", "danger")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
