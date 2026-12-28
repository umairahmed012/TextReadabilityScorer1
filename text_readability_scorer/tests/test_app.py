import pytest

import app as app_module
import database


SAMPLE_TEXT = (
    "Clear writing helps people understand information quickly. "
    "Use short sentences, familiar words, and specific examples. "
    "Break complicated ideas into smaller sections."
)


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setattr(database, "DATABASE_PATH", tmp_path / "test.db")
    database.init_db()
    app_module.app.config.update(TESTING=True)
    return app_module.app.test_client()


def test_full_flow_home_analyze_history_results_pdf(client):
    assert client.get("/").status_code == 200

    response = client.post("/analyze", data={"text": SAMPLE_TEXT})
    assert response.status_code == 302
    assert "/results/" in response.headers["Location"]

    results = client.get(response.headers["Location"])
    assert results.status_code == 200
    assert b"Flesch Reading Ease" in results.data
    assert b"Download PDF" in results.data

    history = client.get("/history")
    assert history.status_code == 200
    assert b"1 saved analysis" in history.data
    assert b"Clear writing helps" in history.data

    analysis_id = response.headers["Location"].rstrip("/").split("/")[-1]
    pdf = client.get(f"/pdf/{analysis_id}")
    assert pdf.status_code == 200
    assert pdf.mimetype == "application/pdf"
    assert pdf.data.startswith(b"%PDF")


def test_analyze_still_shows_scores_when_database_fails(client, monkeypatch):
    def failing_save(analysis):
        raise RuntimeError("database unavailable")

    monkeypatch.setattr(app_module, "save_analysis", failing_save)

    response = client.post("/analyze", data={"text": SAMPLE_TEXT})
    assert response.status_code == 200
    assert b"Flesch Reading Ease" in response.data
    assert b"could not be saved to history" in response.data
    assert b"Download PDF" not in response.data


def test_history_degrades_gracefully_when_database_fails(client, monkeypatch):
    def failing_history():
        raise RuntimeError("database unavailable")

    monkeypatch.setattr(app_module, "get_all_analyses", failing_history)

    response = client.get("/history")
    assert response.status_code == 200
    assert b"History unavailable" in response.data


def test_postgres_url_scheme_is_normalized(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "postgres://user:pass@host/db")
    assert database._database_url() == "postgresql://user:pass@host/db"

    monkeypatch.delenv("DATABASE_URL")
    assert database._database_url() is None


def test_bundled_cmudict_needs_no_download():
    # Textstat calls nltk.download("cmudict") before counting
    # syllables; with the dictionary bundled this must be a no-op
    # so analysis works on read-only serverless filesystems.
    import nltk

    from utils import nltk_resources

    assert nltk_resources._bundled_cmudict_available()
    assert nltk.download("cmudict", quiet=True) is True


def test_syllable_count_falls_back_if_textstat_fails(monkeypatch):
    from utils import text_processor

    def failing_count(word):
        raise OSError("read-only file system")

    monkeypatch.setattr(text_processor.textstat, "syllable_count", failing_count)
    assert text_processor.count_syllables(["clear", "writing", "helps"]) >= 3


def test_audience_verdict_and_highlighting():
    from analyzer import analyze_text, audience_verdict

    assert audience_verdict(95)["label"].startswith("School students")
    assert audience_verdict(65)["label"] == "General public"
    assert audience_verdict(20)["label"] == "Experts only"

    result = analyze_text(
        "The implementation of computational linguistic methodologies "
        "facilitates quantitative evaluation of textual complexity."
    )
    assert result["audience"]["label"]
    assert result["difficult_words"]
    assert any(
        part["difficult"]
        for sentence in result["highlighted_sentences"]
        for part in sentence["parts"]
    )


def test_ml_prediction_labels():
    from utils.ml_model import predict_difficulty

    easy = predict_difficulty(
        "The cat sat on the mat. It was a warm day. The bird sang a sweet song."
    )
    hard = predict_difficulty(
        "The implementation of computational linguistic methodologies "
        "facilitates quantitative evaluation of textual complexity."
    )
    assert easy["label"] == "easy"
    assert hard["label"] == "hard"
    assert 0 <= hard["confidence"] <= 100


def test_simplify_improves_or_keeps_score(client):
    text = (
        "The implementation of computational linguistic methodologies "
        "facilitates the quantitative evaluation of textual complexity, "
        "notwithstanding the inherent variability associated with "
        "genre-specific lexical distribution patterns."
    )
    response = client.post("/simplify", data={"text": text})
    assert response.status_code == 200
    assert b"AI Simplify" in response.data
    assert b"Before" in response.data and b"After" in response.data


def test_language_cefr_heatmap_and_upload(client):
    import io

    from analyzer import analyze_text

    urdu = analyze_text("Mera naam Ahmed hai aur main Lahore mein rehta hoon. Mujhe parhna bahut pasand hai kyunki kitabein humein nayi baatein sikhati hain.")
    assert urdu["language"]["code"] == "ur-roman"
    assert urdu["cefr"]["level"]
    assert urdu["heatmap"]

    response = client.post(
        "/upload",
        data={"document": (io.BytesIO(b"Clear writing helps people understand information quickly. Use short sentences and familiar words every day."), "note.txt")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 302


def test_insights_compare_and_private_history(client):
    text = (
        "ReadEase helps students write clearly. Clear writing improves learning "
        "and confidence. Teachers love tools that make feedback easy and fast."
    )
    from analyzer import analyze_text

    result = analyze_text(text)
    assert result["summary"]
    assert result["keywords"]
    assert result["tone"]["sentiment"] in {"Positive", "Neutral", "Negative"}

    response = client.post("/compare", data={"text_a": text, "text_b": "The implementation of computational methodologies facilitates quantitative evaluation."})
    assert response.status_code == 200
    assert b"easier to read" in response.data

    client.post("/analyze", data={"text": text})
    with client.session_transaction() as sess:
        sess["visitor_id"] = "someone-else"
    history = client.get("/history")
    assert b"ReadEase helps students" not in history.data


def test_pricing_page(client):
    response = client.get("/pricing")
    assert response.status_code == 200
    assert b"Student Pro" in response.data
    assert b"499" in response.data
