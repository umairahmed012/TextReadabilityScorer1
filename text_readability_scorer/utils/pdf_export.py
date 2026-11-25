"""PDF report generation using ReportLab."""

from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


def format_score(value):
    return "Insufficient text" if value is None else str(value)


def create_pdf_report(analysis, created_at):
    """Build an in-memory PDF report for an analysis."""
    buffer = BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
    )
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="ReportTitle",
        parent=styles["Heading1"],
        alignment=TA_CENTER,
        textColor=colors.HexColor("#145DA0"),
        spaceAfter=12,
    ))

    elements = [
        Paragraph("Text Readability Scorer", styles["ReportTitle"]),
        Paragraph(f"Analysis date: {created_at}", styles["Normal"]),
        Spacer(1, 12),
        Paragraph("Readability Classification", styles["Heading2"]),
        Paragraph(
            f"<b>{analysis['classification']['name']}</b> - "
            f"{analysis['classification']['description']}",
            styles["Normal"],
        ),
        Spacer(1, 10),
        Paragraph("Readability Scores", styles["Heading2"]),
    ]

    score_rows = [
        ["Metric", "Score"],
        ["Flesch Reading Ease", format_score(analysis["scores"]["flesch_reading_ease"])],
        ["Flesch-Kincaid Grade", format_score(analysis["scores"]["flesch_kincaid_grade"])],
        ["Automated Readability Index", format_score(analysis["scores"]["automated_readability_index"])],
        ["Gunning Fog Index", format_score(analysis["scores"]["gunning_fog"])],
        ["SMOG Index", format_score(analysis["scores"]["smog_index"])],
    ]
    table = Table(score_rows, colWidths=[3.2 * inch, 2.2 * inch])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#145DA0")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#EDF4FA")]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    elements.extend([table, Spacer(1, 12), Paragraph("Text Statistics", styles["Heading2"])])

    statistics = analysis["statistics"]
    statistic_rows = [
        ["Statistic", "Value"],
        ["Words", statistics["word_count"]],
        ["Sentences", statistics["sentence_count"]],
        ["Characters", statistics["character_count"]],
        ["Syllables", statistics["syllable_count"]],
        ["Average words per sentence", statistics["average_words_per_sentence"]],
        ["Average syllables per word", statistics["average_syllables_per_word"]],
        ["Average characters per word", statistics["average_characters_per_word"]],
    ]
    stat_table = Table(statistic_rows, colWidths=[3.2 * inch, 2.2 * inch])
    stat_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#145DA0")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#EDF4FA")]),
    ]))
    elements.extend([stat_table, Spacer(1, 12), Paragraph("Improvement Suggestions", styles["Heading2"])])
    for suggestion in analysis["suggestions"]:
        elements.append(Paragraph(f"- {suggestion}", styles["Normal"]))
        elements.append(Spacer(1, 5))

    elements.extend([
        Spacer(1, 12),
        Paragraph("Original Analyzed Text", styles["Heading2"]),
        Paragraph(
            analysis["original_text"].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br/>"),
            styles["Normal"],
        ),
    ])
    document.build(elements)
    buffer.seek(0)
    return buffer
