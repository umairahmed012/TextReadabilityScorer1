"""Flask application entry point for Text Readability Scorer."""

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

import os

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "local-development-only")
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024

init_db()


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
    analysis_id = save_analysis(analysis)
    session["latest_analysis_id"] = analysis_id
    flash("Text analysis completed successfully.", "success")
    return redirect(url_for("results", analysis_id=analysis_id))


@app.route("/results/<int:analysis_id>")
def results(analysis_id):
    """Display a complete analysis dashboard."""
    record = get_analysis(analysis_id)
    if not record:
        flash("That analysis could not be found.", "danger")
        return redirect(url_for("history"))

    analysis = analyze_text(record["original_text"])
    result = build_result(analysis, record)
    return render_template("results.html", result=result)


@app.route("/history")
def history():
    """Display previously saved analyses."""
    records = get_all_analyses()
    return render_template("history.html", records=records)


@app.route("/history/delete/<int:analysis_id>", methods=["POST"])
def delete_history(analysis_id):
    """Delete one history record."""
    delete_analysis(analysis_id)
    flash("Analysis deleted.", "success")
    return redirect(url_for("history"))


@app.route("/history/clear", methods=["POST"])
def clear_history():
    """Clear all saved history."""
    clear_all_analyses()
    flash("All analysis history was cleared.", "success")
    return redirect(url_for("history"))


@app.route("/about")
def about():
    """Display project and readability formula information."""
    return render_template("about.html")


@app.route("/pdf/<int:analysis_id>")
def download_pdf(analysis_id):
    """Download a PDF report for a saved analysis."""
    record = get_analysis(analysis_id)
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
