"""Coordinates text processing, readability scores, and suggestions."""

import re
from collections import Counter

from utils.nltk_resources import tokenize_sentences, tokenize_words
from utils.text_processor import process_text, _fallback_syllable_count
from utils.readability import calculate_readability
from utils.suggestions import get_suggestions
from utils.ml_model import predict_difficulty
from utils.language import detect_language, urdu_readability
from utils.cefr import cefr_level, vocabulary_profile
from utils.insights import extract_keywords, summarize, tone_and_sentiment
from utils.text_processor import _fallback_syllable_count as _syllables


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


def audience_verdict(score):
    """Translate a Flesch score into who can comfortably read the text."""
    if score is None:
        return {"label": "Not enough text", "icon": "bi-question-circle",
                "description": "Add a longer passage to see who this text suits."}
    if score >= 80:
        return {"label": "School students & everyone", "icon": "bi-emoji-smile",
                "description": "Very accessible. Almost any reader can follow this easily."}
    if score >= 60:
        return {"label": "General public", "icon": "bi-people",
                "description": "Plain, clear writing suitable for a broad audience."}
    if score >= 50:
        return {"label": "High-school & above", "icon": "bi-mortarboard",
                "description": "Readable, but younger or casual readers may slow down."}
    if score >= 30:
        return {"label": "University level", "icon": "bi-book",
                "description": "Dense writing. Best for educated, motivated readers."}
    return {"label": "Experts only", "icon": "bi-award",
            "description": "Very complex. Consider simplifying for a wider audience."}


def _is_difficult(word):
    cleaned = re.sub(r"[^A-Za-z]", "", word)
    return len(cleaned) >= 9 or _fallback_syllable_count(cleaned) >= 3


def highlight_text(text):
    """Split text into sentences/words, flagging hard words & long sentences."""
    sentences = []
    difficult = Counter()
    for sentence in tokenize_sentences(text.strip()):
        tokens = tokenize_words(sentence)
        word_tokens = [t for t in tokens if re.search(r"[A-Za-z0-9]", t)]
        parts = []
        for token in tokens:
            hard = bool(re.search(r"[A-Za-z]", token)) and _is_difficult(token)
            if hard:
                difficult[re.sub(r"[^A-Za-z'-]", "", token).lower()] += 1
            parts.append({"text": token, "difficult": hard})
        sentences.append({"parts": parts, "long": len(word_tokens) > 20})
    top = [{"word": w, "count": c} for w, c in difficult.most_common(12) if w]
    return sentences, top


def sentence_heatmap(text):
    """Score each sentence green/yellow/red by estimated difficulty."""
    heatmap = []
    for sentence in tokenize_sentences(text.strip()):
        words = [w for w in tokenize_words(sentence) if re.search(r"[A-Za-z0-9\u0600-\u06ff]", w)]
        if not words:
            continue
        syllables = sum(_syllables(w) for w in words)
        # Per-sentence Flesch-style estimate (sentence length + syllables).
        score = 206.835 - 1.015 * len(words) - 84.6 * (syllables / len(words))
        level = "easy" if score >= 60 else "medium" if score >= 35 else "hard"
        heatmap.append({"text": sentence.strip(), "level": level,
                        "score": round(score, 1), "words": len(words)})
    return heatmap


def analyze_text(text):
    """Analyze text and return a complete result dictionary."""
    statistics = process_text(text)
    scores = calculate_readability(text, statistics)
    classification = classify_flesch(scores["flesch_reading_ease"])
    suggestions = get_suggestions(text, statistics)
    highlighted_sentences, difficult_words = highlight_text(text)

    return {
        "original_text": text,
        "statistics": statistics,
        "scores": scores,
        "classification": classification,
        "suggestions": suggestions,
        "audience": audience_verdict(scores["flesch_reading_ease"]),
        "difficult_words": difficult_words,
        "highlighted_sentences": highlighted_sentences,
        "ml_prediction": predict_difficulty(text),
        "language": detect_language(text),
        "urdu": urdu_readability(text, statistics),
        "cefr": cefr_level(scores["flesch_reading_ease"], scores["flesch_kincaid_grade"]),
        "vocabulary": vocabulary_profile(text),
        "heatmap": sentence_heatmap(text),
        "summary": summarize(text),
        "keywords": extract_keywords(text),
        "tone": tone_and_sentiment(text),
    }
