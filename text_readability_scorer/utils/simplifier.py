"""Smart text simplification using NLP rules (no external AI service).

Replaces complex words with simpler synonyms, removes filler phrases,
and splits very long sentences at natural joining points. The result
is re-analyzed so users see a before/after readability comparison.
"""

import re

from utils.nltk_resources import tokenize_sentences

SYNONYMS = {
    "implementation": "use", "implement": "use", "utilize": "use",
    "utilise": "use", "facilitate": "help", "facilitates": "helps",
    "methodology": "method", "methodologies": "methods",
    "computational": "computer-based", "quantitative": "measured",
    "evaluation": "testing", "complexity": "difficulty",
    "approximately": "about", "sufficient": "enough",
    "numerous": "many", "individuals": "people", "individual": "person",
    "demonstrate": "show", "demonstrates": "shows", "indicate": "show",
    "indicates": "shows", "purchase": "buy", "require": "need",
    "requires": "needs", "required": "needed", "obtain": "get",
    "assist": "help", "assistance": "help", "commence": "start",
    "terminate": "end", "consequently": "so", "therefore": "so",
    "however": "but", "nevertheless": "still", "furthermore": "also",
    "moreover": "also", "additionally": "also", "regarding": "about",
    "concerning": "about", "prior to": "before", "subsequent to": "after",
    "in order to": "to", "due to the fact that": "because",
    "a large number of": "many", "is able to": "can", "are able to": "can",
    "has the ability to": "can", "in the event that": "if",
    "at this point in time": "now", "in spite of": "despite",
    "heterogeneous": "mixed", "syntactic": "grammar",
    "lexical": "word", "linguistic": "language", "linguistics": "language study",
    "inherent": "built-in", "variability": "variation",
    "associated": "linked", "distribution": "spread",
    "construction": "structure", "patterns": "patterns",
    "significant": "important", "substantial": "large",
    "approximately": "about", "initially": "first", "finally": "last",
    "frequently": "often", "occasionally": "sometimes",
    "immediately": "right away", "currently": "now", "previously": "before",
    "environment": "surroundings", "information": "details",
    "education": "learning", "development": "growth",
    "government": "government", "organization": "group",
    "organisation": "group", "community": "community",
    "opportunity": "chance", "opportunities": "chances",
    "difficult": "hard", "difficulty": "problem", "important": "important",
    "necessary": "needed", "essential": "needed", "particular": "specific",
    "specific": "specific", "general": "general", "various": "different",
    "different": "different", "available": "ready", "possible": "possible",
    "responsibility": "duty", "responsibilities": "duties",
    "experience": "experience", "knowledge": "knowledge",
    "understanding": "understanding", "improvement": "improvement",
    "technology": "technology", "technologies": "technologies",
    "professional": "professional", "professional documents": "work documents",
    "documents": "papers", "document": "paper", "reducing": "lowering",
    "meaning": "meaning", "approach": "way", "complicated": "hard",
    "familiar": "known", "specific examples": "clear examples",
}

# Longest phrases first so multi-word replacements win.
_PHRASES = sorted(SYNONYMS, key=len, reverse=True)


def _replace_words(text):
    changes = 0
    for phrase in _PHRASES:
        pattern = re.compile(r"\b" + re.escape(phrase) + r"\b", re.IGNORECASE)

        def repl(match, simple=SYNONYMS[phrase]):
            nonlocal changes
            if match.group(0).lower() == simple.lower():
                return match.group(0)
            changes += 1
            if match.group(0)[0].isupper():
                return simple.capitalize()
            return simple

        text = pattern.sub(repl, text)
    return text, changes


def _split_long_sentence(sentence, max_words=20):
    """Split a long sentence at commas/conjunctions into shorter ones."""
    words = sentence.split()
    if len(words) <= max_words:
        return [sentence]
    parts = re.split(r",\s+(?=(?:and|but|which|while|because|so)\b)", sentence)
    if len(parts) == 1:
        parts = re.split(r"\s+(?=(?:and|but|because|so)\s)", sentence, maxsplit=1)
    cleaned = []
    for part in parts:
        part = part.strip().rstrip(",")
        if not part:
            continue
        part = re.sub(r"^(and|but|which)\s+", "", part, flags=re.IGNORECASE)
        cleaned.append(part[0].upper() + part[1:])
    return cleaned or [sentence]


def simplify_text(text):
    """Return (simplified_text, number_of_word_replacements)."""
    replaced, changes = _replace_words(text.strip())
    sentences = []
    for sentence in tokenize_sentences(replaced):
        sentences.extend(_split_long_sentence(sentence.strip()))
    simplified = " ".join(
        s if s.endswith((".", "!", "?")) else s + "." for s in sentences if s
    )
    return simplified, changes
