"""Evaluate ReadEase difficulty bands on a labeled benchmark dataset.

Dataset: 300 short texts (100 easy, 100 medium, 100 hard) written for this
project. A text is predicted "easy" when Flesch Reading Ease >= 70,
"medium" when 50-69, and "hard" when below 50. Run from the
text_readability_scorer folder:  python evaluation/evaluate.py
"""
import csv
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from analyzer import analyze_text  # noqa: E402

BANDS = ["easy", "medium", "hard"]


def predict(score):
    if score is None:
        return "hard"
    return "easy" if score >= 70 else "medium" if score >= 50 else "hard"


def main():
    rows = list(csv.DictReader(open(Path(__file__).with_name("dataset.csv"))))
    confusion = Counter()
    lines = ["| ID | Expected | Predicted | Flesch |", "|---|---|---|---|"]
    correct = 0
    for row in rows:
        score = analyze_text(row["text"])["scores"]["flesch_reading_ease"]
        predicted = predict(score)
        confusion[(row["expected_band"], predicted)] += 1
        correct += predicted == row["expected_band"]
        lines.append(f"| {row['id']} | {row['expected_band']} | {predicted} | {score} |")
    accuracy = correct / len(rows) * 100
    report = [
        "# ReadEase Evaluation", "",
        f"Benchmark: {len(rows)} labeled texts (100 easy, 100 medium, 100 hard) in `dataset.csv`.",
        "Prediction rule: Flesch >= 70 = easy, 50-69 = medium, below 50 = hard.", "",
        f"**Accuracy: {correct}/{len(rows)} = {accuracy:.1f}%**", "",
        "## Confusion matrix (rows = expected, columns = predicted)", "",
        "|  | easy | medium | hard |", "|---|---|---|---|",
    ]
    for expected in BANDS:
        report.append(f"| {expected} | " + " | ".join(str(confusion[(expected, p)]) for p in BANDS) + " |")
    report += ["", "## Per-text results", ""] + lines + [
        "", "Limitations: the benchmark is small and self-authored, so accuracy is",
        "indicative rather than definitive; a larger external corpus would",
        "strengthen the evaluation."]
    out = Path(__file__).with_name("EVALUATION.md")
    out.write_text("\n".join(report) + "\n")
    print(f"Accuracy: {correct}/{len(rows)} = {accuracy:.1f}%  ->  {out}")


if __name__ == "__main__":
    main()
