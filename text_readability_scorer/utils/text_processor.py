
"""Basic text processing with NLTK."""

import re

import textstat

from utils.nltk_resources import tokenize_sentences, tokenize_words


def _fallback_syllable_count(word):
    """Estimate syllables by counting vowel groups.

    Used only if Textstat cannot count syllables at all (for example
    its pronunciation dictionary is unavailable), so analysis still
    returns statistics instead of crashing.
    """
    cleaned = re.sub(r"[^a-z]", "", word.lower())
    if not cleaned:
        return 0
    groups = re.findall(r"[aeiouy]+", cleaned)
    count = len(groups)
    if cleaned.endswith("e") and count > 1:
        count -= 1
    return max(count, 1)


def count_syllables(words):
    """Count syllables with Textstat, falling back if it fails."""
    try:
        return sum(textstat.syllable_count(word) for word in words)
    except Exception:
        return sum(_fallback_syllable_count(word) for word in words)


def process_text(text):
    """Return sentence, word, character, and syllable statistics."""
    cleaned_text = text.strip()

    if not cleaned_text:
        return {
            "word_count": 0,
            "sentence_count": 0,
            "character_count": 0,
            "syllable_count": 0,
            "average_words_per_sentence": 0,
            "average_syllables_per_word": 0,
            "average_characters_per_word": 0,
        }

    sentences = tokenize_sentences(cleaned_text)
    words = tokenize_words(cleaned_text)

    words = [
        word for word in words
        if re.search(r"[A-Za-z0-9]", word)
    ]

    syllables = count_syllables(words)
    word_count = len(words)
    sentence_count = len([s for s in sentences if s.strip()])
    character_count = sum(len(word) for word in words)

    average_words = word_count / sentence_count if sentence_count else 0
    average_syllables = syllables / word_count if word_count else 0
    average_characters = character_count / word_count if word_count else 0

    return {
        "word_count": word_count,
        "sentence_count": sentence_count,
        "character_count": len(cleaned_text),
        "syllable_count": syllables,
        "average_words_per_sentence": round(average_words, 2),
        "average_syllables_per_word": round(average_syllables, 2),
        "average_characters_per_word": round(average_characters, 2),
    }
