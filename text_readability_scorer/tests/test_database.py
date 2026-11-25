import database


def test_save_get_delete(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DATABASE_PATH", tmp_path / "test.db")
    database.init_db()

    analysis = {
        "original_text": "A simple test sentence.",
        "statistics": {"word_count": 4, "sentence_count": 1},
        "scores": {"flesch_reading_ease": 90.0, "flesch_kincaid_grade": 2.0},
        "classification": {"name": "Very Easy"},
    }

    analysis_id = database.save_analysis(analysis)
    record = database.get_analysis(analysis_id)
    assert record["original_text"] == "A simple test sentence."
    assert record["word_count"] == 4

    database.delete_analysis(analysis_id)
    assert database.get_analysis(analysis_id) is None


def test_clear_history(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DATABASE_PATH", tmp_path / "clear.db")
    database.init_db()

    analysis = {
        "original_text": "Clear this text.",
        "statistics": {"word_count": 3, "sentence_count": 1},
        "scores": {"flesch_reading_ease": 80.0, "flesch_kincaid_grade": 3.0},
        "classification": {"name": "Easy"},
    }
    database.save_analysis(analysis)
    database.clear_all_analyses()
    assert database.get_all_analyses() == []
