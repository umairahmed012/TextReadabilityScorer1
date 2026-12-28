"""Language detection and Urdu / Roman Urdu readability support."""

import re

ROMAN_URDU_WORDS = {
    "hai", "hain", "mera", "meri", "mujhe", "aap", "tum", "yeh", "woh",
    "kya", "kyun", "kaise", "bahut", "acha", "accha", "nahi", "nahin",
    "kar", "karo", "raha", "rahi", "gaya", "gayi", "school", "dost",
    "ghar", "paani", "pani", "khana", "mohabbat", "zindagi", "waqt",
    "log", "baat", "dil", "aaj", "kal", "abhi", "phir", "bhi", "aur",
    "lekin", "magar", "kyunki", "isliye", "chahiye", "sakta", "sakti",
    "hoga", "hogi", "tha", "thi", "the", "ne", "ko", "se", "par",
    "mein", "ka", "ki", "ke", "ek", "do", "teen", "bohat", "zaroor",
}


def detect_language(text):
    """Detect Urdu script, Roman Urdu, or English."""
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return {"code": "en", "name": "English"}
    urdu_chars = sum(1 for c in letters if "\u0600" <= c <= "\u06ff")
    if urdu_chars / len(letters) > 0.3:
        return {"code": "ur", "name": "Urdu (اردو)"}
    words = re.findall(r"[a-z']+", text.lower())
    if words:
        roman_hits = sum(1 for w in words if w in ROMAN_URDU_WORDS)
        # "school" etc. overlap English; require a clear density.
        if roman_hits >= 3 and roman_hits / len(words) > 0.12:
            return {"code": "ur-roman", "name": "Roman Urdu"}
    return {"code": "en", "name": "English"}


def urdu_readability(text, statistics):
    """Heuristic difficulty for Urdu/Roman Urdu from sentence/word length.

    English formulas (Flesch etc.) do not apply to Urdu, so difficulty
    is estimated from average sentence length and word length, which
    correlate with reading effort in Urdu as in other languages.
    """
    avg_sentence = statistics["average_words_per_sentence"]
    avg_word = statistics["average_characters_per_word"]
    score = 100 - max(0, (avg_sentence - 8)) * 3 - max(0, (avg_word - 4)) * 8
    score = round(max(0, min(100, score)), 1)
    if score >= 75:
        label = "Easy (آسان)"
    elif score >= 55:
        label = "Medium (درمیانہ)"
    elif score >= 35:
        label = "Difficult (مشکل)"
    else:
        label = "Very Difficult (بہت مشکل)"
    return {"score": score, "label": label}
