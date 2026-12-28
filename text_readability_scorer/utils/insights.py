"""Extra NLP insights: summary, keywords, tone and sentiment.

All techniques are classic, explainable NLP implemented from scratch:
TF-IDF sentence scoring for extractive summarization, TF-IDF keyword
extraction, and lexicon-based sentiment/tone analysis.
"""

import math
import re
from collections import Counter

from utils.nltk_resources import tokenize_sentences

STOPWORDS = {
    "the", "a", "an", "and", "or", "of", "to", "in", "is", "are", "was",
    "were", "it", "its", "on", "for", "with", "as", "by", "at", "from",
    "that", "this", "be", "can", "will", "has", "have", "had", "not",
    "but", "they", "we", "you", "he", "she", "i", "their", "our", "your",
}

POSITIVE = {
    "good", "great", "excellent", "happy", "love", "best", "amazing",
    "wonderful", "success", "successful", "improve", "improves", "benefit",
    "benefits", "easy", "clear", "helpful", "beautiful", "joy", "proud",
    "win", "growth", "opportunity", "opportunities", "healthy", "safe",
}
NEGATIVE = {
    "bad", "poor", "difficult", "hard", "problem", "problems", "fail",
    "failure", "risk", "danger", "harm", "loss", "sad", "angry", "worst",
    "crisis", "threat", "damage", "disease", "death", "war", "pollution",
    "expensive", "slow", "weak", "error", "errors", "difficulties",
}
FORMAL = {
    "therefore", "however", "furthermore", "moreover", "consequently",
    "regarding", "approximately", "sufficient", "demonstrate", "indicate",
    "require", "obtain", "utilize", "implementation", "methodology",
}
FRIENDLY = {
    "thanks", "please", "hello", "hi", "great", "awesome", "cool",
    "love", "happy", "welcome", "enjoy", "fun", "amazing", "wonderful",
}


def _words(text):
    return [w for w in re.findall(r"[a-z']+", text.lower()) if w not in STOPWORDS and len(w) > 2]


def extract_keywords(text, top_n=8):
    """Rank keywords by TF-IDF across the text's sentences."""
    sentences = tokenize_sentences(text.strip()) or [text]
    doc_freq = Counter()
    term_freq = Counter()
    for sentence in sentences:
        words = _words(sentence)
        term_freq.update(words)
        doc_freq.update(set(words))
    total_docs = len(sentences)
    scored = {}
    for word, freq in term_freq.items():
        idf = math.log((total_docs + 1) / (doc_freq[word] + 1)) + 1
        scored[word] = freq * idf
    ranked = sorted(scored, key=scored.get, reverse=True)
    return [{"word": w, "score": round(scored[w], 2)} for w in ranked[:top_n]]


def summarize(text, max_sentences=3):
    """Extractive summary: highest TF-IDF-scored sentences, in order."""
    sentences = [s.strip() for s in tokenize_sentences(text.strip()) if s.strip()]
    if len(sentences) <= max_sentences:
        return " ".join(sentences)
    keywords = {k["word"]: k["score"] for k in extract_keywords(text, top_n=25)}
    scored = []
    for index, sentence in enumerate(sentences):
        words = _words(sentence)
        score = sum(keywords.get(w, 0) for w in words) / max(len(words), 1)
        if index == 0:
            score *= 1.2  # lead sentences usually carry the main idea
        scored.append((score, index, sentence))
    best = sorted(scored, reverse=True)[:max_sentences]
    return " ".join(sentence for _, _, sentence in sorted(best, key=lambda x: x[1]))


def tone_and_sentiment(text):
    """Lexicon-based sentiment and formality tone."""
    words = re.findall(r"[a-z']+", text.lower())
    if not words:
        return {"sentiment": "Neutral", "tone": "Neutral", "positive": 0, "negative": 0}
    positive = sum(1 for w in words if w in POSITIVE)
    negative = sum(1 for w in words if w in NEGATIVE)
    formal = sum(1 for w in words if w in FORMAL)
    friendly = sum(1 for w in words if w in FRIENDLY)
    contractions = len(re.findall(r"\b\w+'(?:t|s|re|ve|ll|d)\b", text.lower()))
    sentiment = "Positive" if positive > negative else "Negative" if negative > positive else "Neutral"
    if formal > friendly + contractions:
        tone = "Formal / Academic"
    elif friendly + contractions > formal:
        tone = "Friendly / Conversational"
    else:
        tone = "Neutral / Informative"
    return {"sentiment": sentiment, "tone": tone,
            "positive": positive, "negative": negative}
