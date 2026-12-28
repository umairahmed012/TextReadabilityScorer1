# ReadEase Evaluation

Benchmark: 75 labeled texts (25 easy, 25 medium, 25 hard) in `dataset.csv`.
Prediction rule: Flesch >= 70 = easy, 50-69 = medium, below 50 = hard.

**Accuracy: 63/75 = 84.0%**

## Confusion matrix (rows = expected, columns = predicted)

|  | easy | medium | hard |
|---|---|---|---|
| easy | 25 | 0 | 0 |
| medium | 5 | 13 | 7 |
| hard | 0 | 0 | 25 |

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
| 31 | easy | easy | 112.81 |
| 32 | easy | easy | 105.12 |
| 33 | easy | easy | 102.05 |
| 34 | easy | easy | 116.65 |
| 35 | easy | easy | 98.52 |
| 36 | easy | easy | 112.97 |
| 37 | easy | easy | 116.15 |
| 38 | easy | easy | 105.57 |
| 39 | easy | easy | 108.85 |
| 40 | easy | easy | 109.04 |
| 41 | easy | easy | 102.85 |
| 42 | easy | easy | 109.1 |
| 43 | easy | easy | 95.59 |
| 44 | easy | easy | 109.12 |
| 45 | easy | easy | 102.05 |
| 46 | medium | medium | 55.4 |
| 47 | medium | hard | 37.0 |
| 48 | medium | medium | 67.76 |
| 49 | medium | medium | 52.02 |
| 50 | medium | hard | 48.03 |
| 51 | medium | medium | 60.71 |
| 52 | medium | hard | 48.03 |
| 53 | medium | hard | 47.12 |
| 54 | medium | hard | 31.01 |
| 55 | medium | medium | 51.71 |
| 56 | medium | medium | 59.21 |
| 57 | medium | hard | 48.64 |
| 58 | medium | hard | 26.98 |
| 59 | medium | medium | 50.13 |
| 60 | medium | medium | 61.08 |
| 61 | hard | hard | -37.65 |
| 62 | hard | hard | -66.25 |
| 63 | hard | hard | -20.73 |
| 64 | hard | hard | -39.53 |
| 65 | hard | hard | -48.44 |
| 66 | hard | hard | -57.34 |
| 67 | hard | hard | -46.43 |
| 68 | hard | hard | -105.5 |
| 69 | hard | hard | -48.14 |
| 70 | hard | hard | -35.08 |
| 71 | hard | hard | -43.99 |
| 72 | hard | hard | -66.25 |
| 73 | hard | hard | -65.23 |
| 74 | hard | hard | -65.23 |
| 75 | hard | hard | -30.63 |

Limitations: the benchmark is small and self-authored, so accuracy is
indicative rather than definitive; a larger external corpus would
strengthen the evaluation.
