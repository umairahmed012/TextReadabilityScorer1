"""CEFR level estimation and vocabulary profiling."""

import re
from collections import Counter

COMMON_WORDS = set(
    "the of and a to in is you that it he was for on are as with his they i "
    "at be this have from or one had by word but not what all were we when "
    "your can said there use an each which she do how their if will up other "
    "about out many then them these so some her would make like him into time "
    "has look two more write go see number no way could people my than first "
    "water been call who oil its now find long down day did get come made may "
    "part over new sound take only little work know place year live me back "
    "give most very after thing our just name good sentence man think say "
    "great where help through much before line right too mean old any same "
    "tell boy follow came want show also around form three small set put end "
    "does another well large must big even such because turn here why ask "
    "went men read need land different home us move try kind hand picture "
    "again change off play spell air away animal house point page letter "
    "mother answer found study still learn should world high every near add "
    "food between own below country plant last school father keep tree never "
    "start city earth eye light thought head under story saw left few while "
    "along might close something seem next hard open example begin life always "
    "those both paper together got group often run".split()
)


def cefr_level(flesch_score, grade):
    """Map readability scores to an approximate CEFR level (A1-C2)."""
    if flesch_score is None:
        return {"level": "—", "description": "Not enough text to estimate a CEFR level."}
    if flesch_score >= 90:
        level, desc = "A1", "Beginner: very simple everyday language."
    elif flesch_score >= 80:
        level, desc = "A2", "Elementary: simple, familiar topics."
    elif flesch_score >= 70:
        level, desc = "B1", "Intermediate: clear standard language."
    elif flesch_score >= 60:
        level, desc = "B2", "Upper-intermediate: most general readers."
    elif flesch_score >= 50:
        level, desc = "C1", "Advanced: complex, detailed text."
    else:
        level, desc = "C2", "Proficient: academic / specialist text."
    return {"level": level, "description": desc}


def vocabulary_profile(text):
    """Share of common, intermediate, and advanced words."""
    words = [w for w in re.findall(r"[a-z']+", text.lower()) if len(w) > 1]
    if not words:
        return {"common": 0, "intermediate": 0, "advanced": 0, "unique_words": 0,
                "lexical_diversity": 0}
    counts = Counter(words)
    common = sum(c for w, c in counts.items() if w in COMMON_WORDS)
    advanced = sum(c for w, c in counts.items() if w not in COMMON_WORDS and len(w) >= 9)
    intermediate = len(words) - common - advanced
    pct = lambda n: round(n / len(words) * 100, 1)
    return {
        "common": pct(common),
        "intermediate": pct(intermediate),
        "advanced": pct(advanced),
        "unique_words": len(counts),
        "lexical_diversity": round(len(counts) / len(words), 2),
    }
