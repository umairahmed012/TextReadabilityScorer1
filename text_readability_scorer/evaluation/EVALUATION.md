# ReadEase Evaluation

Benchmark: 30 labeled texts (10 easy, 10 medium, 10 hard) in `dataset.csv`.
Prediction rule: Flesch >= 70 = easy, 50-69 = medium, below 50 = hard.

**Accuracy: 25/30 = 83.3%**

## Confusion matrix (rows = expected, columns = predicted)

|  | easy | medium | hard |
|---|---|---|---|
| easy | 10 | 0 | 0 |
| medium | 5 | 5 | 0 |
| hard | 0 | 0 | 10 |

## Per-text results

| ID | Expected | Predicted | Flesch |
|---|---|---|---|
| 1 | easy | easy | 112.97 |
| 2 | easy | easy | 93.98 |
| 3 | easy | easy | 77.91 |
| 4 | easy | easy | 102.62 |
| 5 | easy | easy | 102.05 |
| 6 | easy | easy | 115.38 |
| 7 | easy | easy | 101.69 |
| 8 | easy | easy | 106.12 |
| 9 | easy | easy | 90.09 |
| 10 | easy | easy | 102.62 |
| 11 | medium | medium | 65.75 |
| 12 | medium | medium | 62.96 |
| 13 | medium | easy | 73.17 |
| 14 | medium | easy | 73.17 |
| 15 | medium | easy | 72.49 |
| 16 | medium | medium | 69.78 |
| 17 | medium | medium | 58.73 |
| 18 | medium | medium | 57.11 |
| 19 | medium | easy | 70.31 |
| 20 | medium | easy | 92.38 |
| 21 | hard | hard | -89.62 |
| 22 | hard | hard | -115.44 |
| 23 | hard | hard | -84.68 |
| 24 | hard | hard | -96.48 |
| 25 | hard | hard | -59.28 |
| 26 | hard | hard | -21.97 |
| 27 | hard | hard | -71.32 |
| 28 | hard | hard | -50.07 |
| 29 | hard | hard | -118.02 |
| 30 | hard | hard | -76.34 |

Limitations: the benchmark is small and self-authored, so accuracy is
indicative rather than definitive; a larger external corpus would
strengthen the evaluation.
