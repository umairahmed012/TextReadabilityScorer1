"""Built-in ML difficulty predictor (Multinomial Naive Bayes).

The model is trained offline by evaluation/train_model.py on the
labeled benchmark dataset and saved as model/model.json. Inference is
pure Python, so it runs free on serverless hosting with no API key,
no external service, and no heavy ML dependency.

Features: word unigrams plus simple style markers (long words, long
sentences, average word length) that correlate with difficulty.
"""

import json
import math
import re
from collections import Counter
from pathlib import Path

MODEL_PATH = Path(__file__).resolve().parent.parent / "model" / "model.json"
LABELS = ["easy", "medium", "hard"]
STOPWORDS = {
    "the", "a", "an", "and", "or", "of", "to", "in", "is", "are", "was",
    "were", "it", "its", "on", "for", "with", "as", "by", "at", "from",
    "that", "this", "be", "can", "will", "has", "have", "had", "not",
}


def extract_features(text):
    """Return a Counter of word and style features for a text."""
    words = re.findall(r"[a-z']+", text.lower())
    features = Counter(w for w in words if w not in STOPWORDS and len(w) > 2)
    if words:
        long_ratio = sum(1 for w in words if len(w) >= 9) / len(words)
        avg_len = sum(len(w) for w in words) / len(words)
        sentences = [s for s in re.split(r"[.!?]+", text) if s.strip()]
        avg_sentence = len(words) / max(len(sentences), 1)
        features["__LONG_WORD_RATIO__"] = round(long_ratio * 20)
        features["__AVG_WORD_LENGTH__"] = round(avg_len * 2)
        features["__AVG_SENTENCE_LENGTH__"] = round(avg_sentence)
        suffixes = ("tion", "sion", "ity", "ical", "ology", "ism", "ance", "ence", "ment", "ness")
        features["__ACADEMIC_SUFFIXES__"] = sum(
            3 for w in words if w.endswith(suffixes) and len(w) > 6
        )
        features["__SHORT_WORDS__"] = round(
            sum(1 for w in words if len(w) <= 4) / len(words) * 20
        )
    return features


def train(rows, alpha=1.0):
    """Train Naive Bayes parameters from [{'expected_band','text'}] rows."""
    doc_counts = Counter()
    feature_counts = {label: Counter() for label in LABELS}
    totals = Counter()
    vocab = set()
    for row in rows:
        label = row["expected_band"]
        doc_counts[label] += 1
        for feature, count in extract_features(row["text"]).items():
            feature_counts[label][feature] += count
            totals[label] += count
            vocab.add(feature)
    total_docs = sum(doc_counts.values())
    model = {
        "labels": LABELS,
        "log_priors": {
            label: math.log(doc_counts[label] / total_docs) for label in LABELS
        },
        "vocab_size": len(vocab),
        "alpha": alpha,
        "totals": dict(totals),
        "feature_counts": {label: dict(feature_counts[label]) for label in LABELS},
    }
    return model


def predict_with_model(model, text):
    """Predict difficulty label and confidence for a text."""
    features = extract_features(text)
    alpha = model["alpha"]
    vocab_size = model["vocab_size"]
    scores = {}
    for label in model["labels"]:
        counts = model["feature_counts"][label]
        denominator = model["totals"][label] + alpha * vocab_size
        score = model["log_priors"][label]
        for feature, count in features.items():
            if feature in counts or not feature.startswith("__"):
                score += count * math.log((counts.get(feature, 0) + alpha) / denominator)
        scores[label] = score
    best = max(scores, key=scores.get)
    # Softmax over log-scores gives a readable confidence percentage.
    # Naive Bayes log-scores are overconfident, so a temperature
    # softens them into more realistic probabilities.
    temperature = 25.0
    peak = max(scores.values())
    weights = {
        label: math.exp((score - peak) / temperature)
        for label, score in scores.items()
    }
    confidence = weights[best] / sum(weights.values()) * 100
    return {
        "label": best,
        "confidence": round(confidence, 1),
        "probabilities": {
            label: round(weights[label] / sum(weights.values()) * 100, 1)
            for label in model["labels"]
        },
    }


_model_cache = None


def predict_difficulty(text):
    """Load the bundled model (once) and predict difficulty."""
    global _model_cache
    if _model_cache is None:
        _model_cache = json.loads(MODEL_PATH.read_text())
    return predict_with_model(_model_cache, text)
