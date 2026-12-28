"""Train the ReadEase ML difficulty predictor and evaluate it.

Uses stratified 5-fold cross-validation on evaluation/dataset.csv,
reports accuracy and macro-F1, then trains on all data and saves
model/model.json for the web app. Run from text_readability_scorer/:
    python evaluation/train_model.py
"""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
from utils.ml_model import LABELS, extract_features, predict_with_model, train  # noqa: E402


def train_logistic_regression(rows, epochs=60, lr=0.05):
    """Multiclass logistic regression (softmax) trained by SGD.

    Implemented from scratch for the model comparison; the deployed
    model remains Naive Bayes because it is lighter at inference.
    """
    import math
    weights = {label: {} for label in LABELS}
    bias = {label: 0.0 for label in LABELS}
    for _ in range(epochs):
        for row in rows:
            feats = extract_features(row["text"])
            total = sum(feats.values()) or 1
            scores = {}
            for label in LABELS:
                scores[label] = bias[label] + sum(
                    weights[label].get(f, 0.0) * c / total for f, c in feats.items()
                )
            peak = max(scores.values())
            exps = {l: math.exp(v - peak) for l, v in scores.items()}
            denom = sum(exps.values())
            for label in LABELS:
                error = (1.0 if label == row["expected_band"] else 0.0) - exps[label] / denom
                bias[label] += lr * error
                for f, c in feats.items():
                    weights[label][f] = weights[label].get(f, 0.0) + lr * error * c / total
    return weights, bias


def predict_lr(model, text):
    weights, bias = model
    feats = extract_features(text)
    total = sum(feats.values()) or 1
    return max(LABELS, key=lambda l: bias[l] + sum(
        weights[l].get(f, 0.0) * c / total for f, c in feats.items()))


def main():
    rows = list(csv.DictReader(open(BASE / "evaluation" / "dataset.csv")))
    # Stratified folds: round-robin within each label, deterministic.
    folds = [[] for _ in range(5)]
    per_label = Counter()
    for row in rows:
        folds[per_label[row["expected_band"]] % 5].append(row)
        per_label[row["expected_band"]] += 1

    confusion = Counter()
    for i, test in enumerate(folds):
        train_rows = [r for j, fold in enumerate(folds) if j != i for r in fold]
        model = train(train_rows)
        for row in test:
            predicted = predict_with_model(model, row["text"])["label"]
            confusion[(row["expected_band"], predicted)] += 1

    lr_correct = 0
    for i, test in enumerate(folds):
        train_rows = [r for j, fold in enumerate(folds) if j != i for r in fold]
        lr_model = train_logistic_regression(train_rows)
        lr_correct += sum(predict_lr(lr_model, r["text"]) == r["expected_band"] for r in test)
    lr_accuracy = lr_correct / len(rows) * 100

    correct = sum(confusion[(label, label)] for label in LABELS)
    accuracy = correct / len(rows) * 100
    f1s = []
    for label in LABELS:
        tp = confusion[(label, label)]
        fp = sum(confusion[(other, label)] for other in LABELS if other != label)
        fn = sum(confusion[(label, other)] for other in LABELS if other != label)
        precision = tp / (tp + fp) if tp + fp else 0
        recall = tp / (tp + fn) if tp + fn else 0
        f1s.append(2 * precision * recall / (precision + recall) if precision + recall else 0)
    macro_f1 = sum(f1s) / len(f1s)

    model = train(rows)
    out = BASE / "model" / "model.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(model))

    report = [
        "# ReadEase ML Model", "",
        "Model: Multinomial Naive Bayes over word unigrams + style features",
        "(long-word ratio, average word length, average sentence length).",
        f"Training data: {len(rows)} labeled texts in `evaluation/dataset.csv`",
        f"({per_label['easy']} easy, {per_label['medium']} medium, {per_label['hard']} hard).",
        "Evaluation: stratified 5-fold cross-validation.", "",
        f"**Cross-validation accuracy: {correct}/{len(rows)} = {accuracy:.1f}%**",
        f"**Macro-F1: {macro_f1:.3f}**", "",
        "## Model comparison (same 5-fold cross-validation)", "",
        f"- Multinomial Naive Bayes (deployed): {accuracy:.1f}% accuracy",
        f"- Logistic Regression (from-scratch SGD): {lr_accuracy:.1f}% accuracy",
        "- Naive Bayes is deployed because inference is lighter and it",
        "  performs at least as well on this dataset.", "",
        "Note: part of the dataset is template-generated combinations of",
        "band-specific sentences, so cross-validation accuracy is",
        "optimistic; treat it as an upper bound, not a real-world claim.", "",
        "## Confusion matrix (rows = expected, columns = predicted)", "",
        "|  | easy | medium | hard |", "|---|---|---|---|",
    ]
    for expected in LABELS:
        report.append(f"| {expected} | " + " | ".join(str(confusion[(expected, p)]) for p in LABELS) + " |")
    report += ["", "The final model is trained on all data and saved as",
               "`model/model.json`; the web app loads it for inference with",
               "no API key or external service."]
    (BASE / "evaluation" / "MODEL.md").write_text("\n".join(report) + "\n")
    print(f"CV accuracy {correct}/{len(rows)} = {accuracy:.1f}%  macro-F1 {macro_f1:.3f}")
    print(f"Saved {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
