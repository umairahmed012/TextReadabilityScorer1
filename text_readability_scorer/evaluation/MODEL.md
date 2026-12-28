# ReadEase ML Model

Model: Multinomial Naive Bayes over word unigrams + style features
(long-word ratio, average word length, average sentence length).
Training data: 75 labeled texts in `evaluation/dataset.csv`
(25 easy, 25 medium, 25 hard).
Evaluation: stratified 5-fold cross-validation.

**Cross-validation accuracy: 68/75 = 90.7%**
**Macro-F1: 0.903**

## Confusion matrix (rows = expected, columns = predicted)

|  | easy | medium | hard |
|---|---|---|---|
| easy | 25 | 0 | 0 |
| medium | 2 | 18 | 5 |
| hard | 0 | 0 | 25 |

The final model is trained on all data and saved as
`model/model.json`; the web app loads it for inference with
no API key or external service.
