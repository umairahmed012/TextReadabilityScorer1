"""Coordinates text processing, readability scores, and suggestions."""

from utils.text_processor import process_text
from utils.readability import calculate_readability
from utils.suggestions import get_suggestions


def classify_flesch(score):
    """Convert a Flesch Reading Ease score into a readable difficulty label."""
    if score is None:
        return {
            "name": "Insufficient text",
            "description": "More text is needed to make a reliable classification.",
            "class": "secondary",
        }

    ranges = [
        (90, "Very Easy", "Easy to read and understood by most readers.", "success"),
        (80, "Easy", "Conversational and easy for a broad audience.", "success"),
        (70, "Fairly Easy", "Plain text that is relatively easy to read.", "info"),
        (60, "Standard", "Suitable for an average adult reader.", "primary"),
        (50, "Fairly Difficult", "May require more attention and a stronger vocabulary.", "warning"),
        (30, "Difficult", "Likely difficult for many general readers.", "danger"),
        (0, "Very Difficult", "Very complex and difficult to understand.", "dark"),
    ]
    for minimum, name, description, css_class in ranges:
        if score >= minimum:
            return {"name": name, "description": description, "class": css_class}
    return {"name": "Very Difficult", "description": "Very complex and difficult to understand.", "class": "dark"}


def analyze_text(text):
    """Analyze text and return a complete result dictionary."""
    statistics = process_text(text)
    scores = calculate_readability(text, statistics)
    classification = classify_flesch(scores["flesch_reading_ease"])
    suggestions = get_suggestions(text, statistics)

    return {
        "original_text": text,
        "statistics": statistics,
        "scores": scores,
        "classification": classification,
        "suggestions": suggestions,
    }
