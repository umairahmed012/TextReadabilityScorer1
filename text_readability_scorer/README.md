# Text Readability Scorer

Text Readability Scorer is a complete Flask web application for analyzing text readability. It combines NLTK sentence and word processing, Textstat readability formulas, SQLite history, Chart.js visualizations, and ReportLab PDF reports.

## Objectives

- Analyze text with transparent readability metrics.
- Display useful text statistics and writing suggestions.
- Save, view, and delete previous analyses.
- Export professional PDF reports.
- Provide a responsive application suitable for a university NLP final project.

## Features

- Text input with live word and character counters
- Sample and clear controls
- Five readability metrics
- Rule-based writing improvement suggestions
- SQLite analysis history
- Chart.js readability charts
- PDF report download
- Responsive Bootstrap 5 interface
- Empty and insufficient-text handling

## Technologies

- Python 3.11+
- Flask
- NLTK
- Textstat
- SQLite
- Bootstrap 5
- Chart.js
- ReportLab
- pytest

## Project Structure

```text
text_readability_scorer/
├── app.py
├── analyzer.py
├── database.py
├── requirements.txt
├── README.md
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── results.html
│   ├── history.html
│   └── about.html
├── static/
│   ├── css/style.css
│   ├── js/main.js
│   └── images/
├── utils/
│   ├── __init__.py
│   ├── text_processor.py
│   ├── readability.py
│   ├── suggestions.py
│   └── pdf_export.py
└── tests/
    ├── test_analyzer.py
    └── test_database.py
```

## Windows PowerShell Installation

Open PowerShell in the project folder:

```powershell
cd "C:\Users\umair\OneDrive\Desktop\TextReadabilityScorer\text_readability_scorer"
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m nltk.downloader punkt punkt_tab
```

## Run the Application

```powershell
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

## How to Test

Run the automated tests:

```powershell
python -m pytest -q
```

Manual feature checks:

1. Submit empty text and confirm a friendly warning appears.
2. Use the sample text button, then analyze it.
3. Confirm the results dashboard contains scores and text statistics.
4. Open History and verify the analysis was saved.
5. Open a history item and download its PDF.
6. Delete one history item and clear all history.
7. Open About and check the formula explanations.
8. Resize the browser or open developer tools mobile view to test responsiveness.

## Readability Metrics

**Flesch Reading Ease**: A score from 0 to 100. Higher scores are easier to read.

**Flesch-Kincaid Grade**: Estimates the US school grade level.

**Automated Readability Index**: Uses word and character counts to estimate grade level.

**Gunning Fog**: Estimates years of formal education required.

**SMOG**: Estimates education level using sentence and polysyllabic-word counts. It is displayed as Insufficient text for very short samples.

When Textstat cannot calculate a reliable value from a short passage, the application displays `Insufficient text` instead of inventing a result.

## Screenshots

Add project screenshots here after running the application:

- Home page screenshot
- Results dashboard screenshot
- History page screenshot
- PDF report screenshot
