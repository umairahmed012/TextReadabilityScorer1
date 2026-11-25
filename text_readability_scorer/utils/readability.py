"""Readability metric calculations using Textstat."""

import textstat


def safe_metric(function, *args, minimum_words=5):
    """Call a Textstat metric only when enough text is available."""
    word_count = args[-1] if args and isinstance(args[-1], int) else None
    if word_count is not None and word_count < minimum_words:
        return None

    try:
        value = function(args[0])
        if value is None:
            return None
        value = round(float(value), 2)
        if value != value:
            return None
        return value
    except (ZeroDivisionError, OverflowError, ValueError, TypeError):
        return None


def calculate_readability(text, statistics):
    """Calculate readability metrics and mark unreliable results clearly."""
    word_count = statistics["word_count"]
    sentence_count = statistics["sentence_count"]

    flesch_ease = safe_metric(textstat.flesch_reading_ease, text, word_count, minimum_words=5)
    flesch_kincaid = safe_metric(textstat.flesch_kincaid_grade, text, word_count, minimum_words=5)
    ari = safe_metric(textstat.automated_readability_index, text, word_count, minimum_words=5)
    gunning_fog = safe_metric(textstat.gunning_fog, text, word_count, minimum_words=5)

    smog = None
    if word_count >= 40 and sentence_count >= 3:
        smog = safe_metric(textstat.smog_index, text, word_count, minimum_words=40)

    return {
        "flesch_reading_ease": flesch_ease,
        "flesch_kincaid_grade": flesch_kincaid,
        "automated_readability_index": ari,
        "gunning_fog": gunning_fog,
        "smog_index": smog,
    }
