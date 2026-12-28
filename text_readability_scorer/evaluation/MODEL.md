# ReadEase ML Model

Model: Multinomial Naive Bayes over word unigrams + style features
(long-word ratio, average word length, average sentence length).
Training data: 300 labeled texts in `evaluation/dataset.csv`
(100 easy, 100 medium, 100 hard).
Evaluation: stratified 5-fold cross-validation.

**Cross-validation accuracy: 295/300 = 98.3%**
**Macro-F1: 0.983**

## Model comparison (same 5-fold cross-validation)

- Multinomial Naive Bayes (deployed): 98.3% accuracy
- Logistic Regression (from-scratch SGD): 93.7% accuracy
- Naive Bayes is deployed because inference is lighter and it
  performs at least as well on this dataset.

Note: part of the dataset is template-generated combinations of
band-specific sentences, so cross-validation accuracy is
optimistic; treat it as an upper bound, not a real-world claim.

## Confusion matrix (rows = expected, columns = predicted)

|  | easy | medium | hard |
|---|---|---|---|
| easy | 100 | 0 | 0 |
| medium | 5 | 95 | 0 |
| hard | 0 | 0 | 100 |

The final model is trained on all data and saved as
`model/model.json`; the web app loads it for inference with
no API key or external service.
