"""Rule-based writing improvement suggestions."""

import re

from utils.nltk_resources import tokenize_sentences, tokenize_words


def get_suggestions(text, statistics):
    """Generate suggestions only after inspecting the submitted text."""
    if not text.strip():
        return ["Enter text before requesting an analysis."]

    sentences = tokenize_sentences(text)
    suggestions = []

    average_words = statistics["average_words_per_sentence"]
    if average_words > 20:
        suggestions.append(
            "Your sentences average more than 20 words. Use shorter sentences to improve clarity."
        )

    long_sentences = [
        sentence for sentence in sentences
        if len([word for word in tokenize_words(sentence) if re.search(r"[A-Za-z0-9]", word)]) > 30
    ]
    if long_sentences:
        suggestions.append(
            f"Found {len(long_sentences)} very long sentence(s). Break each one into two or more focused sentences."
        )

    if statistics["average_syllables_per_word"] > 1.8:
        suggestions.append(
            "The vocabulary is relatively complex. Replace unnecessary long words with simpler alternatives where possible."
        )

    passive_patterns = re.findall(
        r"\b(?:is|are|was|were|be|been|being)\s+\w+(?:ed|en)\b",
        text,
        flags=re.IGNORECASE,
    )
    if len(passive_patterns) >= 2:
        suggestions.append(
            "Multiple passive constructions were detected. Prefer active voice when it keeps the meaning clear."
        )

    paragraphs = [paragraph for paragraph in text.split("\n\n") if paragraph.strip()]
    if len(paragraphs) == 1 and len(sentences) > 8:
        suggestions.append(
            "The text contains several sentences in one paragraph. Add paragraph breaks to separate ideas."
        )

    if len(sentences) == 1 and statistics["word_count"] < 8:
        suggestions.append(
            "This is a very short sample. Analyze at least one full paragraph for more meaningful readability scores."
        )

    if not suggestions:
        suggestions.append(
            "No major readability concerns were detected by the current rules. Review the dashboard for the final score and grade estimates."
        )

    return suggestions
