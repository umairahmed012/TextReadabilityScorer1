"""Shared NLTK setup so every module tokenizes the same way.

The punkt tokenizer data and the cmudict pronunciation dictionary
(used by Textstat for syllable counting) are bundled with the
project in nltk_data/. This module puts that folder on NLTK's search
path as soon as it is imported, so tokenization works no matter
which module is imported first. If the bundled data is ever missing
(for example a deployment that did not include it), simple regex
tokenizers are used instead of crashing the analysis.
"""

import re
from pathlib import Path

import nltk


BASE_DIR = Path(__file__).resolve().parent.parent
NLTK_DATA_DIR = BASE_DIR / "nltk_data"

if str(NLTK_DATA_DIR) not in nltk.data.path:
    nltk.data.path.insert(0, str(NLTK_DATA_DIR))


def _bundled_cmudict_available():
    try:
        nltk.data.find("corpora/cmudict.zip")
        return True
    except LookupError:
        return False


if _bundled_cmudict_available():
    # Textstat calls nltk.download("cmudict") unconditionally before
    # reading the dictionary. On serverless hosts such as Vercel the
    # home directory is read-only, so that download crashes with an
    # OSError even though cmudict is already bundled with the app.
    # Treat a request for the bundled dictionary as already done;
    # every other download behaves normally.
    _original_download = nltk.download

    def _download(info_or_id=None, *args, **kwargs):
        if info_or_id == "cmudict":
            return True
        return _original_download(info_or_id, *args, **kwargs)

    nltk.download = _download


def ensure_nltk_resources():
    """Check that the bundled tokenizer resources are available."""
    for resource in ("punkt", "punkt_tab"):
        try:
            nltk.data.find(f"tokenizers/{resource}")
        except LookupError as error:
            raise RuntimeError(
                f"Required NLTK resource '{resource}' is missing."
            ) from error


def tokenize_sentences(text):
    """Split text into sentences, with a regex fallback."""
    try:
        return nltk.sent_tokenize(text)
    except (LookupError, RuntimeError):
        return [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s]


def tokenize_words(text):
    """Split text into word/punctuation tokens, with a regex fallback."""
    try:
        return nltk.word_tokenize(text)
    except (LookupError, RuntimeError):
        return re.findall(r"[A-Za-z0-9]+(?:['-][A-Za-z0-9]+)*|[^\w\s]", text)
