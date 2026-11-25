from analyzer import analyze_text


def test_short_text():
    result = analyze_text("This is easy.")
    assert result["statistics"]["word_count"] == 3
    assert result["statistics"]["sentence_count"] == 1
    assert "classification" in result


def test_punctuation_numbers_and_empty_text():
    punctuation_result = analyze_text("Hello, world! There are 25 students.")
    assert punctuation_result["statistics"]["word_count"] >= 6

    empty_result = analyze_text("")
    assert empty_result["statistics"]["word_count"] == 0
    assert empty_result["statistics"]["sentence_count"] == 0


def test_complex_and_multiple_paragraph_text():
    text = (
        "The epistemological implications of interdisciplinary methodologies "
        "require careful consideration. "
        "\n\n"
        "Nevertheless, preliminary observations indicate that coherent organization "
        "and concise terminology improve comprehension."
    )
    result = analyze_text(text)
    assert result["statistics"]["sentence_count"] >= 2
    assert result["suggestions"]
